"""Локальный HTTP-сервер (ThreadingHTTPServer) для портала «Нестеров рядом».

Отдаёт статику из `public/` и REST API `/api/*` поверх SQLite.
Только стандартная библиотека Python 3.

Запуск:
    python3 backend/server.py --host 127.0.0.1 --port 4173
"""

from __future__ import annotations

import argparse
from collections import deque
from functools import lru_cache
import gzip
import hashlib
import hmac
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import ipaddress
import mimetypes
import os
from pathlib import Path
import re
import secrets
import sys
import threading
import time
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from backend.db import (  # type: ignore[import-not-found]
        ConflictError,
        Database,
        NotFoundError,
        PROJECT_ROOT,
        ValidationError,
        default_db_path,
    )
    from backend.stt import (  # type: ignore[import-not-found]
        SttUnavailableError,
        stt_status,
        transcribe_audio_bytes,
    )
else:
    from .db import (
        ConflictError,
        Database,
        NotFoundError,
        PROJECT_ROOT,
        ValidationError,
        default_db_path,
    )
    from .stt import (
        SttUnavailableError,
        stt_status,
        transcribe_audio_bytes,
    )


MAX_BODY_BYTES = 64 * 1024  # 64 КБ для текстовых JSON-запросов
_VIDEO_UPLOAD = threading.BoundedSemaphore(1)
MAX_MEDIA_BODY_BYTES = 1_200_000  # ~1.2 МБ для одного закодированного вложения (base64 до 800 КБ)
DEFAULT_ADMIN_PASS = "nesterov2026"
ADMIN_COOKIE_NAME = "nest_admin"
API_VERSION = "1.0"
_TOKEN_LOG_RE = re.compile(r'token=[^&\s"]+', re.IGNORECASE)

STATIC_CONTENT_TYPES: dict[str, str] = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".xml": "application/xml; charset=utf-8",
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".ico": "image/x-icon",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
    ".ttf": "font/ttf",
}


class SlidingWindowRateLimiter:
    """Ограничитель частоты запросов по IP (скользящее окно)."""

    def __init__(self, max_requests: int = 5, window_seconds: float = 60.0) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._lock = threading.Lock()
        self._hits: dict[str, deque[float]] = {}

    def allow(self, key: str) -> tuple[bool, int]:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            if len(self._hits) > 256:
                stale_keys = [
                    k for k, dq in self._hits.items() if not dq or dq[-1] <= cutoff
                ]
                for k in stale_keys:
                    del self._hits[k]
            bucket = self._hits.get(key)
            if bucket is not None:
                while bucket and bucket[0] <= cutoff:
                    bucket.popleft()
                if not bucket:
                    del self._hits[key]
                    bucket = None
            if bucket is not None and len(bucket) >= self.max_requests:
                retry_after = max(1, int(self.window_seconds - (now - bucket[0])) + 1)
                return False, retry_after
            if self.max_requests <= 0:
                return False, max(1, int(self.window_seconds))
            if bucket is None:
                bucket = deque()
                self._hits[key] = bucket
            bucket.append(now)
            return True, 0


class PayloadTooLargeError(Exception):
    """Тело запроса превышает 64 КБ (HTTP 413)."""


class BadRequestError(Exception):
    """Некорректный HTTP/JSON запрос (HTTP 400)."""


MAX_STUDIO_VIEWERS = 15
STUDIO_HEARTBEAT_TTL = 20.0
STUDIO_VIEWER_TTL = 25.0
MAX_SDP_LEN = 65536


def build_ice_servers() -> list[dict[str, Any]]:
    """Возвращает STUN (и опциональный TURN из env) только при явном запуске/просмотре эфира."""
    servers: list[dict[str, Any]] = [
        {"urls": "stun:stun.l.google.com:19302"},
        {"urls": "stun:stun.cloudflare.com:3478"},
    ]
    turn_url = (os.environ.get("NESTEROV_TURN_URL") or "").strip()
    if turn_url:
        entry: dict[str, Any] = {"urls": turn_url}
        turn_user = (os.environ.get("NESTEROV_TURN_USER") or "").strip()
        turn_cred = (os.environ.get("NESTEROV_TURN_CRED") or "").strip()
        if turn_user:
            entry["username"] = turn_user
        if turn_cred:
            entry["credential"] = turn_cred
        servers.append(entry)
    return servers


def _validate_sdp(val: Any, expected_type: str) -> dict[str, str]:
    if not isinstance(val, dict):
        raise ValidationError("SDP должен быть JSON-объектом.")
    sdp_type = str(val.get("type") or "").strip().lower()
    sdp = val.get("sdp")
    if sdp_type != expected_type:
        raise ValidationError(f"Ожидался SDP типа «{expected_type}».")
    if not isinstance(sdp, str) or len(sdp) < 10 or len(sdp) > MAX_SDP_LEN:
        raise ValidationError("Некорректный размер SDP.")
    return {"type": sdp_type, "sdp": sdp}


class BroadcastSignaling:
    """Лёгкий in-memory сигналинг WebRTC 1-to-N для прямого эфира из /admin (без хранения медиа на сервере)."""

    def __init__(
        self,
        *,
        max_viewers: int = MAX_STUDIO_VIEWERS,
        heartbeat_ttl: float = STUDIO_HEARTBEAT_TTL,
        viewer_ttl: float = STUDIO_VIEWER_TTL,
    ) -> None:
        self._lock = threading.Lock()
        self.max_viewers = max_viewers
        self.heartbeat_ttl = heartbeat_ttl
        self.viewer_ttl = viewer_ttl
        self._active = False
        self._session_id = ""
        self._last_heartbeat = 0.0
        self._viewers: dict[str, dict[str, Any]] = {}

    def _prune_locked(self, now: float) -> None:
        if self._active and (now - self._last_heartbeat > self.heartbeat_ttl):
            self._active = False
            self._session_id = ""
            self._viewers.clear()
            return
        stale = [vid for vid, v in self._viewers.items() if now - v["last_seen"] > self.viewer_ttl]
        for vid in stale:
            self._viewers.pop(vid, None)

    def status_snapshot(self) -> tuple[bool, int, str]:
        now = time.monotonic()
        with self._lock:
            self._prune_locked(now)
            return self._active, len(self._viewers), self._session_id

    def start(self) -> dict[str, Any]:
        now = time.monotonic()
        with self._lock:
            self._active = True
            self._session_id = secrets.token_urlsafe(12)
            self._last_heartbeat = now
            self._viewers.clear()
            return {
                "sessionId": self._session_id,
                "maxViewers": self.max_viewers,
                "iceServers": build_ice_servers(),
            }

    def stop(self) -> None:
        with self._lock:
            self._active = False
            self._session_id = ""
            self._viewers.clear()

    def poll_host(self, session_id: str) -> dict[str, Any]:
        now = time.monotonic()
        with self._lock:
            self._prune_locked(now)
            if not self._active or not session_id or not hmac.compare_digest(session_id, self._session_id):
                return {"active": False, "pendingViewers": [], "answers": {}, "viewerCount": 0, "viewerIds": []}
            self._last_heartbeat = now
            pending = [vid for vid, v in self._viewers.items() if v["offer"] is None]
            answers = {}
            for vid, v in self._viewers.items():
                if v["answer"] is not None and not v["answer_delivered"]:
                    answers[vid] = v["answer"]
                    v["answer_delivered"] = True
            return {
                "active": True,
                "sessionId": self._session_id,
                "pendingViewers": pending,
                "answers": answers,
                "viewerCount": len(self._viewers),
                "viewerIds": list(self._viewers.keys()),
            }

    def set_offer(self, session_id: str, viewer_id: str, offer: Any) -> None:
        clean_offer = _validate_sdp(offer, "offer")
        now = time.monotonic()
        with self._lock:
            self._prune_locked(now)
            if not self._active or not session_id or not hmac.compare_digest(session_id, self._session_id):
                raise ConflictError("Сессия эфира завершена.")
            v = self._viewers.get(viewer_id)
            if v is None:
                raise NotFoundError("Зритель отключился.")
            v["offer"] = clean_offer
            v["answer"] = None
            v["answer_delivered"] = False
            self._last_heartbeat = now

    def join_viewer(self) -> dict[str, Any]:
        now = time.monotonic()
        with self._lock:
            self._prune_locked(now)
            if not self._active:
                raise ConflictError("Прямой эфир из студии сейчас не идёт.")
            if len(self._viewers) >= self.max_viewers:
                raise ConflictError(f"Достигнут лимит зрителей прямого подключения ({self.max_viewers}).")
            vid = secrets.token_urlsafe(9)
            vtok = secrets.token_urlsafe(18)
            self._viewers[vid] = {
                "id": vid,
                "token": vtok,
                "offer": None,
                "answer": None,
                "answer_delivered": False,
                "last_seen": now,
            }
            return {
                "viewerId": vid,
                "viewerToken": vtok,
                "sessionId": self._session_id,
                "iceServers": build_ice_servers(),
            }

    def _get_viewer_locked(self, viewer_id: str, viewer_token: str) -> dict[str, Any]:
        v = self._viewers.get(viewer_id)
        if v is None or not viewer_token or not hmac.compare_digest(viewer_token, v["token"]):
            raise NotFoundError("Сессия зрителя не найдена.")
        return v

    def poll_viewer(self, viewer_id: str, viewer_token: str) -> dict[str, Any]:
        now = time.monotonic()
        with self._lock:
            self._prune_locked(now)
            if not self._active:
                return {"active": False, "offer": None}
            v = self._viewers.get(viewer_id)
            if v is None or not viewer_token or not hmac.compare_digest(viewer_token, v["token"]):
                return {"active": False, "offer": None}
            v["last_seen"] = now
            return {"active": True, "sessionId": self._session_id, "offer": v["offer"]}

    def set_answer(self, viewer_id: str, viewer_token: str, answer: Any) -> None:
        clean_answer = _validate_sdp(answer, "answer")
        now = time.monotonic()
        with self._lock:
            self._prune_locked(now)
            if not self._active:
                raise ConflictError("Прямой эфир завершён.")
            v = self._get_viewer_locked(viewer_id, viewer_token)
            v["answer"] = clean_answer
            v["answer_delivered"] = False
            v["last_seen"] = now

    def leave_viewer(self, viewer_id: str, viewer_token: str) -> None:
        with self._lock:
            v = self._viewers.get(viewer_id)
            if v is not None and viewer_token and hmac.compare_digest(viewer_token, v["token"]):
                self._viewers.pop(viewer_id, None)


class NesterovHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    # A cold page opens several parallel connections per browser via Nginx.
    request_queue_size = 128

    def __init__(
        self,
        server_address: tuple[str, int],
        *,
        db: Database,
        public_dir: Path,
        admin_password: str,
        rate_limiter: SlidingWindowRateLimiter,
        attachment_rate_limiter: SlidingWindowRateLimiter | None = None,
        login_rate_limiter: SlidingWindowRateLimiter | None = None,
        stt_rate_limiter: SlidingWindowRateLimiter | None = None,
        quiet: bool = False,
    ) -> None:
        self.db = db
        self.public_dir = public_dir.resolve()
        self.admin_password = admin_password
        self.rate_limiter = rate_limiter
        self.form_secret = secrets.token_bytes(32)
        self.network_limiter = SlidingWindowRateLimiter(
            max_requests=max(60, rate_limiter.max_requests), window_seconds=rate_limiter.window_seconds
        )
        self.attachment_rate_limiter = (
            attachment_rate_limiter
            if attachment_rate_limiter is not None
            else SlidingWindowRateLimiter(max_requests=60, window_seconds=60.0)
        )
        self.login_rate_limiter = (
            login_rate_limiter
            if login_rate_limiter is not None
            else SlidingWindowRateLimiter(max_requests=15, window_seconds=60.0)
        )
        self.stt_rate_limiter = (
            stt_rate_limiter
            if stt_rate_limiter is not None
            else SlidingWindowRateLimiter(max_requests=15, window_seconds=60.0)
        )
        self.history_limiter = SlidingWindowRateLimiter(max_requests=120, window_seconds=60.0)
        self.viewer_rate_limiter = SlidingWindowRateLimiter(max_requests=25, window_seconds=60.0)
        self.comment_rate_limiter = SlidingWindowRateLimiter(max_requests=10, window_seconds=60.0)
        self.comment_network_limiter = SlidingWindowRateLimiter(max_requests=60, window_seconds=60.0)
        self.signaling = BroadcastSignaling()
        self.quiet = quiet
        super().__init__(server_address, NesterovRequestHandler)


@lru_cache(maxsize=24)
def _compress_static(data: bytes) -> bytes:
    return gzip.compress(data, compresslevel=5, mtime=0)


class NesterovRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server: NesterovHTTPServer

    def log_message(self, format: str, *args: Any) -> None:
        if self.server.quiet:
            return
        try:
            message = format % args if args else str(format)
        except Exception:
            message = f"{format} {args}"
        masked = _TOKEN_LOG_RE.sub("token=***", message)
        super().log_message("%s", masked)

    # ------------------------------------------------------------------
    # Базовые HTTP-хелперы
    # ------------------------------------------------------------------

    def _has_request_body(self) -> bool:
        if self.headers is None:
            return False
        if (self.headers.get("Transfer-Encoding") or "").strip():
            return True
        for raw_len in self.headers.get_all("Content-Length") or ():
            stripped = raw_len.strip()
            if not stripped:
                continue
            try:
                if int(stripped) > 0:
                    return True
            except ValueError:
                return True
        return False

    def _should_close_connection(self) -> bool:
        if self.close_connection or (
            not getattr(self, "_body_read", False) and self._has_request_body()
        ):
            self.close_connection = True
            return True
        return False

    def _client_ip(self) -> str:
        # Only the local Nginx overwrites X-Real-IP. Ignore forwarded headers on a LAN bind.
        peer = self.client_address[0]
        if peer == "127.0.0.1" and self.server.server_address[0] == "127.0.0.1":
            try:
                return str(ipaddress.ip_address(self.headers.get("X-Real-IP", "").strip()))
            except ValueError:
                pass
        return peer

    def _form_signature(self, nonce: str) -> str:
        return hmac.digest(self.server.form_secret, nonce.encode("ascii"), "sha256").hex()

    def _form_session(self) -> str:
        raw = self.headers.get("Cookie", "")
        match = re.search(r"(?:^|;\s*)nest_forms=([a-f0-9]{32})\.([a-f0-9]{64})(?:;|$)", raw)
        if match and hmac.compare_digest(self._form_signature(match[1]), match[2]):
            return match[1]
        return ""

    def _form_cookie(self) -> list[tuple[str, str]]:
        if self._form_session():
            return []
        nonce = secrets.token_hex(16)
        secure = "; Secure" if self._is_https_request() else ""
        return [("Set-Cookie", f"nest_forms={nonce}.{self._form_signature(nonce)}; "
                f"Path=/api; HttpOnly; SameSite=Lax{secure}")]

    def _allow_form(self, kind: str, session: str) -> bool:
        ip = self._client_ip()
        # No cookie still gets the original per-IP limit. Rotating cookies cannot
        # bypass the network ceiling, and a blocked browser cannot consume it.
        key = "browser:" + session if session else "ip:" + ip
        for limiter, scope in ((self.server.rate_limiter, key), (self.server.network_limiter, ip)):
            allowed, retry = limiter.allow(kind + ":" + scope)
            if not allowed:
                self._send_error_json(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    f"Слишком много отправок (лимит {limiter.max_requests} в минуту). Повторите через {retry} с.",
                    [("Retry-After", str(retry))],
                )
                return False
        return True

    def _is_https_request(self) -> bool:
        proto = (self.headers.get("X-Forwarded-Proto") or "").split(",")[0].strip().lower()
        return proto == "https"

    def _send_common_security_headers(self, *, is_api: bool) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Referrer-Policy", "no-referrer")
        if is_api:
            self.send_header("Cache-Control", "no-store")

    def _send_json(
        self,
        status: int | HTTPStatus,
        payload: dict[str, Any],
        extra_headers: list[tuple[str, str]] | None = None,
    ) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        should_close = self._should_close_connection()
        has_conn_hdr = any(name.lower() == "connection" for name, _ in (extra_headers or ()))
        self.send_response(int(status))
        self._send_common_security_headers(is_api=True)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if extra_headers:
            for name, value in extra_headers:
                self.send_header(name, value)
        if should_close and not has_conn_hdr:
            self.send_header("Connection", "close")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _send_error_json(
        self,
        status: int | HTTPStatus,
        message: str,
        extra_headers: list[tuple[str, str]] | None = None,
    ) -> None:
        self._send_json(status, {"error": message}, extra_headers=extra_headers)

    def _send_range_not_satisfiable(self, total: int) -> None:
        should_close = self._should_close_connection()
        self.send_response(int(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE))
        self._send_common_security_headers(is_api=True)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes */{total}")
        self.send_header("Content-Length", "0")
        if should_close:
            self.send_header("Connection", "close")
        self.end_headers()

    def _send_binary(
        self,
        data: bytes,
        mime_type: str,
        ascii_filename: str,
    ) -> None:
        total = len(data)
        range_hdr = (self.headers.get("Range") or "").strip()
        start, end = 0, total - 1
        status = HTTPStatus.OK
        if range_hdr.lower().startswith("bytes=") and "," not in range_hdr:
            spec = range_hdr[6:].strip()
            s_part, sep, e_part = spec.partition("-")
            if sep:
                s_ok = s_part.isascii() and s_part.isdigit()
                e_ok = e_part.isascii() and e_part.isdigit()
                if s_part == "" and e_ok:
                    suffix = int(e_part)
                    if total == 0 or suffix == 0:
                        self._send_range_not_satisfiable(total)
                        return
                    start = max(0, total - suffix)
                    end = total - 1
                    status = HTTPStatus.PARTIAL_CONTENT
                elif s_ok and (e_part == "" or e_ok):
                    req_start = int(s_part)
                    req_end = int(e_part) if e_part else total - 1
                    if total == 0 or req_start >= total or req_start > req_end:
                        self._send_range_not_satisfiable(total)
                        return
                    start = req_start
                    end = min(req_end, total - 1)
                    status = HTTPStatus.PARTIAL_CONTENT
        chunk = data[start : end + 1] if total > 0 else b""
        should_close = self._should_close_connection()
        self.send_response(int(status))
        self._send_common_security_headers(is_api=True)
        self.send_header("Content-Type", mime_type)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(len(chunk)))
        if status == HTTPStatus.PARTIAL_CONTENT:
            self.send_header("Content-Range", f"bytes {start}-{end}/{total}")
        self.send_header("Content-Disposition", f'inline; filename="{ascii_filename}"')
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; img-src 'self'; media-src 'self'",
        )
        if should_close:
            self.send_header("Connection", "close")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(chunk)

    def _read_json_body(
        self,
        *,
        allow_empty: bool = False,
        max_bytes: int = MAX_BODY_BYTES,
    ) -> dict[str, Any]:
        raw_len = self.headers.get("Content-Length")
        transfer_encoding = (self.headers.get("Transfer-Encoding") or "").lower()
        if "chunked" in transfer_encoding:
            raise BadRequestError("Передача chunked не поддерживается; укажите Content-Length.")

        if raw_len is None or raw_len.strip() == "":
            if allow_empty:
                return {}
            raise BadRequestError("Ожидается JSON-тело запроса.")

        try:
            length = int(raw_len.strip())
        except ValueError as exc:
            raise BadRequestError("Некорректный заголовок Content-Length.") from exc

        limit_kb = max(1, round(max_bytes / 1024))
        if length < 0:
            raise BadRequestError("Некорректный заголовок Content-Length.")
        if length > max_bytes:
            raise PayloadTooLargeError(f"Размер тела запроса превышает допустимый лимит {limit_kb} КБ.")
        if length == 0:
            self._body_read = True
            if allow_empty:
                return {}
            raise BadRequestError("Тело запроса не может быть пустым.")

        raw_bytes = self.rfile.read(length)
        if len(raw_bytes) == length:
            self._body_read = True
        if len(raw_bytes) > max_bytes:
            raise PayloadTooLargeError(f"Размер тела запроса превышает допустимый лимит {limit_kb} КБ.")

        try:
            text = raw_bytes.decode("utf-8")
            parsed = json.loads(text)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise BadRequestError("Некорректный JSON в теле запроса.") from exc

        if not isinstance(parsed, dict):
            raise BadRequestError("Тело запроса должно быть JSON-объектом.")
        return parsed

    def _extract_admin_token_with_source(self) -> tuple[str | None, str | None]:
        header_token = (self.headers.get("X-Admin-Token") or "").strip()
        if header_token:
            return header_token, "header"

        cookie_header = self.headers.get("Cookie")
        if not cookie_header:
            return None, None

        try:
            cookie: SimpleCookie = SimpleCookie()
            cookie.load(cookie_header)
            morsel = cookie.get(ADMIN_COOKIE_NAME)
            if morsel is not None and morsel.value.strip():
                return morsel.value.strip(), "cookie"
        except CookieError:
            pass

        # Запасной разбор на случай нестандартных куки в заголовке
        for part in cookie_header.split(";"):
            name, sep, value = part.strip().partition("=")
            if sep and name.strip() == ADMIN_COOKIE_NAME and value.strip():
                return value.strip(), "cookie"
        return None, None

    def _extract_admin_token(self) -> str | None:
        return self._extract_admin_token_with_source()[0]

    def _require_admin_session(self) -> dict[str, Any] | None:
        token, source = self._extract_admin_token_with_source()
        session = self.server.db.get_admin_session(token)
        if session is None:
            self._admin_auth_source = None
            self._send_error_json(
                HTTPStatus.UNAUTHORIZED,
                "Требуется авторизация сотрудника.",
            )
            return None
        self._admin_auth_source = source
        return session

    def _check_admin_csrf(self, method: str) -> bool:
        sec_fetch_site = self.headers.get("Sec-Fetch-Site")
        if sec_fetch_site is not None and sec_fetch_site.strip().lower() != "same-origin":
            self._send_error_json(
                HTTPStatus.FORBIDDEN,
                "Запрос отклонён проверкой безопасности (Sec-Fetch-Site).",
            )
            return False

        origin = self.headers.get("Origin")
        if origin is not None:
            origin_clean = origin.strip()
            host = (self.headers.get("Host") or "").strip().lower()
            try:
                origin_parts = urlsplit(origin_clean)
            except ValueError:
                origin_parts = None
            origin_netloc = (origin_parts.netloc or "").strip().lower() if origin_parts else ""
            origin_scheme = (origin_parts.scheme or "").strip().lower() if origin_parts else ""
            if not host or not origin_netloc or origin_scheme not in ("http", "https") or origin_netloc != host:
                self._send_error_json(
                    HTTPStatus.FORBIDDEN,
                    "Запрос отклонён проверкой безопасности (Origin).",
                )
                return False

        if method in ("POST", "PATCH") and self._has_request_body():
            content_type = (self.headers.get("Content-Type") or "").strip().lower()
            media_type = content_type.split(";", 1)[0].strip()
            if media_type != "application/json":
                self._send_error_json(
                    HTTPStatus.UNSUPPORTED_MEDIA_TYPE,
                    "Ожидается заголовок Content-Type: application/json.",
                )
                return False
        return True

    @staticmethod
    def _extract_single_segment(path: str, prefix: str) -> str | None:
        if not path.startswith(prefix):
            return None
        rest = path[len(prefix):]
        if not rest or "/" in rest:
            return None
        return unquote(rest)

    # ------------------------------------------------------------------
    # Отдача статики из public/
    # ------------------------------------------------------------------

    def _resolve_static_file(self, raw_path: str) -> Path | None:
        if "\x00" in raw_path or "\\" in raw_path:
            return None
        if "%00" in raw_path.lower() or "%5c" in raw_path.lower():
            return None

        decoded = unquote(raw_path)
        if "\x00" in decoded or "\\" in decoded:
            return None

        if decoded in ("", "/", "/index.html"):
            rel_parts = ["index.html"]
        elif decoded in ("/admin", "/admin/"):
            rel_parts = ["admin.html"]
        else:
            rel_parts = [p for p in decoded.lstrip("/").split("/") if p]
            if not rel_parts:
                rel_parts = ["index.html"]

        for part in rel_parts:
            if part in (".", "..") or part.startswith("."):
                return None

        candidate = (self.server.public_dir.joinpath(*rel_parts)).resolve()
        if not candidate.is_relative_to(self.server.public_dir):
            return None
        if not candidate.is_file():
            return None
        return candidate

    def _serve_static(self, raw_path: str) -> None:
        target = self._resolve_static_file(raw_path)
        if target is None:
            body = b"404 Not Found"
            self.send_response(HTTPStatus.NOT_FOUND)
            self._send_common_security_headers(is_api=False)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
            return

        suffix = target.suffix.lower()
        content_type = STATIC_CONTENT_TYPES.get(suffix)
        if content_type is None:
            guessed, _ = mimetypes.guess_type(str(target))
            content_type = guessed or "application/octet-stream"

        data = target.read_bytes()
        # This cache applies only to public files, never to the API or resident uploads.
        tag = 'W/"' + hashlib.sha256(data).hexdigest() + '"'
        unchanged = tag in [v.strip() for v in self.headers.get("If-None-Match", "").split(",")]
        self.send_response(HTTPStatus.NOT_MODIFIED if unchanged else HTTPStatus.OK)
        self._send_common_security_headers(is_api=False)
        self.send_header("ETag", tag)
        # Revalidate HTML and application code, reuse static photos and fonts across visits.
        reusable = suffix in (".jpg", ".webp", ".png", ".woff2", ".ico")
        self.send_header("Cache-Control", "public, max-age=3600" if reusable else "no-cache")
        self.send_header("Vary", "Accept-Encoding")
        if unchanged:
            self.end_headers()
            return
        if suffix in (".html", ".js", ".css", ".svg") and 1024 <= len(data) <= 1024 * 1024:
            for option in self.headers.get("Accept-Encoding", "").lower().split(","):
                name, _, params = option.strip().partition(";")
                if name.strip() == "gzip" and not re.fullmatch(r"\s*q\s*=\s*0(?:\.0*)?\s*", params):
                    data = _compress_static(data)
                    self.send_header("Content-Encoding", "gzip")
                    break
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    # ------------------------------------------------------------------
    # Диспетчеризация HTTP-методов
    # ------------------------------------------------------------------

    def _dispatch(self) -> None:
        self._body_read = False
        self._admin_auth_source: str | None = None
        parsed = urlsplit(self.path)
        raw_path = parsed.path or "/"
        query = parse_qs(parsed.query, keep_blank_values=False)

        if not raw_path.startswith("/api/"):
            if self.command in ("GET", "HEAD"):
                self._serve_static(raw_path)
            else:
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Метод не поддерживается.")
            return

        try:
            self._dispatch_api(raw_path, query)
        except PayloadTooLargeError as exc:
            self.close_connection = True
            self._send_error_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, str(exc))
        except BadRequestError as exc:
            self.close_connection = True
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))
        except ValidationError as exc:
            self._send_error_json(HTTPStatus.BAD_REQUEST, str(exc))
        except PermissionError as exc:
            self._send_error_json(HTTPStatus.FORBIDDEN, str(exc))
        except NotFoundError as exc:
            self._send_error_json(HTTPStatus.NOT_FOUND, str(exc))
        except ConflictError as exc:
            self._send_error_json(HTTPStatus.CONFLICT, str(exc))
        except Exception:
            self._send_error_json(
                HTTPStatus.INTERNAL_SERVER_ERROR,
                "Внутренняя ошибка сервера.",
            )

    def _dispatch_api(self, raw_path: str, query: dict[str, list[str]]) -> None:
        method = self.command
        if method == "HEAD":
            method = "GET"

        # 1. GET /api/health
        if raw_path == "/api/health":
            if method != "GET":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только GET.", [("Allow", "GET")])
                return
            default_admin_pass = bool(
                hmac.compare_digest(
                    self.server.admin_password.encode("utf-8"),
                    DEFAULT_ADMIN_PASS.encode("utf-8"),
                )
            )
            stt_info = stt_status()
            if self.server.db.health_check():
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "mode": "sqlite",
                        "db": "ready",
                        "version": API_VERSION,
                        "defaultAdminPass": default_admin_pass,
                        "stt": stt_info,
                    },
                    extra_headers=self._form_cookie(),
                )
            else:
                self._send_json(
                    HTTPStatus.SERVICE_UNAVAILABLE,
                    {
                        "ok": False,
                        "mode": "sqlite",
                        "db": "error",
                        "version": API_VERSION,
                        "defaultAdminPass": default_admin_pass,
                        "stt": stt_info,
                    },
                )
            return

        # 2b. POST /api/stt (локальная офлайн-расшифровка аудио без облака)
        if raw_path in ("/api/stt", "/api/stt/"):
            if method != "POST":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                return
            client_ip = self._client_ip()
            allowed, retry_after = self.server.stt_rate_limiter.allow(client_ip)
            if not allowed:
                self._send_error_json(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    "Превышен лимит запросов на расшифровку (15 в минуту). Повторите попытку позже.",
                    [("Retry-After", str(retry_after))],
                )
                return
            if not stt_status()["available"]:
                self._send_error_json(
                    HTTPStatus.SERVICE_UNAVAILABLE,
                    "Локальная модель расшифровки речи не подключена на сервере.",
                )
                return
            body = self._read_json_body(max_bytes=MAX_MEDIA_BODY_BYTES)
            raw_audio, clean_mime = self.server.db.decode_and_validate_audio_b64(
                body.get("mimeType"),
                body.get("dataBase64"),
            )
            try:
                result = transcribe_audio_bytes(raw_audio, clean_mime)
            except SttUnavailableError as exc:
                self._send_error_json(HTTPStatus.SERVICE_UNAVAILABLE, str(exc))
                return
            except ValueError as exc:
                raise ValidationError(str(exc)) from exc
            self._send_json(HTTPStatus.OK, {"ok": True, **result})
            return

        # 2. GET /api/catalog
        if raw_path == "/api/catalog":
            if method != "GET":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только GET.", [("Allow", "GET")])
                return
            catalog = self.server.db.get_catalog()
            catalog["broadcast"] = self._enrich_broadcast(catalog["broadcast"])
            self._send_json(HTTPStatus.OK, catalog)
            return

        # 2b2. GET /api/broadcast/status (лёгкий статус эфира для главной)
        if raw_path in ("/api/broadcast/status", "/api/broadcast/status/"):
            if method != "GET":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только GET.", [("Allow", "GET")])
                return
            bcast = self._enrich_broadcast(self.server.db.get_broadcast())
            self._send_json(HTTPStatus.OK, {"ok": True, "broadcast": bcast})
            return

        # 2b3. WebRTC viewer signaling (публичный зритель с изолированным viewerToken)
        if raw_path in ("/api/broadcast/viewers", "/api/broadcast/viewers/"):
            if method != "POST":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                return
            client_ip = self._client_ip()
            allowed, retry_after = self.server.viewer_rate_limiter.allow(client_ip)
            if not allowed:
                self._send_error_json(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    f"Слишком много подключений к эфиру. Повторите через {retry_after} с.",
                    [("Retry-After", str(retry_after))],
                )
                return
            self._read_json_body(allow_empty=True)
            joined = self.server.signaling.join_viewer()
            self._send_json(HTTPStatus.CREATED, {"ok": True, **joined})
            return

        if raw_path == "/api/broadcast/viewers/poll":
            if method != "POST":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                return
            body = self._read_json_body()
            res = self.server.signaling.poll_viewer(
                str(body.get("viewerId") or ""), str(body.get("viewerToken") or "")
            )
            self._send_json(HTTPStatus.OK, {"ok": True, **res})
            return

        if raw_path == "/api/broadcast/viewers/answer":
            if method != "POST":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                return
            body = self._read_json_body()
            self.server.signaling.set_answer(
                str(body.get("viewerId") or ""), str(body.get("viewerToken") or ""), body.get("answer")
            )
            self._send_json(HTTPStatus.OK, {"ok": True})
            return

        if raw_path == "/api/broadcast/viewers/leave":
            if method != "POST":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                return
            body = self._read_json_body(allow_empty=True)
            self.server.signaling.leave_viewer(
                str(body.get("viewerId") or ""), str(body.get("viewerToken") or "")
            )
            self._send_json(HTTPStatus.OK, {"ok": True})
            return

        # 2c. POST /api/broadcast/questions (публичная подача вопроса к эфиру; список закрыт)
        if raw_path in ("/api/broadcast/comments", "/api/broadcast/comments/"):
            if method == "GET":
                is_live = self._is_broadcast_live()
                items = (
                    self.server.db.list_broadcast_comments(include_hidden=False, limit=100)
                    if is_live
                    else []
                )
                self._send_json(
                    HTTPStatus.OK,
                    {"ok": True, "live": is_live, "comments": items},
                    extra_headers=[("Cache-Control", "no-store")],
                )
                return
            if method == "POST":
                if not self._check_admin_csrf("POST"):
                    return
                session_id = self._form_session()
                ip = self._client_ip()
                key = "browser:" + session_id if session_id else "ip:" + ip
                for limiter, scope in (
                    (self.server.comment_rate_limiter, key),
                    (self.server.comment_network_limiter, ip),
                ):
                    allowed, retry = limiter.allow("comment:" + scope)
                    if not allowed:
                        self._send_error_json(
                            HTTPStatus.TOO_MANY_REQUESTS,
                            f"Слишком много комментариев (лимит {limiter.max_requests} в минуту). Повторите через {retry} с.",
                            [("Retry-After", str(retry))],
                        )
                        return
                body = self._read_json_body()
                if not self._is_broadcast_live():
                    raise ConflictError("Комментарии доступны только во время прямого эфира.")
                created_c = self.server.db.create_broadcast_comment(
                    body=body.get("body", body.get("text", "")),
                    locality=body.get("locality", "Весь округ"),
                    author_name=body.get("authorName", body.get("author_name", "")),
                    is_staff=False,
                )
                self._send_json(
                    HTTPStatus.CREATED,
                    {"ok": True, "comment": created_c},
                    extra_headers=None if session_id else self._form_cookie(),
                )
                return
            self._send_error_json(
                HTTPStatus.METHOD_NOT_ALLOWED,
                "Разрешены только GET и POST.",
                [("Allow", "GET, POST")],
            )
            return

        if raw_path in ("/api/broadcast/questions", "/api/broadcast/questions/"):
            if method != "POST":
                self._send_error_json(
                    HTTPStatus.METHOD_NOT_ALLOWED,
                    "Публичный список вопросов недоступен. Используйте POST.",
                    [("Allow", "POST")],
                )
                return
            session_id = self._form_session()
            if not self._allow_form("question", session_id):
                return
            body = self._read_json_body()
            if self.server.signaling.status_snapshot()[0]:
                raise ConflictError("Видеоконференция уже началась. Приём вопросов закрыт.")
            created_q = self.server.db.create_broadcast_question(
                question=body.get("question", ""),
                locality=body.get("locality", "Весь округ"),
                author_name=body.get("authorName", body.get("author_name", "")),
            )
            self._send_json(HTTPStatus.CREATED, {"ok": True, **created_q})
            return

        # 3. POST /api/reports (публичного GET-списка чужих заявок НЕТ)
        if raw_path in ("/api/reports", "/api/reports/"):
            if method != "POST":
                self._send_error_json(
                    HTTPStatus.METHOD_NOT_ALLOWED,
                    "Публичный список заявок недоступен. Используйте POST для подачи заявки.",
                    [("Allow", "POST")],
                )
                return
            session_id = self._form_session()
            if not self._allow_form("report", session_id):
                return
            body = self._read_json_body()
            idem_key = body.get("idempotencyKey")
            if idem_key is None:
                header_idem = (self.headers.get("Idempotency-Key") or "").strip()
                if header_idem:
                    idem_key = header_idem
            result, created = self.server.db.create_report(
                text=body.get("text"),
                locality=body.get("locality"),
                location=body.get("location"),
                idempotency_key=idem_key,
                auth_stub=body.get("authStub"),
                form_session=session_id,
                media_fingerprint=body.get("mediaFingerprint", ""),
            )
            self._send_json(HTTPStatus.CREATED if created else HTTPStatus.OK, result)
            return

        if raw_path == "/api/reports/check-history":
            if method != "POST":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                return
            allowed, retry = self.server.history_limiter.allow(self._client_ip())
            if not allowed:
                self._send_error_json(HTTPStatus.TOO_MANY_REQUESTS, "Повторите позже.", [("Retry-After", str(retry))])
                return
            body = self._read_json_body()
            valid = self.server.db.check_report_history(body.get("entries"))
            self._send_json(HTTPStatus.OK, {"valid": valid})
            return

        # 3b. Вложения учебной заявки: POST /api/reports/<id>/attachments и GET /api/reports/<id>/attachments/<att_id>
        if raw_path.startswith("/api/reports/") and "/attachments" in raw_path[len("/api/reports/"):]:
            tail = raw_path[len("/api/reports/"):]
            parts = [unquote(p) for p in tail.split("/") if p != ""]
            token = (query.get("token") or [""])[0] or (self.headers.get("X-Track-Token") or "").strip()
            if len(parts) == 2 and parts[1] == "attachments":
                if method != "POST":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                    return
                client_ip = self._client_ip()
                allowed, retry_after = self.server.attachment_rate_limiter.allow(client_ip)
                if not allowed:
                    self._send_error_json(
                        HTTPStatus.TOO_MANY_REQUESTS,
                        "Превышен лимит запросов. Повторите попытку позже.",
                        [("Retry-After", str(retry_after))],
                    )
                    return
                video = self.headers.get("X-Attachment-Kind") == "video"
                if video and not _VIDEO_UPLOAD.acquire(blocking=False):
                    self._send_error_json(HTTPStatus.SERVICE_UNAVAILABLE, "Повторите загрузку видео через минуту.")
                    return
                try:
                    body = self._read_json_body(max_bytes=14 * 1024 * 1024 if video else MAX_MEDIA_BODY_BYTES)
                    if video and body.get("kind") != "video":
                        raise BadRequestError("Ожидалось видео.")
                    idem_key = body.get("idempotencyKey")
                    if idem_key is None:
                        header_idem = (self.headers.get("Idempotency-Key") or "").strip()
                        if header_idem:
                            idem_key = header_idem
                    meta, created = self.server.db.add_report_attachment(
                        parts[0],
                        token,
                        kind=body.get("kind"),
                        filename=body.get("filename"),
                        mime_type=body.get("mimeType"),
                        data_b64=body.get("dataBase64"),
                        original_size_bytes=body.get("originalSizeBytes"),
                        exif_stripped=bool(body.get("exifStripped", False)),
                        duration_sec=body.get("durationSec"),
                        transcript=body.get("transcript"),
                        idempotency_key=idem_key,
                    )
                finally:
                    if video:
                        _VIDEO_UPLOAD.release()
                self._send_json(
                    HTTPStatus.CREATED if created else HTTPStatus.OK,
                    {"ok": True, "attachment": meta},
                )
                return
            if len(parts) == 3 and parts[1] == "attachments":
                if method not in ("GET", "HEAD"):
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только GET.", [("Allow", "GET")])
                    return
                try:
                    att_id = int(parts[2])
                except ValueError as exc:
                    raise ValidationError("Некорректный идентификатор вложения.") from exc
                blob, mime_type, ascii_name = self.server.db.get_attachment_blob(
                    att_id,
                    ticket_id=parts[0],
                    track_token=token,
                    is_admin=False,
                )
                self._send_binary(blob, mime_type, ascii_name)
                return

        # 4. GET /api/reports/<ticket_id>?token=<trackToken>
        report_id = self._extract_single_segment(raw_path, "/api/reports/")
        if report_id is not None:
            if method != "GET":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только GET.", [("Allow", "GET")])
                return
            token = (query.get("token") or [""])[0]
            if not token:
                token = (self.headers.get("X-Track-Token") or "").strip()
            payload = self.server.db.get_public_report(report_id, token)
            self._send_json(HTTPStatus.OK, payload)
            return

        # 5. Админ-авторизация: login / session / logout
        if raw_path == "/api/admin/login":
            if method != "POST":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                return
            client_ip = self._client_ip()
            allowed, retry_after = self.server.login_rate_limiter.allow(client_ip)
            if not allowed:
                self._send_error_json(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    "Превышен лимит попыток входа (15 в минуту). Повторите попытку позже.",
                    [("Retry-After", str(retry_after))],
                )
                return
            body = self._read_json_body()
            password = body.get("password")
            if not isinstance(password, str) or not hmac.compare_digest(
                password.encode("utf-8"),
                self.server.admin_password.encode("utf-8"),
            ):
                self._send_error_json(HTTPStatus.UNAUTHORIZED, "Неверный код доступа сотрудника.")
                return
            session = self.server.db.create_admin_session(role="staff", ttl_hours=24)
            secure_attr = "; Secure" if self._is_https_request() else ""
            cookie_val = (
                f"{ADMIN_COOKIE_NAME}={session['token']}; "
                f"HttpOnly; SameSite=Strict; Path=/api/admin; Max-Age=86400{secure_attr}"
            )
            self._send_json(
                HTTPStatus.OK,
                {"ok": True, "token": session["token"], "role": session["role"]},
                extra_headers=[("Set-Cookie", cookie_val)],
            )
            return

        if raw_path == "/api/admin/session":
            if method != "GET":
                self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только GET.", [("Allow", "GET")])
                return
            token = self._extract_admin_token()
            session = self.server.db.get_admin_session(token)
            if session is None:
                self._send_json(HTTPStatus.OK, {"authenticated": False, "role": None})
            else:
                self._send_json(HTTPStatus.OK, {"authenticated": True, "role": session["role"]})
            return

        # Все остальные /api/admin/* требуют действующую сессию
        if raw_path.startswith("/api/admin/"):
            session = self._require_admin_session()
            if session is None:
                return
            if method in ("POST", "PATCH", "DELETE") and self._admin_auth_source == "cookie":
                if not self._check_admin_csrf(method):
                    return
            actor = str(session["role"])

            if raw_path == "/api/admin/logout":
                if method != "POST":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                    return
                self._read_json_body(allow_empty=True)
                self.server.db.delete_admin_session(session["token"])
                secure_attr = "; Secure" if self._is_https_request() else ""
                clear_cookie = (
                    f"{ADMIN_COOKIE_NAME}=; "
                    f"HttpOnly; SameSite=Strict; Path=/api/admin; Max-Age=0{secure_attr}"
                )
                self._send_json(
                    HTTPStatus.OK,
                    {"ok": True},
                    extra_headers=[("Set-Cookie", clear_cookie)],
                )
                return

            # 6. CRM: GET /api/admin/tickets
            if raw_path in ("/api/admin/tickets", "/api/admin/tickets/"):
                if method != "GET":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только GET.", [("Allow", "GET")])
                    return
                status_filter = (query.get("status") or [None])[0]
                q_filter = (query.get("q") or [None])[0]
                sort_param = (query.get("sort") or [None])[0]
                raw_dept = (query.get("department_id") or query.get("departmentId") or [None])[0]
                dept_filter: int | None = None
                if raw_dept is not None and raw_dept.strip() != "":
                    try:
                        dept_filter = int(raw_dept.strip())
                    except ValueError as exc:
                        raise ValidationError("Параметр department_id должен быть целым числом.") from exc
                data = self.server.db.list_admin_tickets(
                    status=status_filter,
                    department_id=dept_filter,
                    q=q_filter,
                    sort=sort_param,
                )
                self._send_json(HTTPStatus.OK, data)
                return

            # 6c. CRM: POST /api/admin/attachments/<att_id>/transcribe
            if raw_path.startswith("/api/admin/attachments/") and raw_path.endswith("/transcribe"):
                inner = raw_path[len("/api/admin/attachments/") : -len("/transcribe")].strip("/")
                if inner and "/" not in inner:
                    if method != "POST":
                        self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                        return
                    self._read_json_body(allow_empty=True)
                    if not stt_status()["available"]:
                        self._send_error_json(
                            HTTPStatus.SERVICE_UNAVAILABLE,
                            "Локальная модель расшифровки речи не подключена на сервере.",
                        )
                        return
                    try:
                        att_id = int(inner)
                    except ValueError as exc:
                        raise ValidationError("Некорректный идентификатор вложения.") from exc
                    blob, mime_type, _ = self.server.db.get_attachment_blob(att_id, is_admin=True)
                    if not mime_type.startswith("audio/"):
                        raise ValidationError("Расшифровка доступна только для аудиовложений.")
                    try:
                        result = transcribe_audio_bytes(blob, mime_type)
                    except SttUnavailableError as exc:
                        self._send_error_json(HTTPStatus.SERVICE_UNAVAILABLE, str(exc))
                        return
                    except ValueError as exc:
                        raise ValidationError(str(exc)) from exc
                    meta = None
                    if result["text"]:
                        meta = self.server.db.set_attachment_transcript(att_id, result["text"], actor=actor)
                    self._send_json(HTTPStatus.OK, {"ok": True, "attachment": meta, **result})
                    return

            # 6b. CRM: GET / DELETE /api/admin/attachments/<att_id>
            raw_att_id = self._extract_single_segment(raw_path, "/api/admin/attachments/")
            if raw_att_id is not None:
                if method == "DELETE":
                    if not raw_att_id.isdigit() or len(raw_att_id) > 18:
                        raise ValidationError("Проверьте номер файла.")
                    self.server.db.delete_attachment(int(raw_att_id), actor)
                    self._send_json(HTTPStatus.OK, {"ok": True})
                    return
                if method not in ("GET", "HEAD"):
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешены GET и DELETE.", [("Allow", "GET, HEAD, DELETE")])
                    return
                try:
                    att_id = int(raw_att_id)
                except ValueError as exc:
                    raise ValidationError("Некорректный идентификатор вложения.") from exc
                blob, mime_type, ascii_name = self.server.db.get_attachment_blob(
                    att_id,
                    is_admin=True,
                )
                self._send_binary(blob, mime_type, ascii_name)
                return

            # 6. CRM: PATCH /api/admin/tickets/<ticket_id>
            ticket_id = self._extract_single_segment(raw_path, "/api/admin/tickets/")
            if ticket_id is not None:
                if method == "DELETE":
                    self.server.db.delete_ticket(ticket_id, actor)
                    self._send_json(HTTPStatus.OK, {"ok": True})
                    return
                if method != "PATCH":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешены PATCH и DELETE.", [("Allow", "PATCH, DELETE")])
                    return
                body = self._read_json_body()
                updated = self.server.db.update_ticket(ticket_id, body, actor=actor)
                self._send_json(HTTPStatus.OK, {"ok": True, "ticket": updated})
                return

            # 7. CMS: GET /api/admin/content
            if raw_path == "/api/admin/content":
                if method != "GET":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только GET.", [("Allow", "GET")])
                    return
                content = self.server.db.get_admin_content()
                content["broadcast"] = self._enrich_broadcast(content["broadcast"], admin=True)
                self._send_json(HTTPStatus.OK, content)
                return

            # 7. CMS: POST /api/admin/publications
            if raw_path in ("/api/admin/publications", "/api/admin/publications/"):
                if method != "POST":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                    return
                body = self._read_json_body()
                created_pub = self.server.db.create_publication(body, actor=actor)
                self._send_json(HTTPStatus.CREATED, {"ok": True, "publication": created_pub})
                return

            # 7. CMS: PATCH / DELETE /api/admin/publications/<pub_id>
            pub_id = self._extract_single_segment(raw_path, "/api/admin/publications/")
            if pub_id is not None:
                if method == "PATCH":
                    body = self._read_json_body()
                    updated_pub = self.server.db.update_publication(pub_id, body, actor=actor)
                    self._send_json(HTTPStatus.OK, {"ok": True, "publication": updated_pub})
                    return
                if method == "DELETE":
                    deleted_id = self.server.db.delete_publication(pub_id, actor=actor)
                    self._send_json(HTTPStatus.OK, {"ok": True, "deleted": deleted_id})
                    return
                self._send_error_json(
                    HTTPStatus.METHOD_NOT_ALLOWED,
                    "Разрешены только PATCH и DELETE.",
                    [("Allow", "PATCH, DELETE")],
                )
                return

            # 7. CMS: PATCH /api/admin/documents/<num>
            doc_num = self._extract_single_segment(raw_path, "/api/admin/documents/")
            if doc_num is not None:
                if method != "PATCH":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только PATCH.", [("Allow", "PATCH")])
                    return
                body = self._read_json_body()
                updated_doc = self.server.db.update_document(doc_num, body, actor=actor)
                self._send_json(HTTPStatus.OK, {"ok": True, "document": updated_doc})
                return

            # 7. CMS: PATCH /api/admin/departments/<dept_id>
            raw_dept_id = self._extract_single_segment(raw_path, "/api/admin/departments/")
            if raw_dept_id is not None:
                if method != "PATCH":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только PATCH.", [("Allow", "PATCH")])
                    return
                try:
                    dept_id = int(raw_dept_id)
                except ValueError as exc:
                    raise ValidationError("Идентификатор отдела должен быть целым числом.") from exc
                body = self._read_json_body()
                updated_dept = self.server.db.update_department(dept_id, body, actor=actor)
                self._send_json(HTTPStatus.OK, {"ok": True, "department": updated_dept})
                return

            # 7. CMS: POST /api/admin/guides
            if raw_path in ("/api/admin/guides", "/api/admin/guides/"):
                if method != "POST":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                    return
                body = self._read_json_body()
                created_guide = self.server.db.create_guide(body, actor=actor)
                self._send_json(HTTPStatus.CREATED, {"ok": True, "guide": created_guide})
                return

            # 7. CMS: PATCH / DELETE /api/admin/guides/<guide_id>
            raw_guide_id = self._extract_single_segment(raw_path, "/api/admin/guides/")
            if raw_guide_id is not None:
                try:
                    guide_id = int(raw_guide_id)
                except ValueError as exc:
                    raise ValidationError("Идентификатор карточки гида должен быть целым числом.") from exc
                if method == "PATCH":
                    body = self._read_json_body()
                    updated_guide = self.server.db.update_guide(guide_id, body, actor=actor)
                    self._send_json(HTTPStatus.OK, {"ok": True, "guide": updated_guide})
                    return
                if method == "DELETE":
                    deleted_guide_id = self.server.db.delete_guide(guide_id, actor=actor)
                    self._send_json(HTTPStatus.OK, {"ok": True, "deleted": deleted_guide_id})
                    return
                self._send_error_json(
                    HTTPStatus.METHOD_NOT_ALLOWED,
                    "Разрешены только PATCH и DELETE.",
                    [("Allow", "PATCH, DELETE")],
                )
                return

            if (raw_path == "/api/admin/broadcast" and method == "DELETE") or (
                raw_path == "/api/admin/broadcast/archive" and method == "POST"
            ):
                if self.server.signaling.status_snapshot()[0]:
                    raise ConflictError("Сначала остановите студию.")
                self.server.db.remove_broadcast(archive=method == "POST", actor=actor)
                self._send_json(HTTPStatus.OK, {"ok": True})
                return
            recording = self._extract_single_segment(raw_path, "/api/admin/recordings/")
            if recording is not None and method == "DELETE":
                if not recording.isdigit() or len(recording) > 18:
                    raise ValidationError("Проверьте номер записи.")
                self.server.db.delete_recording(int(recording), actor)
                self._send_json(HTTPStatus.OK, {"ok": True})
                return

            # 7. CMS: PATCH /api/admin/broadcast
            if raw_path in ("/api/admin/broadcast", "/api/admin/broadcast/"):
                if method != "PATCH":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только PATCH.", [("Allow", "PATCH")])
                    return
                body = self._read_json_body()
                updated_bcast = self._enrich_broadcast(self.server.db.update_broadcast(body, actor=actor))
                self._send_json(HTTPStatus.OK, {"ok": True, "broadcast": updated_bcast})
                return

            # 7b. WebRTC studio signaling (только авторизованный сотрудник)
            if raw_path == "/api/admin/broadcast/studio/start":
                if method != "POST":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                    return
                self._read_json_body(allow_empty=True)
                self.server.db.close_broadcast_questions(actor=actor)
                started = self.server.signaling.start()
                self._send_json(HTTPStatus.OK, {"ok": True, **started})
                return

            if raw_path == "/api/admin/broadcast/studio/stop":
                if method != "POST":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                    return
                self._read_json_body(allow_empty=True)
                self.server.signaling.stop()
                self._send_json(HTTPStatus.OK, {"ok": True})
                return

            if raw_path == "/api/admin/broadcast/studio/poll":
                if method != "POST":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                    return
                body = self._read_json_body()
                polled = self.server.signaling.poll_host(str(body.get("sessionId") or ""))
                self._send_json(HTTPStatus.OK, {"ok": True, **polled})
                return

            if raw_path == "/api/admin/broadcast/studio/offer":
                if method != "POST":
                    self._send_error_json(HTTPStatus.METHOD_NOT_ALLOWED, "Разрешён только POST.", [("Allow", "POST")])
                    return
                body = self._read_json_body()
                self.server.signaling.set_offer(
                    str(body.get("sessionId") or ""),
                    str(body.get("viewerId") or ""),
                    body.get("offer"),
                )
                self._send_json(HTTPStatus.OK, {"ok": True})
                return

            # 7c. Комментарии прямого эфира (модерация и ответы ведущего)
            if raw_path in ("/api/admin/broadcast/comments", "/api/admin/broadcast/comments/"):
                if method == "GET":
                    self._send_json(
                        HTTPStatus.OK,
                        {
                            "ok": True,
                            "live": self._is_broadcast_live(),
                            "comments": self.server.db.list_broadcast_comments(include_hidden=True, limit=200),
                        },
                        extra_headers=[("Cache-Control", "no-store")],
                    )
                    return
                if method == "POST":
                    body = self._read_json_body()
                    if not self._is_broadcast_live():
                        raise ConflictError("Отправлять ответы в чат можно только во время прямого эфира.")
                    created_c = self.server.db.create_broadcast_comment(
                        body=body.get("body", body.get("text", "")),
                        author_name=body.get("authorName", body.get("author_name", "")),
                        is_staff=True,
                    )
                    self._send_json(HTTPStatus.CREATED, {"ok": True, "comment": created_c})
                    return
                if method == "DELETE":
                    deleted_n = self.server.db.clear_broadcast_comments(actor=actor)
                    self._send_json(HTTPStatus.OK, {"ok": True, "deleted": deleted_n})
                    return
                self._send_error_json(
                    HTTPStatus.METHOD_NOT_ALLOWED,
                    "Разрешены только GET, POST и DELETE.",
                    [("Allow", "GET, POST, DELETE")],
                )
                return

            raw_bc_id = self._extract_single_segment(raw_path, "/api/admin/broadcast/comments/")
            if raw_bc_id is not None:
                try:
                    bc_id = int(raw_bc_id)
                except ValueError as exc:
                    raise ValidationError("Идентификатор комментария должен быть целым числом.") from exc
                if method == "PATCH":
                    body = self._read_json_body()
                    updated_c = self.server.db.update_broadcast_comment(
                        bc_id, body.get("status", ""), actor=actor
                    )
                    self._send_json(HTTPStatus.OK, {"ok": True, "comment": updated_c})
                    return
                if method == "DELETE":
                    deleted_c = self.server.db.delete_broadcast_comment(bc_id, actor=actor)
                    self._send_json(HTTPStatus.OK, {"ok": True, "deleted": deleted_c})
                    return
                self._send_error_json(
                    HTTPStatus.METHOD_NOT_ALLOWED,
                    "Разрешены только PATCH и DELETE.",
                    [("Allow", "PATCH, DELETE")],
                )
                return

            # 7. CMS: PATCH / DELETE /api/admin/broadcast/questions/<qid>
            raw_bq_id = self._extract_single_segment(raw_path, "/api/admin/broadcast/questions/")
            if raw_bq_id is not None:
                try:
                    bq_id = int(raw_bq_id)
                except ValueError as exc:
                    raise ValidationError("Идентификатор вопроса должен быть целым числом.") from exc
                if method == "PATCH":
                    body = self._read_json_body()
                    updated_q = self.server.db.update_broadcast_question(
                        bq_id, body.get("status", ""), actor=actor
                    )
                    self._send_json(HTTPStatus.OK, {"ok": True, "question": updated_q})
                    return
                if method == "DELETE":
                    deleted_q = self.server.db.delete_broadcast_question(bq_id, actor=actor)
                    self._send_json(HTTPStatus.OK, {"ok": True, "deleted": deleted_q})
                    return
                self._send_error_json(
                    HTTPStatus.METHOD_NOT_ALLOWED,
                    "Разрешены только PATCH и DELETE.",
                    [("Allow", "PATCH, DELETE")],
                )
                return

        self._send_error_json(HTTPStatus.NOT_FOUND, "Эндпоинт не найден.")

    def _is_broadcast_live(self) -> bool:
        studio_live, _, _ = self.server.signaling.status_snapshot()
        if studio_live:
            return True
        cfg = self.server.db.get_broadcast()
        return cfg.get("status") == "live" and bool((cfg.get("streamUrl") or "").strip())

    def _enrich_broadcast(self, bcast: dict[str, Any], *, admin: bool = False) -> dict[str, Any]:
        studio_live, studio_viewers, session_id = self.server.signaling.status_snapshot()
        out = dict(bcast)
        out["recordings"] = self.server.db.list_recordings(include_hidden=admin)
        if not admin and out.get("status") == "hidden":
            out.update(title="", streamUrl="", speaker="", summary="", scheduledAt="", platformLabel="", questionsOpen=False)
        out["studioLive"] = studio_live
        out["studioViewers"] = studio_viewers
        out["studioSessionId"] = session_id if studio_live else ""
        if studio_live:
            out["questionsOpen"] = False
            out["status"] = "live"
        elif out.get("status") == "live" and not (out.get("streamUrl") or "").strip():
            # Защита от «зависшего» статуса В эфире без активной студии и без внешней ссылки
            out["status"] = "archive"
        return out

    def do_GET(self) -> None:
        self._dispatch()

    def do_HEAD(self) -> None:
        self._dispatch()

    def do_POST(self) -> None:
        self._dispatch()

    def do_PATCH(self) -> None:
        self._dispatch()

    def do_DELETE(self) -> None:
        self._dispatch()

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self._send_common_security_headers(is_api=True)
        self.send_header("Allow", "GET, HEAD, POST, PATCH, DELETE, OPTIONS")
        self.send_header("Content-Length", "0")
        self.end_headers()


def create_server(
    *,
    host: str = "127.0.0.1",
    port: int = 4173,
    db_path: str | Path | None = None,
    public_dir: str | Path | None = None,
    admin_password: str | None = None,
    rate_limit_max: int = 5,
    rate_limit_window: float = 60.0,
    attachment_rate_limiter: SlidingWindowRateLimiter | None = None,
    login_rate_limiter: SlidingWindowRateLimiter | None = None,
    quiet: bool = False,
) -> NesterovHTTPServer:
    resolved_db = Path(db_path) if db_path is not None else default_db_path()
    resolved_public = Path(public_dir) if public_dir is not None else (PROJECT_ROOT / "public")
    resolved_pass = (
        admin_password
        if admin_password is not None
        else os.environ.get("NESTEROV_ADMIN_PASS", DEFAULT_ADMIN_PASS)
    )
    db = Database(resolved_db)
    limiter = SlidingWindowRateLimiter(
        max_requests=rate_limit_max,
        window_seconds=rate_limit_window,
    )
    return NesterovHTTPServer(
        (host, port),
        db=db,
        public_dir=resolved_public,
        admin_password=resolved_pass,
        rate_limiter=limiter,
        attachment_rate_limiter=attachment_rate_limiter,
        login_rate_limiter=login_rate_limiter,
        quiet=quiet,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Локальный сервер портала «Нестеров рядом» (SQLite CRM + CMS)."
    )
    parser.add_argument("--host", default="127.0.0.1", help="Хост привязки (по умолчанию 127.0.0.1)")
    parser.add_argument("--port", type=int, default=4173, help="Порт (по умолчанию 4173)")
    parser.add_argument("--db", default=None, help="Путь к файлу SQLite (или env NESTEROV_DB)")
    parser.add_argument("--public-dir", default=None, help="Каталог статики (по умолчанию public/)")
    parser.add_argument("--quiet", action="store_true", help="Отключить логи запросов")
    args = parser.parse_args(argv)

    server = create_server(
        host=args.host,
        port=args.port,
        db_path=args.db,
        public_dir=args.public_dir,
        quiet=args.quiet,
    )
    bound_host, bound_port = server.server_address
    if not args.quiet:
        print(
            f"Сервер «Нестеров рядом» запущен на http://{bound_host}:{bound_port} "
            f"(БД: {server.db.db_path})",
            flush=True,
        )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
