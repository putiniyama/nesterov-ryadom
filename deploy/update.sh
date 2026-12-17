#!/bin/bash
# Безопасное обновление демонстрационной версии «Нестеров рядом» на VPS.
# Использование:
#   ./deploy/update.sh <user@host|ssh-alias>          # собрать, проверить и выложить по доверенному SSH
#   ./deploy/update.sh --dry-run <user@host|alias>    # проверить сборку, SSH и ресурсы VPS без изменений
#   ./deploy/update.sh --build-only [archive.tar.gz]  # только собрать и локально проверить архив
#   sudo bash update.sh --apply <archive> <sha256>    # применить архив напрямую на сервере
#
# Секреты, пароли и ключи в скрипт не записываются; используется только доверенный SSH
# (StrictHostKeyChecking=yes). Соседнее приложение и его виртуальный хост Nginx не изменяются.
set -euo pipefail

DOMAIN="${DEPLOY_DOMAIN:-adminnesterov.chislomania.ru}"
NEIGHBOR_HOST="${NEIGHBOR_HOST:-chislomania.ru}"
APP_ROOT="${APP_ROOT:-/opt/adminnesterov}"
DB_PATH="${DB_PATH:-/var/lib/adminnesterov/portal.db}"
ENV_FILE="${ENV_FILE:-/etc/adminnesterov/portal.env}"
BACKUP_DIR="${BACKUP_DIR:-/var/backups/adminnesterov}"
NGINX_SITE="${NGINX_SITE:-/etc/nginx/sites-available/z-adminnesterov.conf}"
SERVICE_NAME="${SERVICE_NAME:-adminnesterov.service}"
TARGET_BODY_SIZE="${TARGET_BODY_SIZE:-14m}"
DEPLOY_PORT="${DEPLOY_PORT:-}"
SSH_INTERACTIVE="${SSH_INTERACTIVE:-0}"
SKIP_SYSTEMD="${SKIP_SYSTEMD:-0}"
SKIP_CURL="${SKIP_CURL:-0}"
ALLOW_NONROOT="${ALLOW_NONROOT:-0}"
WORK_TMP_DIR=""

log() {
  printf '[update] %s\n' "$*"
}

die() {
  printf '[update] ОШИБКА: %s\n' "$*" >&2
  exit 1
}

usage() {
  cat <<'EOF'
Использование:
  ./deploy/update.sh [опции] <user@host|ssh-alias>
  DEPLOY_SSH=user@host ./deploy/update.sh [опции]
  ./deploy/update.sh --build-only [путь/к/архиву.tar.gz]
  sudo bash deploy/update.sh --apply <архив.tar.gz> <sha256> [опции]

Опции (запуск с рабочей машины):
  --dry-run             Собрать и проверить архив, проверить SSH и ресурсы VPS, ничего не менять.
  --build-only          Только собрать архив (через deploy/package.py) и проверить его на пустой БД.
  --allow-dirty         Разрешить сборку при наличии незакоммиченных правок в Git.
  --skip-local-checks   Пропустить локальные проверки (check_catalog, node --check, py_compile).
  --skip-nginx          Не обновлять client_max_body_size в конфиге Nginx портала.
  --skip-playwright     Не запускать deploy/check_live.py после выкладки.
  --interactive         Разрешить интерактивный запрос парольной фразы SSH-ключа (без BatchMode).
  -p, --port PORT       Порт SSH (или переменная DEPLOY_PORT).
  -h, --help            Показать эту справку.

Опции (режим --apply на сервере):
  --skip-nginx          Не трогать z-adminnesterov.conf.

Примеры:
  ./deploy/update.sh --dry-run root@185.192.247.35
  ./deploy/update.sh root@185.192.247.35
  ./deploy/update.sh --build-only /tmp/adminnesterov.tar.gz
EOF
}

sha256_of() {
  python3 - "$1" <<'PY'
import hashlib, pathlib, sys
print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())
PY
}

atomic_symlink() {
  local target="$1"
  local link="$2"
  local tmp="${link}.tmp.$$"
  ln -sfn "$target" "$tmp"
  if mv -Tf "$tmp" "$link" 2>/dev/null; then
    return 0
  fi
  rm -f "$tmp"
  ln -sfn "$target" "$link"
}

read_port_from_env() {
  python3 - "$1" <<'PY'
import pathlib, re, sys
p = pathlib.Path(sys.argv[1])
port = "18476"
if p.is_file():
    for raw in p.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("PORT="):
            val = line.split("=", 1)[1].strip().strip('"').strip("'")
            if re.fullmatch(r"[0-9]{4,5}", val) and 1024 <= int(val) <= 65535:
                port = val
            else:
                sys.stderr.write("Некорректное значение PORT в portal.env\n")
                sys.exit(1)
print(port)
PY
}

extract_archive_safe() {
  local archive="$1"
  local dest="$2"
  python3 - "$archive" "$dest" <<'PY'
import pathlib, sys, tarfile

archive = pathlib.Path(sys.argv[1])
dest = pathlib.Path(sys.argv[2]).resolve()
dest.mkdir(parents=True, exist_ok=True)

with tarfile.open(archive, "r:gz") as tf:
    for m in tf.getmembers():
        if m.issym() or m.islnk() or m.isdev():
            raise SystemExit(f"Недопустимая запись в архиве: {m.name}")
        target = (dest / m.name).resolve()
        if dest != target and dest not in target.parents:
            raise SystemExit(f"Выход за пределы каталога в архиве: {m.name}")
        if m.name.endswith((".db", ".db-wal", ".db-shm", ".env", ".key")):
            raise SystemExit(f"Запрещённый файл в архиве: {m.name}")
    try:
        tf.extractall(dest, filter="data")
    except TypeError:
        tf.extractall(dest)
PY
}

backup_sqlite() {
  local src="$1"
  local dst="$2"
  python3 - "$src" "$dst" <<'PY'
import os, pathlib, sqlite3, sys
src_p = pathlib.Path(sys.argv[1])
dst_p = pathlib.Path(sys.argv[2])
dst_p.parent.mkdir(parents=True, exist_ok=True)
if dst_p.exists():
    dst_p.unlink()
src = sqlite3.connect(f"file:{src_p}?mode=ro", uri=True, timeout=15)
dst = sqlite3.connect(dst_p)
try:
    src.backup(dst)
finally:
    dst.close()
    src.close()
os.chmod(dst_p, 0o600)
chk = sqlite3.connect(dst_p)
try:
    res = chk.execute("PRAGMA integrity_check").fetchone()[0]
finally:
    chk.close()
if res != "ok":
    raise SystemExit(f"Проверка целостности копии БД не пройдена: {res}")
print(dst_p.stat().st_size)
PY
}

update_nginx_body_size() {
  local site="$1"
  local domain="$2"
  local target_size="$3"
  local backup_file="$4"
  python3 - "$site" "$domain" "$target_size" "$backup_file" <<'PY'
import pathlib, re, shutil, sys

site = pathlib.Path(sys.argv[1])
domain = sys.argv[2]
target = sys.argv[3]
backup = pathlib.Path(sys.argv[4])

if not site.is_file():
    print("MISSING")
    sys.exit(0)

text = site.read_text(encoding="utf-8")
if not re.search(rf"^\s*server_name\s+.*\b{re.escape(domain)}\b.*;", text, re.MULTILINE):
    sys.stderr.write(f"Конфиг {site} не содержит server_name {domain}; пропускаем правку во избежание ошибки.\n")
    sys.exit(2)
if "listen 443 ssl;" not in text or "ssl_reject_handshake on;" in text:
    print("NOT_HTTPS")
    sys.exit(0)
if re.search(rf"^\s*client_max_body_size\s+{re.escape(target)}\s*;", text, re.MULTILINE):
    print("UNCHANGED")
    sys.exit(0)

pattern = re.compile(r"^(\s*client_max_body_size\s+)([^;]+)(;)", re.MULTILINE)
matches = list(pattern.finditer(text))
if len(matches) != 1:
    sys.stderr.write(f"Ожидалась ровно 1 директива client_max_body_size в {site}, найдено: {len(matches)}.\n")
    sys.exit(2)

old_val = matches[0].group(2).strip()
new_text = pattern.sub(rf"\g<1>{target}\g<3>", text, count=1)
backup.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(site, backup)
tmp = site.with_suffix(site.suffix + ".tmp")
tmp.write_text(new_text, encoding="utf-8")
tmp.chmod(0o644)
tmp.replace(site)
print(f"UPDATED:{old_val}->{target}")
PY
}

smoke_test_archive_locally() {
  local archive="$1"
  python3 - "$archive" <<'PY'
import json, os, pathlib, socket, subprocess, sys, tarfile, tempfile, time, urllib.request

archive = pathlib.Path(sys.argv[1])
with tempfile.TemporaryDirectory(prefix="nest-rel-check-") as td:
    td_p = pathlib.Path(td)
    rel = td_p / "rel"
    rel.mkdir()
    with tarfile.open(archive, "r:gz") as tf:
        try:
            tf.extractall(rel, filter="data")
        except TypeError:
            tf.extractall(rel)
    for forbidden in rel.rglob("*"):
        if forbidden.is_file() and forbidden.name.endswith((".db", ".db-wal", ".db-shm", ".env", ".key")):
            raise SystemExit(f"Запрещённый файл в архиве: {forbidden.name}")
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    env = os.environ.copy()
    env["NESTEROV_DB"] = str(td_p / "fresh.db")
    env["NESTEROV_ADMIN_PASS"] = "t" * 32
    env["NESTEROV_STT_DISABLED"] = "1"
    proc = subprocess.Popen(
        [sys.executable, "backend/server.py", "--host", "127.0.0.1", "--port", str(port), "--quiet"],
        cwd=str(rel),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        health = None
        for _ in range(50):
            try:
                health = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1).read())
                break
            except Exception:
                time.sleep(0.1)
        if not health or not health.get("ok") or health.get("defaultAdminPass") is not False:
            raise SystemExit(f"Неожиданный ответ /api/health: {health}")
        cat = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/catalog", timeout=2).read())
        if len(cat.get("departments", [])) != 9 or len(cat.get("publications", [])) < 11:
            raise SystemExit(
                f"Неожиданный каталог: depts={len(cat.get('departments', []))}, pubs={len(cat.get('publications', []))}"
            )
        if urllib.request.urlopen(f"http://127.0.0.1:{port}/admin", timeout=2).status != 200:
            raise SystemExit("/admin не вернул HTTP 200")
        print(f"OK (depts={len(cat['departments'])}, docs={len(cat.get('documents', []))}, pubs={len(cat['publications'])})")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
PY
}

check_http_json() {
  local url="$1"
  local mode="$2"
  local resolve_arg="${3:-}"
  local raw=""
  if [[ -n "$resolve_arg" ]]; then
    raw="$(curl -fsS --max-time 8 --resolve "$resolve_arg" "$url")" || return 1
  else
    raw="$(curl -fsS --max-time 8 "$url")" || return 1
  fi
  python3 - "$mode" "$raw" <<'PY'
import json, sys
mode, raw = sys.argv[1], sys.argv[2]
data = json.loads(raw)
if mode == "health":
    sys.exit(0 if data.get("ok") is True and data.get("defaultAdminPass") is False else 1)
if mode == "catalog":
    sys.exit(0 if len(data.get("departments", [])) == 9 and len(data.get("publications", [])) >= 11 else 1)
sys.exit(1)
PY
}

run_apply() {
  local archive="$1"
  local expected_sha="$2"
  local skip_nginx="$3"

  if [[ "$ALLOW_NONROOT" != "1" && "$(id -u)" -ne 0 ]]; then
    die "Режим --apply требует запуска от root (sudo)."
  fi
  [[ -f "$archive" ]] || die "Архив не найден: $archive"
  if [[ ! "$expected_sha" =~ ^[0-9a-fA-F]{64}$ ]]; then
    die "Ожидается корректный 64-символьный SHA-256."
  fi
  expected_sha="$(printf '%s' "$expected_sha" | tr 'A-F' 'a-f')"
  local actual_sha
  actual_sha="$(sha256_of "$archive")"
  if [[ "$actual_sha" != "$expected_sha" ]]; then
    die "Несовпадение SHA-256 архива: ожидалось $expected_sha, получено $actual_sha."
  fi

  local rel="${actual_sha:0:12}"
  local ts
  ts="$(date -u +%Y%m%d-%H%M%SZ)"
  local releases_dir="$APP_ROOT/releases"
  local target_dir="$releases_dir/$rel"
  local current_link="$APP_ROOT/current"
  local stage_dir="$releases_dir/.stage-${rel}-$$"
  local prev_release=""
  if [[ -L "$current_link" ]]; then
    prev_release="$(readlink "$current_link" || true)"
  fi

  local port
  port="$(read_port_from_env "$ENV_FILE")"
  log "Сервер: релиз $rel (SHA-256 подтверждён), порт $port."
  mkdir -p "$releases_dir"
  (umask 077 && mkdir -p "$BACKUP_DIR")

  local db_backup=""
  if [[ -f "$DB_PATH" ]]; then
    db_backup="$BACKUP_DIR/portal-${ts}-pre-${rel}.db"
    local bak_size
    bak_size="$(backup_sqlite "$DB_PATH" "$db_backup")"
    log "Резервная копия SQLite создана: $db_backup ($bak_size байт, integrity=ok)."
  else
    log "Внимание: файл БД $DB_PATH ещё не существует — будет создан службой при старте."
  fi

  rm -rf "$stage_dir"
  extract_archive_safe "$archive" "$stage_dir"
  if [[ "$(id -u)" -eq 0 ]]; then
    chown -R root:root "$stage_dir"
  fi
  find "$stage_dir" -type d -exec chmod 0755 {} +
  find "$stage_dir" -type f -exec chmod 0644 {} +

  if [[ -d "$target_dir" ]]; then
    target_dir="$releases_dir/${rel}-${ts}"
    log "Каталог релиза $rel уже существует — распаковываем в $target_dir, чтобы не затрагивать активный выпуск."
  fi
  mv "$stage_dir" "$target_dir"

  local nginx_backup=""
  local nginx_changed="0"
  if [[ "$skip_nginx" != "1" ]]; then
    local candidate_bak="$BACKUP_DIR/z-adminnesterov.conf-${ts}"
    local ng_res
    ng_res="$(update_nginx_body_size "$NGINX_SITE" "$DOMAIN" "$TARGET_BODY_SIZE" "$candidate_bak")"
    case "$ng_res" in
      UPDATED:*)
        nginx_backup="$candidate_bak"
        nginx_changed="1"
        log "Nginx ($NGINX_SITE): ${ng_res#UPDATED:} (копия: $nginx_backup)."
        if [[ "$SKIP_SYSTEMD" != "1" ]]; then
          if ! (nginx -t && systemctl reload nginx); then
            log "Откат Nginx после ошибки проверки/перезагрузки."
            install -m 644 "$nginx_backup" "$NGINX_SITE"
            nginx -t && systemctl reload nginx || true
            die "Не удалось применить конфиг Nginx $NGINX_SITE."
          fi
        fi
        ;;
      UNCHANGED)
        log "Nginx ($NGINX_SITE): client_max_body_size уже равен $TARGET_BODY_SIZE."
        ;;
      NOT_HTTPS)
        log "Nginx ($NGINX_SITE): HTTPS ещё не активирован, правка пропущена."
        ;;
      MISSING)
        log "Nginx ($NGINX_SITE): файл не найден, правка пропущена."
        ;;
      *)
        die "Неожиданный результат обновления Nginx: $ng_res"
        ;;
    esac
  else
    log "Обновление Nginx пропущено (--skip-nginx)."
  fi

  rollback() {
    log "Выполняется автоматический откат…"
    if [[ -n "$prev_release" ]]; then
      atomic_symlink "$prev_release" "$current_link"
      log "Ссылка current возвращена на: $prev_release"
    fi
    if [[ "$nginx_changed" == "1" && -n "$nginx_backup" && -f "$nginx_backup" ]]; then
      install -m 644 "$nginx_backup" "$NGINX_SITE"
      if [[ "$SKIP_SYSTEMD" != "1" ]]; then
        nginx -t && systemctl reload nginx || true
      fi
      log "Конфиг Nginx возвращён из: $nginx_backup"
    fi
    if [[ "$SKIP_SYSTEMD" != "1" ]]; then
      systemctl restart "$SERVICE_NAME" || true
      journalctl -u "$SERVICE_NAME" -n 25 --no-pager >&2 || true
    fi
    if [[ -n "$db_backup" ]]; then
      log "Резервная копия БД НЕ перезаписывалась автоматически: $db_backup"
      log "Если нужна ручная реставрация: systemctl stop $SERVICE_NAME && cp $db_backup $DB_PATH && systemctl start $SERVICE_NAME"
    fi
  }

  atomic_symlink "$target_dir" "$current_link"
  log "Ссылка current переключена на: $target_dir"

  if [[ "$SKIP_SYSTEMD" != "1" ]]; then
    if ! systemctl restart "$SERVICE_NAME"; then
      rollback
      die "Не удалось перезапустить $SERVICE_NAME."
    fi
  fi

  if [[ "$SKIP_CURL" != "1" ]]; then
    local ok="0"
    local i
    for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do
      if check_http_json "http://127.0.0.1:${port}/api/health" health; then
        ok="1"
        break
      fi
      sleep 1
    done
    if [[ "$ok" != "1" ]]; then
      rollback
      die "Локальный /api/health на порту $port не прошёл проверку."
    fi
    if ! check_http_json "http://127.0.0.1:${port}/api/catalog" catalog; then
      rollback
      die "Локальный /api/catalog на порту $port не прошёл проверку."
    fi
    if [[ -f "$NGINX_SITE" ]] && grep -q "listen 443 ssl;" "$NGINX_SITE" && ! grep -q "ssl_reject_handshake on;" "$NGINX_SITE"; then
      if ! check_http_json "https://${DOMAIN}/api/health" health "${DOMAIN}:443:127.0.0.1"; then
        rollback
        die "HTTPS /api/health для $DOMAIN не прошёл проверку."
      fi
      if [[ -n "$NEIGHBOR_HOST" ]]; then
        if ! curl -fsS --max-time 8 -o /dev/null --resolve "${NEIGHBOR_HOST}:443:127.0.0.1" "https://${NEIGHBOR_HOST}/"; then
          rollback
          die "Соседний сайт https://${NEIGHBOR_HOST}/ не ответил HTTP 200."
        fi
        log "Соседний сайт https://${NEIGHBOR_HOST}/: OK (не изменялся)."
      fi
    fi
    log "Проверки /api/health и /api/catalog: OK."
  fi

  log "DEPLOY_OK release=$rel"
}

run_remote() {
  local ssh_target="$1"
  local dry_run="$2"
  local build_only="$3"
  local build_out="$4"
  local allow_dirty="$5"
  local skip_local="$6"
  local skip_nginx="$7"
  local skip_pw="$8"

  local self_path="${BASH_SOURCE[0]:-}"
  [[ -n "$self_path" && -f "$self_path" ]] || die "Не удалось определить путь к скрипту."
  local script_dir
  script_dir="$(cd "$(dirname "$self_path")" && pwd)"
  local repo_root
  repo_root="$(cd "$script_dir/.." && pwd)"
  cd "$repo_root"

  [[ -f deploy/package.py ]] || die "Запускайте скрипт из репозитория (не найден deploy/package.py)."

  if [[ "$allow_dirty" != "1" ]] && command -v git >/dev/null 2>&1 && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    if [[ -n "$(git status --porcelain)" ]]; then
      die "В рабочей копии есть незакоммиченные изменения. Закоммитьте их или передайте --allow-dirty."
    fi
  fi

  if [[ "$skip_local" != "1" ]]; then
    log "Локальные проверки кода и каталога…"
    python3 scripts/check_catalog.py --strict-html >/dev/null
    python3 -m py_compile backend/db.py backend/server.py backend/routing.py backend/stt.py
    if command -v node >/dev/null 2>&1; then
      node --check public/app.js
      node --check public/admin.js
    fi
    log "Локальные проверки: OK."
  fi

  WORK_TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "${WORK_TMP_DIR:-}"' EXIT

  local archive_path="$WORK_TMP_DIR/adminnesterov.tar.gz"
  if [[ "$build_only" == "1" && -n "$build_out" ]]; then
    case "$build_out" in
      /*) archive_path="$build_out" ;;
      *)  archive_path="$repo_root/$build_out" ;;
    esac
  fi

  local pkg_line
  pkg_line="$(python3 deploy/package.py "$archive_path")"
  local sha rel
  sha="$(printf '%s\n' "$pkg_line" | awk '{print $NF}')"
  rel="${sha:0:12}"
  log "Собран архив: $pkg_line (релиз $rel)."

  log "Проверка распакованной сборки на пустой временной БД…"
  local smoke_out
  smoke_out="$(smoke_test_archive_locally "$archive_path")"
  log "Чистая сборка: $smoke_out"

  if [[ "$build_only" == "1" ]]; then
    if [[ -z "$build_out" ]]; then
      local default_out="/tmp/adminnesterov-${rel}.tar.gz"
      cp "$archive_path" "$default_out"
      archive_path="$default_out"
    fi
    log "Готово (без отправки на сервер): $archive_path"
    log "SHA-256: $sha"
    log "Применить вручную на сервере: sudo bash deploy/update.sh --apply $(basename "$archive_path") $sha"
    return 0
  fi

  [[ -n "$ssh_target" ]] || { usage >&2; die "Укажите цель SSH (<user@host> или алиас из ~/.ssh/config)."; }

  local host_only="${ssh_target##*@}"
  if command -v dig >/dev/null 2>&1 && [[ ! "$host_only" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    local resolved_ip=""
    resolved_ip="$(dig +time=3 +tries=1 +short "$host_only" A 2>/dev/null | head -n1 || true)"
    case "$resolved_ip" in
      198.18.*|198.19.*)
        die "Хост $host_only резолвится в $resolved_ip (диапазон fake-IP VPN/TUN). Используйте прямой доверенный IP/алиас из ~/.ssh/config или исключите VPS из VPN."
        ;;
    esac
  fi

  local ssh_opts=(-o StrictHostKeyChecking=yes -o ConnectTimeout=10)
  local scp_opts=(-o StrictHostKeyChecking=yes -o ConnectTimeout=10)
  if [[ "$SSH_INTERACTIVE" != "1" ]]; then
    ssh_opts+=(-o BatchMode=yes)
    scp_opts+=(-o BatchMode=yes)
  fi
  if [[ -n "$DEPLOY_PORT" ]]; then
    ssh_opts+=(-p "$DEPLOY_PORT")
    scp_opts+=(-P "$DEPLOY_PORT")
  fi

  log "Проверка доверенного SSH ($ssh_target) и ресурсов VPS…"
  if ! ssh "${ssh_opts[@]}" "$ssh_target" 'echo "SSH_OK host=$(hostname)" && echo "CPU: $(nproc)" && free -h && df -h / /opt/adminnesterov /var/lib/adminnesterov 2>/dev/null | awk "!seen[\$0]++" && echo "Current: $(readlink /opt/adminnesterov/current 2>/dev/null || echo none)" && systemctl is-active adminnesterov.service 2>/dev/null || true'; then
    die "Не удалось подключиться к $ssh_target. Проверьте, что хост есть в ~/.ssh/known_hosts, SSH-ключ загружен и доступ открыт (при необходимости добавьте --interactive)."
  fi

  if [[ "$dry_run" == "1" ]]; then
    log "Режим --dry-run завершён: на сервере ничего не изменялось."
    return 0
  fi

  local remote_archive="/tmp/adminnesterov-${rel}-$$.tar.gz"
  log "Загрузка архива на сервер ($remote_archive)…"
  scp "${scp_opts[@]}" "$archive_path" "${ssh_target}:${remote_archive}"

  local apply_args=(--apply "$remote_archive" "$sha")
  if [[ "$skip_nginx" == "1" ]]; then
    apply_args+=(--skip-nginx)
  fi

  local q_remote_archive
  q_remote_archive="$(printf '%q' "$remote_archive")"
  log "Применение релиза $rel на сервере (с резервной копией SQLite и автооткатом при сбое)…"
  if ! ssh "${ssh_opts[@]}" "$ssh_target" "trap 'rm -f $q_remote_archive' EXIT; if [ \"\$(id -u)\" -eq 0 ]; then bash -s -- $(printf '%q ' "${apply_args[@]}"); else sudo -n bash -s -- $(printf '%q ' "${apply_args[@]}"); fi" < "$self_path"; then
    die "Обновление на сервере завершилось с ошибкой (см. лог отката выше)."
  fi

  if [[ "$skip_pw" != "1" && -f deploy/check_live.py ]]; then
    local wk_bin="${WEBKIT_BIN:-}"
    if [[ -z "$wk_bin" ]]; then
      wk_bin="$(ls "$HOME"/Library/Caches/ms-playwright/webkit-*/pw_run.sh 2>/dev/null | tail -n1 || true)"
    fi
    log "Проверка https://${DOMAIN} (только чтение, без отправки заявок)…"
    if [[ -n "$wk_bin" ]]; then
      WEBKIT_BIN="$wk_bin" python3 deploy/check_live.py "https://${DOMAIN}"
    else
      python3 deploy/check_live.py "https://${DOMAIN}"
    fi
  fi

  log "Готово: https://${DOMAIN} обновлён до релиза $rel."
}

main() {
  local mode="remote"
  local dry_run="0"
  local build_only="0"
  local allow_dirty="0"
  local skip_local="0"
  local skip_nginx="0"
  local skip_pw="0"
  local positional=()

  while [[ $# -gt 0 ]]; do
    case "$1" in
      --apply)
        mode="apply"
        shift
        ;;
      --dry-run)
        dry_run="1"
        shift
        ;;
      --build-only)
        build_only="1"
        shift
        ;;
      --allow-dirty)
        allow_dirty="1"
        shift
        ;;
      --skip-local-checks)
        skip_local="1"
        shift
        ;;
      --skip-nginx)
        skip_nginx="1"
        shift
        ;;
      --skip-playwright)
        skip_pw="1"
        shift
        ;;
      --interactive)
        SSH_INTERACTIVE="1"
        shift
        ;;
      -p|--port)
        [[ $# -ge 2 ]] || die "Для $1 укажите номер порта."
        DEPLOY_PORT="$2"
        shift 2
        ;;
      -h|--help)
        usage
        exit 0
        ;;
      --)
        shift
        while [[ $# -gt 0 ]]; do
          positional+=("$1")
          shift
        done
        ;;
      -*)
        die "Неизвестная опция: $1 (см. --help)."
        ;;
      *)
        positional+=("$1")
        shift
        ;;
    esac
  done

  if [[ "$mode" == "apply" ]]; then
    [[ ${#positional[@]} -eq 2 ]] || die "Использование: --apply <архив.tar.gz> <sha256>"
    run_apply "${positional[0]}" "${positional[1]}" "$skip_nginx"
  else
    local target="${DEPLOY_SSH:-}"
    local build_out=""
    if [[ "$build_only" == "1" ]]; then
      if [[ ${#positional[@]} -ge 1 ]]; then
        build_out="${positional[0]}"
      fi
    elif [[ ${#positional[@]} -ge 1 ]]; then
      target="${positional[0]}"
    fi
    run_remote "$target" "$dry_run" "$build_only" "$build_out" "$allow_dirty" "$skip_local" "$skip_nginx" "$skip_pw"
  fi
}

main "$@"
