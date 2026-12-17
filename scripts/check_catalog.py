#!/usr/bin/env python3
"""Data integrity, local-asset, publication, and HTML validation for Nesterov portal."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

REQUIRED_CREDIT_FILES = (
    "assets/crest.jpg",
    "assets/rodin.jpg",
    "files/1526-1.pdf",
    "files/1495.pdf",
    "files/1441.pdf",
    "files/1493.pdf",
    "files/1408.pdf",
    "files/1407.pdf",
    "files/1224.pdf",
    "files/1003.pdf",
    "files/170.pdf",
)

RU_MONTHS = {
    "января": 1,
    "февраля": 2,
    "марта": 3,
    "апреля": 4,
    "мая": 5,
    "июня": 6,
    "июля": 7,
    "августа": 8,
    "сентября": 9,
    "октября": 10,
    "ноября": 11,
    "декабря": 12,
}

FORBIDDEN_IN_BUTTON = {"div", "h1", "h2", "h3", "p"}
VOID_HTML_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}

CDN_PATTERNS = (
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "use.typekit.net",
    "fonts.bunny.net",
    "cdn.jsdelivr.net",
    "cdnjs.cloudflare.com",
    "unpkg.com",
    "mc.yandex.ru",
    "googletagmanager.com",
)


def is_external_or_special(ref: str) -> bool:
    """Return True if URL/ref is external, anchor, or non-file URI scheme."""
    low = ref.strip().lower()
    return (
        not low
        or low.startswith("#")
        or low.startswith("http://")
        or low.startswith("https://")
        or low.startswith("//")
        or low.startswith("tel:")
        or low.startswith("mailto:")
        or low.startswith("javascript:")
        or low.startswith("data:")
    )


def clean_rel_path(ref: str) -> str:
    """Strip query/fragment and leading slash from a relative asset path."""
    return ref.split("#", 1)[0].split("?", 1)[0].lstrip("/")


def sha256_file(path: Path) -> str:
    """Compute hex SHA-256 digest of a file."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_credits_sha256(root: Path, public_dir: Path) -> tuple[list[str], int]:
    """Verify SHA-256 digests listed in CREDITS_AND_DISCLOSURE.md against public/."""
    credits_path = root / "CREDITS_AND_DISCLOSURE.md"
    if not credits_path.is_file():
        return [f"Не найден файл {credits_path}"], 0

    text = credits_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"-\s+((?:assets|files)/[^\s`]+)\s+`([0-9a-fA-F]{64})`"
    )
    entries = {m.group(1): m.group(2).lower() for m in pattern.finditer(text)}
    errors: list[str] = []

    for req in REQUIRED_CREDIT_FILES:
        if req not in entries:
            errors.append(
                f"В CREDITS_AND_DISCLOSURE.md отсутствует SHA-256 для {req}"
            )

    for rel, expected in entries.items():
        target = public_dir / rel
        if not target.is_file():
            errors.append(f"Отсутствует файл для сверки SHA-256: public/{rel}")
            continue
        actual = sha256_file(target)
        if actual != expected:
            errors.append(
                f"Несовпадение SHA-256 для public/{rel}: ожидалось {expected}, получено {actual}"
            )

    return errors, len(entries)


class IndexHTMLAuditor(HTMLParser):
    """Parse index.html to collect local refs, external resources, and button nesting."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.local_refs: list[tuple[int, str, str]] = []
        self.css_files: list[str] = []
        self.external_errors: list[str] = []
        self.button_violations: list[tuple[int, str, int]] = []
        self._button_stack: list[int] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_low = tag.lower()
        line, _ = self.getpos()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if self._button_stack and tag_low in FORBIDDEN_IN_BUTTON:
            self.button_violations.append((line, tag_low, self._button_stack[-1]))

        if tag_low == "button":
            self._button_stack.append(line)

        if tag_low == "script":
            src = attr_map.get("src", "").strip()
            if src.lower().startswith(("http://", "https://", "//")):
                self.external_errors.append(
                    f"Строка {line}: внешний <script src=\"{src}\">"
                )
        elif tag_low == "link":
            href = attr_map.get("href", "").strip()
            if href.lower().startswith(("http://", "https://", "//")):
                self.external_errors.append(
                    f"Строка {line}: внешний <link href=\"{href}\">"
                )
            elif (
                "stylesheet" in attr_map.get("rel", "").lower()
                and href
                and not is_external_or_special(href)
            ):
                self.css_files.append(clean_rel_path(href))

        for attr_name in ("src", "href"):
            val = attr_map.get(attr_name, "").strip()
            if val and not is_external_or_special(val):
                rel_path = "index.html" if tag_low == "a" and val.startswith("?") else clean_rel_path(val)
                self.local_refs.append((line, tag_low, rel_path))

        if tag_low in VOID_HTML_TAGS and tag_low == "button" and self._button_stack:
            self._button_stack.pop()

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "button" and self._button_stack:
            self._button_stack.pop()


def extract_js_string_literals(js_text: str) -> list[tuple[int, str]]:
    """Extract string literals (ignoring JS comments) with their starting line numbers."""
    literals: list[tuple[int, str]] = []
    n = len(js_text)
    i = 0
    line = 1

    while i < n:
        ch = js_text[i]
        if ch == "\n":
            line += 1
            i += 1
            continue
        if ch == "/" and i + 1 < n:
            nxt = js_text[i + 1]
            if nxt == "/":
                end = js_text.find("\n", i + 2)
                if end == -1:
                    break
                i = end
                continue
            if nxt == "*":
                end = js_text.find("*/", i + 2)
                if end == -1:
                    break
                line += js_text[i:end].count("\n")
                i = end + 2
                continue
        if ch in ('"', "'", "`"):
            quote = ch
            start_line = line
            i += 1
            buf: list[str] = []
            while i < n:
                c = js_text[i]
                if c == "\\":
                    if i + 1 < n:
                        buf.append(js_text[i + 1])
                        if js_text[i + 1] == "\n":
                            line += 1
                        i += 2
                        continue
                    i += 1
                    break
                if c == "\n":
                    line += 1
                if c == quote:
                    i += 1
                    break
                buf.append(c)
                i += 1
            literals.append((start_line, "".join(buf)))
            continue
        i += 1

    return literals


def collect_app_js_refs(app_js_text: str) -> set[str]:
    """Collect local asset/file/font/src/href paths referenced in public/app.js."""
    refs: set[str] = set()
    literals = extract_js_string_literals(app_js_text)
    direct_path_re = re.compile(r"^(?:assets|files|fonts)/[A-Za-z0-9_./-]+$")
    html_attr_re = re.compile(r"""(?:src|href)=["']([^"']+)["']""", re.IGNORECASE)

    for _, lit in literals:
        stripped = lit.strip()
        if direct_path_re.match(stripped):
            refs.add(clean_rel_path(stripped))
        for m in html_attr_re.finditer(lit):
            val = m.group(1).strip()
            if (
                val
                and not is_external_or_special(val)
                and not any(tok in val for tok in ("+", "${", "<", ">", " "))
            ):
                refs.add(clean_rel_path(val))
    return refs


def collect_css_refs(css_text: str) -> tuple[set[str], list[str]]:
    """Collect local url(...) refs and detect external URLs/imports in CSS."""
    refs: set[str] = set()
    ext_errors: list[str] = []
    for m in re.finditer(r"""url\(\s*(['"]?)([^'")]+)\1\s*\)""", css_text, re.IGNORECASE):
        val = m.group(2).strip()
        if val.lower().startswith(("http://", "https://", "//")):
            ext_errors.append(f"Внешний CSS url({val})")
        elif val and not is_external_or_special(val):
            refs.add(clean_rel_path(val))
    for m in re.finditer(
        r"""@import\s+(?:url\(\s*)?['"]?([^'")\s;]+)['"]?""",
        css_text,
        re.IGNORECASE,
    ):
        val = m.group(1).strip()
        if val.lower().startswith(("http://", "https://", "//")):
            ext_errors.append(f"Внешний CSS @import {val}")
    return refs, ext_errors


def check_html_and_assets(
    public_dir: Path, strict_html: bool
) -> tuple[list[str], list[str], dict[str, int]]:
    """Validate public/index.html, local assets, external links, and button nesting."""
    index_path = public_dir / "index.html"
    app_js_path = public_dir / "app.js"
    errors: list[str] = []
    warnings: list[str] = []

    if not index_path.is_file():
        return [f"Не найден {index_path}"], warnings, {}
    if not app_js_path.is_file():
        return [f"Не найден {app_js_path}"], warnings, {}

    html_text = index_path.read_text(encoding="utf-8")
    auditor = IndexHTMLAuditor()
    auditor.feed(html_text)
    auditor.close()

    errors.extend(auditor.external_errors)
    html_low = html_text.lower()
    for cdn in CDN_PATTERNS:
        if cdn in html_low:
            errors.append(f"Обнаружен CDN/внешний домен в index.html: {cdn}")
    if re.search(r"@import\s+[^;]*(?:https?:)?//", html_low):
        errors.append("Обнаружен внешний @import в index.html")

    checked_paths: set[str] = set()
    for _, _, rel in auditor.local_refs:
        checked_paths.add(rel)

    app_text = app_js_path.read_text(encoding="utf-8")
    js_refs = collect_app_js_refs(app_text)
    checked_paths.update(js_refs)

    css_ref_count = 0
    for css_rel in auditor.css_files:
        css_path = public_dir / css_rel
        if not css_path.is_file():
            continue
        css_text = css_path.read_text(encoding="utf-8")
        css_refs, css_ext = collect_css_refs(css_text)
        css_ref_count += len(css_refs)
        checked_paths.update(css_refs)
        for msg in css_ext:
            errors.append(f"{css_rel}: {msg}")

    for rel in sorted(checked_paths):
        target = public_dir / rel
        if not target.is_file():
            errors.append(f"Отсутствует локальный ресурс: public/{rel}")
        elif target.stat().st_size == 0:
            errors.append(f"Пустой локальный ресурс (0 байт): public/{rel}")

    for line, tag, btn_line in auditor.button_violations:
        msg = (
            f"public/index.html:{line}: запрещённый блочный тег <{tag}> "
            f"внутри <button> (строка {btn_line})"
        )
        if strict_html:
            errors.append(msg)
        else:
            warnings.append(msg)

    stats = {
        "local_resources": len(checked_paths),
        "css_resources": css_ref_count,
        "button_violations": len(auditor.button_violations),
    }
    return errors, warnings, stats


def extract_balanced_array(js_text: str, var_name: str) -> str:
    """Extract the [...] literal assigned to `const/let/var <var_name> = [...]`."""
    m = re.search(rf"\b(?:const|let|var)\s+{re.escape(var_name)}\s*=\s*\[", js_text)
    if not m:
        raise ValueError(f"Не найден массив {var_name} в public/app.js")

    start = m.end() - 1
    n = len(js_text)
    i = start
    depth = 0

    while i < n:
        ch = js_text[i]
        if ch == "/" and i + 1 < n:
            if js_text[i + 1] == "/":
                end = js_text.find("\n", i + 2)
                i = n if end == -1 else end + 1
                continue
            if js_text[i + 1] == "*":
                end = js_text.find("*/", i + 2)
                i = n if end == -1 else end + 2
                continue
        if ch in ('"', "'", "`"):
            quote = ch
            i += 1
            while i < n:
                if js_text[i] == "\\":
                    i += 2
                    continue
                if js_text[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return js_text[start : i + 1]
        i += 1

    raise ValueError(f"Незакрытый массив {var_name} в public/app.js")


def split_top_level_items(array_src: str) -> list[str]:
    """Split elements of a JS array literal at top level."""
    inner = array_src.strip()[1:-1]
    items: list[str] = []
    buf: list[str] = []
    n = len(inner)
    i = 0
    depth = 0

    while i < n:
        ch = inner[i]
        if ch == "/" and i + 1 < n:
            if inner[i + 1] == "/":
                end = inner.find("\n", i + 2)
                i = n if end == -1 else end + 1
                continue
            if inner[i + 1] == "*":
                end = inner.find("*/", i + 2)
                i = n if end == -1 else end + 2
                continue
        if ch in ('"', "'", "`"):
            quote = ch
            buf.append(ch)
            i += 1
            while i < n:
                c = inner[i]
                buf.append(c)
                if c == "\\":
                    if i + 1 < n:
                        buf.append(inner[i + 1])
                        i += 2
                        continue
                    i += 1
                    break
                if c == quote:
                    i += 1
                    break
                i += 1
            continue
        if ch in ("[", "{", "("):
            depth += 1
        elif ch in ("]", "}", ")"):
            depth -= 1
        elif ch == "," and depth == 0:
            chunk = "".join(buf).strip()
            if chunk:
                items.append(chunk)
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1

    tail = "".join(buf).strip()
    if tail:
        items.append(tail)
    return items


def parse_publication_date(raw: str) -> datetime.date | None:
    """Parse either ISO YYYY-MM-DD or Russian 'DD месяца YYYY' date."""
    s = raw.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            return datetime.date.fromisoformat(s)
        except ValueError:
            return None
    m = re.fullmatch(r"(\d{1,2})\s+([а-яёА-ЯЁ]+)\s+(\d{4})", s)
    if not m:
        return None
    day = int(m.group(1))
    month = RU_MONTHS.get(m.group(2).lower())
    year = int(m.group(3))
    if not month:
        return None
    try:
        return datetime.date(year, month, day)
    except ValueError:
        return None


def check_publications(
    public_dir: Path, today: datetime.date
) -> tuple[list[str], int]:
    """Validate publications array for unique IDs, valid dates, and ISO expiry dates."""
    app_js = public_dir / "app.js"
    if not app_js.is_file():
        return [f"Не найден {app_js}"], 0

    js_text = app_js.read_text(encoding="utf-8")
    try:
        arr_src = extract_balanced_array(js_text, "publications")
    except ValueError as exc:
        return [str(exc)], 0

    raw_items = split_top_level_items(arr_src)
    if not raw_items:
        return ["Массив publications в public/app.js пуст"], 0

    errors: list[str] = []
    seen_ids: dict[str, int] = {}
    iso_re = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")

    # Also read separate publicationDeadlines map if present
    deadlines_map: dict[str, str] = {}
    dl_match = re.search(
        r"\bconst\s+publicationDeadlines\s*=\s*\{(.*?)\};", js_text, re.DOTALL
    )
    if dl_match:
        for m in re.finditer(
            r"['\"]?(\d+)['\"]?\s*:\s*\{[^}]*?\buntil\s*:\s*['\"](\d{4}-\d{2}-\d{2})['\"]",
            dl_match.group(1),
            re.DOTALL,
        ):
            deadlines_map[m.group(1)] = m.group(2)

    for idx, item_src in enumerate(raw_items):
        strings = [val for _, val in extract_js_string_literals(item_src)]
        if len(strings) < 4:
            errors.append(
                f"publications[{idx}]: недостаточно полей (ожидается минимум 4, получено {len(strings)})"
            )
            continue

        post_id = strings[0].strip()
        pub_date_raw = strings[1].strip()
        title = strings[3].strip()

        if not re.fullmatch(r"\d+", post_id):
            errors.append(
                f"publications[{idx}]: некорректный ID публикации '{post_id}' (ожидается число для ?p=...)"
            )
        elif post_id in seen_ids:
            errors.append(
                f"Дублирующийся ID публикации ?p={post_id} в publications[{seen_ids[post_id]}] и publications[{idx}]"
            )
        else:
            seen_ids[post_id] = idx

        if parse_publication_date(pub_date_raw) is None:
            errors.append(
                f"publications[{idx}] (?p={post_id}): некорректная дата публикации '{pub_date_raw}'"
            )

        # Check explicit ISO YYYY-MM-DD validity deadline if provided in extra slot or object field
        expiry_candidates: list[str] = []
        for extra in strings[6:]:
            expiry_candidates.extend(iso_re.findall(extra))
        for m in re.finditer(
            r"(?:expires|validUntil|actualUntil|deadline)\s*:\s*['\"](\d{4}-\d{2}-\d{2})['\"]",
            item_src,
        ):
            expiry_candidates.append(m.group(1))
        if post_id in deadlines_map:
            expiry_candidates.append(deadlines_map[post_id])

        for iso_str in expiry_candidates:
            try:
                expiry_date = datetime.date.fromisoformat(iso_str)
            except ValueError:
                errors.append(
                    f"publications[{idx}] (?p={post_id}): некорректный ISO срок актуальности '{iso_str}'"
                )
                continue
            if expiry_date < today:
                errors.append(
                    f"publications[{idx}] (?p={post_id}, «{title}»): объявление просрочено "
                    f"(срок {expiry_date.isoformat()} < {today.isoformat()})"
                )

    return errors, len(raw_items)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Проверка каталога, хешей, локальных ресурсов, публикаций и HTML портала «Нестеров рядом»."
    )
    parser.add_argument(
        "--today",
        default="2026-12-15",
        help="Дата проверки в формате ISO YYYY-MM-DD (по умолчанию 2026-12-15).",
    )
    parser.add_argument(
        "--strict-html",
        action="store_true",
        help="Считать блочные теги (<div>, <h1>–<h3>, <p>) внутри <button> ошибкой (exit code 1).",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Путь к корню проекта (по умолчанию родительская папка scripts/).",
    )
    args = parser.parse_args(argv)

    try:
        today = datetime.date.fromisoformat(args.today)
    except ValueError:
        print(
            f"[FAIL] Некорректный формат --today '{args.today}', ожидается YYYY-MM-DD.",
            file=sys.stderr,
        )
        return 1

    root = args.root.resolve()
    public_dir = root / "public"
    if not public_dir.is_dir():
        print(f"[FAIL] Не найдена папка public: {public_dir}", file=sys.stderr)
        return 1

    sha_errors, sha_count = check_credits_sha256(root, public_dir)
    html_errors, html_warnings, html_stats = check_html_and_assets(
        public_dir, args.strict_html
    )
    pub_errors, pub_count = check_publications(public_dir, today)

    all_errors = sha_errors + html_errors + pub_errors

    print(f"Проверка каталога «Нестеров рядом» (today={today.isoformat()}, strict_html={args.strict_html})")
    print(f"- SHA-256 (CREDITS_AND_DISCLOSURE.md): проверено файлов = {sha_count}, ошибок = {len(sha_errors)}")
    print(
        f"- Локальные ресурсы и внешние ссылки: проверено путей = {html_stats.get('local_resources', 0)} "
        f"(в т.ч. CSS/шрифты = {html_stats.get('css_resources', 0)}), "
        f"ошибок = {len(html_errors) - (html_stats.get('button_violations', 0) if args.strict_html else 0)}"
    )
    print(f"- Публикации (public/app.js): проверено записей = {pub_count}, ошибок = {len(pub_errors)}")
    btn_count = html_stats.get("button_violations", 0)
    btn_mode = "FAIL" if args.strict_html and btn_count else ("WARN" if btn_count else "OK")
    print(f"- HTML <button> nesting: нарушений = {btn_count} [{btn_mode}]")

    if html_warnings:
        print("\nПредупреждения (используйте --strict-html для строгого режима):")
        for w in html_warnings:
            print(f"  WARN: {w}")

    if all_errors:
        print("\nОшибки:")
        for err in all_errors:
            print(f"  FAIL: {err}")
        return 1

    print("\nИтог: OK (0 ошибок)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
