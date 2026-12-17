#!/usr/bin/env bash
# Безопасное обновление портала «Нестеров рядом» на VPS напрямую из приватного GitHub.
#
# Использование на сервере (после однократной настройки read-only Deploy Key):
#   sudo bash /opt/adminnesterov/repo/deploy/pull-update.sh
#
# Переменные окружения (необязательно):
#   REPO_DIR=/opt/adminnesterov/repo
#   REPO_URL=git@github.com:putiniyama/nesterov-ryadom.git
#   BRANCH=feature/municipal-portal
#   DEPLOY_KEY=/root/.ssh/nesterov_deploy_ro
#
# Секреты и ключи в скрипт не записываются. Перед переключением вызывается
# deploy/update.sh --apply (резервная копия SQLite, проверка integrity, автооткат).

set -euo pipefail

REPO_DIR="${REPO_DIR:-/opt/adminnesterov/repo}"
REPO_URL="${REPO_URL:-git@github.com:putiniyama/nesterov-ryadom.git}"
BRANCH="${BRANCH:-feature/municipal-portal}"
DEPLOY_KEY="${DEPLOY_KEY:-/root/.ssh/nesterov_deploy_ro}"

if [ "$(id -u)" -ne 0 ]; then
  echo "[pull-update] Запустите через sudo или от root." >&2
  exit 1
fi

if [ ! -f "$DEPLOY_KEY" ]; then
  echo "[pull-update] Не найден read-only ключ деплоя: $DEPLOY_KEY" >&2
  echo "Создайте его на VPS: ssh-keygen -t ed25519 -N '' -f $DEPLOY_KEY -C 'adminnesterov-ro'" >&2
  echo "И добавьте $DEPLOY_KEY.pub в GitHub -> Settings -> Deploy keys (БЕЗ права записи)." >&2
  exit 1
fi

export GIT_SSH_COMMAND="ssh -i $DEPLOY_KEY -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o BatchMode=yes"

if [ ! -d "$REPO_DIR/.git" ]; then
  echo "[pull-update] Первичное клонирование $BRANCH в $REPO_DIR…"
  mkdir -p "$(dirname "$REPO_DIR")"
  git clone --depth 1 --branch "$BRANCH" "$REPO_URL" "$REPO_DIR"
else
  echo "[pull-update] Обновление ветки $BRANCH из GitHub…"
  git -C "$REPO_DIR" fetch --depth 1 origin "$BRANCH"
  git -C "$REPO_DIR" checkout -B "$BRANCH" "origin/$BRANCH"
  git -C "$REPO_DIR" reset --hard "origin/$BRANCH"
fi

REV="$(git -C "$REPO_DIR" rev-parse --short HEAD)"
echo "[pull-update] Актуальный коммит: $REV"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
ARCHIVE="$TMP_DIR/release-${REV}.tar.gz"

echo "[pull-update] Сборка релизного архива…"
python3 "$REPO_DIR/deploy/package.py" "$ARCHIVE"
SHA256="$(sha256sum "$ARCHIVE" | awk '{print $1}')"
echo "[pull-update] SHA-256: $SHA256"

bash "$REPO_DIR/deploy/update.sh" --apply "$ARCHIVE" "$SHA256" "$@"
