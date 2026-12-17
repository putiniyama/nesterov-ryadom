"""Интеграционные тесты локального SQLite-бэкенда (CRM + CMS) «Нестеров рядом».

Используется только стандартная библиотека Python 3 (`unittest`, `urllib.request`).
Запуск:
    python3 "Нестеров рядом/tests/test_backend.py"
"""

from __future__ import annotations

import base64
from collections import deque
import http.client
import io
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.db import ConflictError, Database, route_report
from backend.server import (
    DEFAULT_ADMIN_PASS,
    NesterovRequestHandler,
    SlidingWindowRateLimiter,
    create_server,
)


class BackendTestBase(unittest.TestCase):
    admin_password = "test-staff-pass-2026"
    rate_limit_max = 100
    rate_limit_window = 60.0

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        self.db_path = self.tmp_path / "test_nesterov.db"
        self.server = create_server(
            host="127.0.0.1",
            port=0,
            db_path=self.db_path,
            public_dir=PROJECT_ROOT / "public",
            admin_password=self.admin_password,
            rate_limit_max=self.rate_limit_max,
            rate_limit_window=self.rate_limit_window,
            quiet=True,
        )
        host, port = self.server.server_address
        self.base_url = f"http://{host}:{port}"
        self.host = host
        self.port = port
        self._thread = threading.Thread(
            target=self.server.serve_forever,
            kwargs={"poll_interval": 0.05},
            daemon=True,
        )
        self._thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self._thread.join(timeout=3.0)
        self._tmpdir.cleanup()

    def request_raw(
        self,
        method: str,
        path: str,
        *,
        body: bytes | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], bytes]:
        req_headers = dict(headers or {})
        req = Request(self.base_url + path, data=body, headers=req_headers, method=method)
        try:
            with urlopen(req, timeout=5.0) as resp:
                return resp.status, dict(resp.headers.items()), resp.read()
        except HTTPError as err:
            return err.code, dict(err.headers.items()), err.read()

    def request_json(
        self,
        method: str,
        path: str,
        *,
        payload: dict | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], dict]:
        req_headers = dict(headers or {})
        body: bytes | None = None
        if payload is not None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            req_headers.setdefault("Content-Type", "application/json; charset=utf-8")
        status, resp_headers, raw = self.request_raw(
            method, path, body=body, headers=req_headers
        )
        data = json.loads(raw.decode("utf-8")) if raw else {}
        return status, resp_headers, data

    def login_admin(self) -> tuple[str, str]:
        status, headers, data = self.request_json(
            "POST",
            "/api/admin/login",
            payload={"password": self.admin_password},
        )
        self.assertEqual(status, 200)
        self.assertTrue(data["ok"])
        self.assertEqual(data["role"], "staff")
        token = data["token"]
        set_cookie = headers.get("Set-Cookie", "")
        self.assertIn(f"nest_admin={token}", set_cookie)
        self.assertIn("HttpOnly", set_cookie)
        self.assertIn("SameSite=Strict", set_cookie)
        self.assertIn("Path=/api/admin", set_cookie)
        self.assertNotIn("Secure", set_cookie)
        return token, f"nest_admin={token}"


class TestDatabaseAndRouting(unittest.TestCase):
    def test_document_import_preserves_edited_titles(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "existing.db"
            db = Database(path)
            with db.connect() as conn:
                conn.execute("DELETE FROM documents WHERE num NOT IN ('1526', '1495', '1441')")
                conn.execute("UPDATE documents SET title = 'Правка редактора' WHERE num = '1526'")
            Database(path)
            db = Database(path)
            with db.connect() as conn:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0], 9)
                self.assertEqual(conn.execute("SELECT title FROM documents WHERE num = '1526'").fetchone()[0],
                                 "Правка редактора")

    def test_seed_data_and_sqlite_pragmas(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "seed.db"
            db = Database(db_path)
            self.assertTrue(db.health_check())

            conn = sqlite3.connect(str(db_path))
            try:
                journal = conn.execute("PRAGMA journal_mode").fetchone()[0].lower()
                self.assertEqual(journal, "wal")

                self.assertEqual(conn.execute("SELECT COUNT(*) FROM departments").fetchone()[0], 9)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0], 9)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM publications").fetchone()[0], 11)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0], 2)

                pub = conn.execute(
                    "SELECT valid_until FROM publications WHERE id = '56185'"
                ).fetchone()
                self.assertEqual(pub[0], "2027-01-12")

                # Повторная инициализация не дублирует данные
                Database(db_path)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM departments").fetchone()[0], 9)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM publications").fetchone()[0], 11)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0], 2)
            finally:
                conn.close()

            # Проверка, что PRAGMA foreign_keys = ON реально работает на соединениях Database
            with self.assertRaises(sqlite3.IntegrityError):
                with db.connect() as c:
                    c.execute(
                        "INSERT INTO ticket_history (ticket_id, actor, action, details, created_at) "
                        "VALUES ('NO-SUCH-ID', 'test', 'x', 'x', '2026-12-15T00:00:00Z')"
                    )

    def test_import_16_migration_preserves_cms_edits_and_deletions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "legacy6.db"
            db = Database(db_path)
            # Имитируем старую БД (только 6 исходных публикаций + правка CMS в 56185)
            with db.connect() as conn:
                conn.execute(
                    "DELETE FROM publications WHERE id IN ('56157','56119','55956','55947','55840')"
                )
                conn.execute(
                    "DELETE FROM audit_log WHERE entity_type = 'migration' AND entity_id = 'import_2026_12_16'"
                )
                conn.execute(
                    "UPDATE publications SET title = 'Правка CMS: Уварово' WHERE id = '56185'"
                )

            db2 = Database(db_path)
            cat = db2.get_catalog()
            by_id = {p["id"]: p for p in cat["publications"]}
            self.assertEqual(len(cat["publications"]), 11)
            self.assertEqual(by_id["56185"]["title"], "Правка CMS: Уварово")
            self.assertIsNone(by_id["56157"]["validUntil"])

            # Удаление и правка импортированных записей не откатываются при повторном запуске
            db2.delete_publication("55840", actor="staff")
            db2.update_publication("56157", {"title": "Правка CMS: Вознесенское"}, actor="staff")
            db3 = Database(db_path)
            cat3 = db3.get_catalog()
            by_id3 = {p["id"]: p for p in cat3["publications"]}
            self.assertEqual(len(cat3["publications"]), 10)
            self.assertNotIn("55840", by_id3)
            self.assertEqual(by_id3["56157"]["title"], "Правка CMS: Вознесенское")

    def test_deterministic_routing_rules(self) -> None:
        r_light = route_report("В Краснолесье у остановки третий вечер темно")
        self.assertEqual(r_light["topic"], "Уличное освещение")
        self.assertEqual(r_light["department_id"], 1)

        r_school_road = route_report("Ремонт дороги у школы")
        self.assertEqual(r_school_road["topic"], "Дороги и тротуары")
        self.assertEqual(r_school_road["department_id"], 1)
        self.assertIn("у школы", r_school_road["routing_reason"])

        r_mkd_road = route_report("Яма на дороге возле многоквартирного дома")
        self.assertEqual(r_mkd_road["topic"], "Дороги и тротуары")
        self.assertEqual(r_mkd_road["department_id"], 1)
        self.assertIn("возле многоквартирного дома", r_mkd_road["routing_reason"])

        r_expensive = route_report("Мне дорого ездить на автобусе")
        self.assertEqual(r_expensive["topic"], "Уточнить в приёмной администрации")
        self.assertEqual(r_expensive["department_id"], 0)

        r_expensive_adj = route_report("Дорогой проезд в автобусе до Калининграда")
        self.assertEqual(r_expensive_adj["department_id"], 0)

        r_uk = route_report("У нас в доме не выбрали управляющую компанию")
        self.assertEqual(r_uk["topic"], "Управляющие компании и ЖКХ (№ 1526)")
        self.assertEqual(r_uk["department_id"], 1)

        r_edu = route_report("Как записать ребёнка в школу в Нестерове?")
        self.assertEqual(r_edu["topic"], "Образование")
        self.assertEqual(r_edu["department_id"], 5)

        r_land = route_report("Как проверить границы земельного участка?")
        self.assertEqual(r_land["topic"], "Земельные отношения")
        self.assertEqual(r_land["department_id"], 2)

    def test_env_configuration_db_and_admin_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_db = Path(tmp) / "env_nesterov.db"
            old_db = os.environ.get("NESTEROV_DB")
            old_pass = os.environ.get("NESTEROV_ADMIN_PASS")
            os.environ["NESTEROV_DB"] = str(env_db)
            os.environ["NESTEROV_ADMIN_PASS"] = "custom-env-pass"
            try:
                srv = create_server(host="127.0.0.1", port=0, quiet=True)
                try:
                    self.assertEqual(srv.db.db_path, env_db)
                    self.assertEqual(srv.admin_password, "custom-env-pass")
                    self.assertTrue(env_db.is_file())
                finally:
                    srv.server_close()
            finally:
                if old_db is None:
                    os.environ.pop("NESTEROV_DB", None)
                else:
                    os.environ["NESTEROV_DB"] = old_db
                if old_pass is None:
                    os.environ.pop("NESTEROV_ADMIN_PASS", None)
                else:
                    os.environ["NESTEROV_ADMIN_PASS"] = old_pass


class TestStaticAndCatalogEndpoints(BackendTestBase):
    def test_health_and_catalog(self) -> None:
        status, _, health = self.request_json("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertIn("stt", health)
        self.assertIsInstance(health["stt"].get("available"), bool)
        self.assertTrue(health["stt"].get("offline"))
        health_core = {k: v for k, v in health.items() if k != "stt"}
        self.assertEqual(
            health_core,
            {
                "ok": True,
                "mode": "sqlite",
                "db": "ready",
                "version": "1.0",
                "defaultAdminPass": False,
            },
        )

        status, _, cat = self.request_json("GET", "/api/catalog")
        self.assertEqual(status, 200)
        self.assertEqual(len(cat["departments"]), 9)
        self.assertEqual([d["id"] for d in cat["departments"]], list(range(9)))
        self.assertEqual(cat["departments"][0]["phoneFormatted"], "+7 (40144) 2-22-35")

        self.assertEqual([d["num"] for d in cat["documents"]], ["1526", "1495", "1493", "1441", "1408", "1407", "1224", "1003", "170"])
        self.assertEqual(cat["documents"][0]["verifiedPages"], "стр. 2 PDF")
        self.assertEqual(cat["documents"][0]["pdfPath"], "files/1526-1.pdf")

        self.assertEqual(
            [p["id"] for p in cat["publications"]],
            ["56185", "56175", "56162", "56157", "56119", "56032", "55975",
             "55940", "55956", "55947", "55840"],
        )
        self.assertEqual(cat["publications"][0]["validUntil"], "2027-01-12")
        self.assertIs(cat["publications"][0]["expired"], False)
        self.assertTrue(cat["updatedAt"])

    def test_mobile_static_transfer(self) -> None:
        import gzip

        for path in ("/app.js", "/document-pages.js"):
            _, _, source = self.request_raw("GET", path)
            status, headers, body = self.request_raw("GET", path, headers={"Accept-Encoding": "gzip, br"})
            self.assertEqual(status, 200)
            self.assertEqual(headers["Content-Encoding"], "gzip")
            self.assertLess(len(body), len(source))
            self.assertEqual(gzip.decompress(body), source)
            status, _, empty = self.request_raw("GET", path, headers={"If-None-Match": headers["ETag"]})
            self.assertEqual((status, empty), (304, b""))
            _, _, plain = self.request_raw("GET", path, headers={"Accept-Encoding":"gzip;q=0"})
            self.assertEqual(plain, source)

    def test_static_files_and_path_traversal_blocked(self) -> None:
        status, headers, body = self.request_raw("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers.get("Content-Type", ""))
        self.assertIn("Нестеров", body.decode("utf-8"))

        status, headers, body = self.request_raw("GET", "/files/1526-1.pdf")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("Content-Type"), "application/pdf")
        self.assertTrue(body.startswith(b"%PDF-"))

        for bad_path in (
            "/../backend/db.py",
            "/%2e%2e/backend/db.py",
            "/assets/../../README.md",
            "/..%5cbackend%5cdb.py",
            "/.DS_Store",
        ):
            conn = http.client.HTTPConnection(self.host, self.port, timeout=5.0)
            try:
                conn.request("GET", bad_path)
                resp = conn.getresponse()
                resp.read()
                self.assertEqual(resp.status, 404, f"Path traversal not blocked: {bad_path}")
            finally:
                conn.close()

    def test_admin_route_serves_admin_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_pub = Path(tmp) / "public"
            tmp_pub.mkdir()
            (tmp_pub / "index.html").write_text("<h1>Index</h1>", encoding="utf-8")
            (tmp_pub / "admin.html").write_text("<h1>Admin CRM</h1>", encoding="utf-8")
            srv = create_server(
                host="127.0.0.1",
                port=0,
                db_path=Path(tmp) / "admin_route.db",
                public_dir=tmp_pub,
                quiet=True,
            )
            t = threading.Thread(
                target=srv.serve_forever,
                kwargs={"poll_interval": 0.05},
                daemon=True,
            )
            t.start()
            try:
                h, p = srv.server_address
                with urlopen(f"http://{h}:{p}/admin", timeout=5.0) as resp:
                    self.assertEqual(resp.status, 200)
                    self.assertIn("Admin CRM", resp.read().decode("utf-8"))
            finally:
                srv.shutdown()
                srv.server_close()
                t.join(timeout=3.0)


class TestReportsLifecycleAndSecurity(BackendTestBase):
    def test_report_creation_idempotency_duplicates_and_token_protection(self) -> None:
        # Публичного списка всех заявок нет
        status, _, _ = self.request_json("GET", "/api/reports")
        self.assertEqual(status, 405)

        # Валидация длины текста и размера тела > 64 КБ
        status, _, err = self.request_json("POST", "/api/reports", payload={"text": "яма"})
        self.assertEqual(status, 400)
        self.assertIn("error", err)

        big_payload = json.dumps({"text": "а" * 70000}, ensure_ascii=False).encode("utf-8")
        status, headers, _ = self.request_raw(
            "POST",
            "/api/reports",
            body=big_payload,
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(status, 413)
        self.assertEqual(headers.get("Connection", "").lower(), "close")

        # Создаём заявку в Краснолесье по освещению → должен найтись дубль УЧ-2026-0001
        idem = "idem-krasnolesye-001"
        status, _, created = self.request_json(
            "POST",
            "/api/reports",
            payload={
                "text": "В Краснолесье снова не горит фонарь у остановки",
                "locality": "Краснолесье",
                "idempotencyKey": idem,
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(created["id"], "УЧ-2026-0003")
        self.assertEqual(created["status"], "new")
        self.assertEqual(created["topic"], "Уличное освещение")
        self.assertEqual(created["department"]["id"], 1)
        self.assertEqual(created["duplicateCandidateId"], "УЧ-2026-0001")
        self.assertTrue(created["trackToken"])
        self.assertTrue(created["demoNotice"])

        # Идемпотентный повтор с тем же idempotencyKey → 200, тот же ID и trackToken, без дубля
        status, _, replay = self.request_json(
            "POST",
            "/api/reports",
            payload={
                "text": "В Краснолесье снова не горит фонарь у остановки",
                "locality": "Краснолесье",
                "idempotencyKey": idem,
            },
        )
        self.assertEqual(status, 200)
        self.assertEqual(replay["id"], created["id"])
        self.assertEqual(replay["trackToken"], created["trackToken"])

        # Защита 403 при отсутствии или неверном trackToken, 404 на несуществующий ID
        encoded_id = quote(created["id"], safe="")
        status, _, _ = self.request_json("GET", f"/api/reports/{encoded_id}")
        self.assertEqual(status, 403)

        status, _, _ = self.request_json("GET", f"/api/reports/{encoded_id}?token=wrong-token")
        self.assertEqual(status, 403)

        missing_id = quote("УЧ-2026-9999", safe="")
        status, _, _ = self.request_json("GET", f"/api/reports/{missing_id}?token=any")
        self.assertEqual(status, 404)

        # Доступ с верным токеном → 200, только безопасные поля
        status, _, public_view = self.request_json(
            "GET",
            f"/api/reports/{encoded_id}?token={quote(created['trackToken'], safe='')}",
        )
        self.assertEqual(status, 200)
        self.assertEqual(public_view["id"], "УЧ-2026-0003")
        self.assertEqual(public_view["locality"], "Краснолесье")
        self.assertEqual(public_view["topic"], "Уличное освещение")
        self.assertNotIn("staffNote", public_view)
        self.assertNotIn("trackToken", public_view)
        self.assertGreaterEqual(len(public_view["history"]), 1)

        # Заявка по дороге с ориентиром «возле многоквартирного дома» не должна уйти в УК № 1526
        status, _, road_ticket = self.request_json(
            "POST",
            "/api/reports",
            payload={
                "text": "Глубокая яма на дороге возле многоквартирного дома",
                "locality": "Токаревка",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(road_ticket["id"], "УЧ-2026-0004")
        self.assertEqual(road_ticket["topic"], "Дороги и тротуары")
        self.assertEqual(road_ticket["department"]["id"], 1)
        self.assertIsNone(road_ticket["duplicateCandidateId"])

        # Заявка со словом «дорого» не попадает в дорожное хозяйство
        status, _, bus_ticket = self.request_json(
            "POST",
            "/api/reports",
            payload={
                "text": "Мне дорого ездить на автобусе каждый день",
                "locality": "Нестеров",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(bus_ticket["topic"], "Уточнить в приёмной администрации")
        self.assertEqual(bus_ticket["department"]["id"], 0)


class TestRateLimit(BackendTestBase):
    rate_limit_max = 5
    rate_limit_window = 60.0

    def test_shared_network_history_and_duplicate_protection(self) -> None:
        def browser():
            headers = {"X-Real-IP": "192.0.2.38", "X-Forwarded-Proto": "https"}
            status, response, _ = self.request_json("GET", "/api/health", headers=headers)
            self.assertEqual(status, 200)
            self.assertIn("HttpOnly", response["Set-Cookie"])
            self.assertIn("Secure", response["Set-Cookie"])
            return {**headers, "Cookie": response["Set-Cookie"].split(";")[0]}

        a, b = browser(), browser()
        self.assertNotEqual(a, b)
        first = {"text": "У школы сломан фонарь", "idempotencyKey": "request-001"}
        def submit(headers, data):
            return self.request_json("POST", "/api/reports", payload=data, headers=headers)

        status, _, ticket = submit(a, first)
        self.assertEqual(status, 201)
        self.assertEqual(submit(a, first)[0], 200)
        self.assertEqual(submit(a, {"text": "У ШКОЛЫ   сломан фонарь!", "idempotencyKey": "retry"})[0], 409)
        for suffix in ("1", "2"):
            self.assertEqual(submit(a, {"text": "Проблема у дома " + suffix})[0], 201)
        self.assertEqual(submit(a, {"text": "Ещё одна заявка"})[0], 429)
        status, _, another = submit(b, {**first, "idempotencyKey": "request-002"})
        self.assertEqual(status, 201)
        self.assertNotEqual(ticket["id"], another["id"])
        self.assertEqual(self.request_raw("GET", "/", headers=a)[0], 200)
        self.assertEqual(self.request_raw("GET", "/", headers=b)[0], 200)
        entries = [ticket, another, {**ticket, "trackToken": "wrong"}]
        def history():
            return self.request_json("POST", "/api/reports/check-history", payload={"entries": entries}, headers=a)
        self.assertEqual(history()[2], {"valid": [True, True, False]})
        self.server.db.delete_ticket(ticket["id"])
        self.assertEqual(history()[2], {"valid": [False, True, False]})
        entries *= 8
        self.assertEqual(history()[0], 400)

    def test_concurrent_homepages_and_proxy_scope(self) -> None:
        from concurrent.futures import ThreadPoolExecutor
        def visit(_):
            return [self.request_raw("GET", path)[0] for path in ("/", "/portal.css", "/app.js", "/api/health")]
        with ThreadPoolExecutor(max_workers=12) as pool:
            for statuses in pool.map(visit, range(12)):
                self.assertEqual(statuses, [200] * 4)
        handler = NesterovRequestHandler.__new__(NesterovRequestHandler)
        handler.server = self.server
        handler.headers = {"X-Real-IP": "192.0.2.12"}
        handler.client_address = ("127.0.0.1", 8000)
        self.assertEqual(handler._client_ip(), "192.0.2.12")
        handler.client_address = ("192.0.2.25", 8000)
        self.assertEqual(handler._client_ip(), "192.0.2.25")

    def test_reports_rate_limit_5_per_minute(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            default_srv = create_server(
                host="127.0.0.1",
                port=0,
                db_path=Path(tmp) / "default_rl.db",
                public_dir=PROJECT_ROOT / "public",
                admin_password=DEFAULT_ADMIN_PASS,
                quiet=True,
            )
            try:
                self.assertEqual(default_srv.rate_limiter.max_requests, 5)
            finally:
                default_srv.server_close()

        for i in range(5):
            status, _, data = self.request_json(
                "POST",
                "/api/reports",
                payload={"text": f"Проверка лимита обращений № {i + 1} на улице Советской"},
            )
            self.assertEqual(status, 201, f"Request {i + 1} unexpectedly failed: {data}")

        status, headers, err = self.request_json(
            "POST",
            "/api/reports",
            payload={"text": "Шестой запрос в течение минуты"},
        )
        self.assertEqual(status, 429)
        self.assertIn("Retry-After", headers)
        self.assertEqual(headers.get("Connection", "").lower(), "close")
        self.assertIn("error", err)
        self.assertIn("5 в минуту", err["error"])


class TestAdminAuthCRMAndCMS(BackendTestBase):
    def test_admin_auth_guards_and_session_lifecycle(self) -> None:
        # Неавторизованная сессия
        status, _, sess = self.request_json("GET", "/api/admin/session")
        self.assertEqual(status, 200)
        self.assertEqual(sess, {"authenticated": False, "role": None})

        # Все защищённые /api/admin/* без сессии → 401
        protected = [
            ("GET", "/api/admin/tickets", None),
            ("PATCH", "/api/admin/tickets/" + quote("УЧ-2026-0001", safe=""), {"status": "resolved"}),
            ("GET", "/api/admin/content", None),
            ("POST", "/api/admin/publications", {"category": "Тест", "title": "Тест", "summary": "Тест"}),
            ("PATCH", "/api/admin/publications/56185", {"published": 0}),
            ("DELETE", "/api/admin/publications/56185", None),
            ("PATCH", "/api/admin/documents/1526", {"title": "Новое название"}),
            ("PATCH", "/api/admin/departments/1", {"phone": "21199"}),
            ("POST", "/api/admin/logout", {}),
        ]
        for method, path, payload in protected:
            status, _, _ = self.request_json(method, path, payload=payload)
            self.assertEqual(status, 401, f"Expected 401 for {method} {path}")

        # Неверный пароль → 401
        status, _, _ = self.request_json(
            "POST", "/api/admin/login", payload={"password": "wrong-password"}
        )
        self.assertEqual(status, 401)

        # Верный пароль → вход по cookie и по X-Admin-Token
        token, cookie_header = self.login_admin()

        status, _, sess = self.request_json(
            "GET", "/api/admin/session", headers={"Cookie": cookie_header}
        )
        self.assertEqual(status, 200)
        self.assertEqual(sess, {"authenticated": True, "role": "staff"})

        status, _, sess2 = self.request_json(
            "GET", "/api/admin/session", headers={"X-Admin-Token": token}
        )
        self.assertEqual(status, 200)
        self.assertEqual(sess2, {"authenticated": True, "role": "staff"})

        # Logout сбрасывает cookie и удаляет сессию
        status, headers, out = self.request_json(
            "POST", "/api/admin/logout", headers={"Cookie": cookie_header}
        )
        self.assertEqual(status, 200)
        self.assertTrue(out["ok"])
        self.assertIn("Max-Age=0", headers.get("Set-Cookie", ""))
        self.assertIn("Path=/api/admin", headers.get("Set-Cookie", ""))

        status, _, sess_after = self.request_json(
            "GET", "/api/admin/session", headers={"X-Admin-Token": token}
        )
        self.assertEqual(status, 200)
        self.assertEqual(sess_after, {"authenticated": False, "role": None})

        status, _, _ = self.request_json(
            "GET", "/api/admin/tickets", headers={"X-Admin-Token": token}
        )
        self.assertEqual(status, 401)

    def test_crm_tickets_filtering_linking_history_and_privacy(self) -> None:
        token, _ = self.login_admin()
        auth = {"X-Admin-Token": token}

        # Создаём новую заявку от жителя (похожую на УЧ-2026-0001)
        status, _, created = self.request_json(
            "POST",
            "/api/reports",
            payload={
                "text": "Нет света на улице у автобусной остановки вечером",
                "locality": "Краснолесье",
            },
        )
        self.assertEqual(status, 201)
        new_id = created["id"]
        track_token = created["trackToken"]
        self.assertEqual(created["duplicateCandidateId"], "УЧ-2026-0001")

        # Список заявок и счётчики
        status, _, listing = self.request_json("GET", "/api/admin/tickets", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(listing["counts"]["total"], 3)
        self.assertEqual(listing["counts"]["new"], 2)
        self.assertEqual(listing["counts"]["in_progress"], 1)
        self.assertEqual(len(listing["tickets"]), 3)
        self.assertTrue(all("history" in t and "departmentName" in t for t in listing["tickets"]))

        # Взаимные duplicateCandidateId для УЧ-2026-0001 и УЧ-2026-0003 до связывания
        by_id = {t["id"]: t for t in listing["tickets"]}
        self.assertEqual(by_id["УЧ-2026-0001"]["duplicateCandidateId"], new_id)
        self.assertEqual(by_id[new_id]["duplicateCandidateId"], "УЧ-2026-0001")
        self.assertIsNone(by_id["УЧ-2026-0002"]["duplicateCandidateId"])

        # Фильтры status, department_id и кириллический поиск q
        status, _, by_status = self.request_json(
            "GET", "/api/admin/tickets?status=in_progress", headers=auth
        )
        self.assertEqual(status, 200)
        self.assertEqual([t["id"] for t in by_status["tickets"]], ["УЧ-2026-0002"])

        status, _, by_q = self.request_json(
            "GET", "/api/admin/tickets?q=" + quote("краснолесье"), headers=auth
        )
        self.assertEqual(status, 200)
        self.assertEqual(len(by_q["tickets"]), 2)

        status, _, by_dept = self.request_json(
            "GET", "/api/admin/tickets?department_id=1", headers=auth
        )
        self.assertEqual(status, 200)
        self.assertEqual(len(by_dept["tickets"]), 3)

        # CRM-правка: связываем дубль, добавляем внутреннюю заметку и публичный ответ
        secret_staff_note = "СЕКРЕТНАЯ_ВНУТРЕННЯЯ_ЗАМЕТКА_НЕ_ДЛЯ_ЖИТЕЛЯ"
        public_reply = "Обращение объединено с заявкой УЧ-2026-0001; бригада выедет 16 декабря."
        encoded_new_id = quote(new_id, safe="")
        status, _, updated_resp = self.request_json(
            "PATCH",
            f"/api/admin/tickets/{encoded_new_id}",
            payload={
                "status": "linked",
                "linkedToId": "УЧ-2026-0001",
                "topic": "Уличное освещение (общий выезд)",
                "departmentId": 1,
                "staffNote": secret_staff_note,
                "publicReply": public_reply,
            },
            headers=auth,
        )
        self.assertEqual(status, 200)
        ticket = updated_resp["ticket"]
        self.assertEqual(ticket["status"], "linked")
        self.assertEqual(ticket["linkedToId"], "УЧ-2026-0001")
        self.assertIsNone(ticket["duplicateCandidateId"])
        self.assertEqual(ticket["staffNote"], secret_staff_note)
        self.assertEqual(ticket["publicReply"], public_reply)
        self.assertGreaterEqual(len(ticket["history"]), 3)

        # Защита от некорректных правок (самоссылка / плохой статус)
        status, _, _ = self.request_json(
            "PATCH",
            f"/api/admin/tickets/{encoded_new_id}",
            payload={"linkedToId": new_id},
            headers=auth,
        )
        self.assertEqual(status, 400)

        status, _, _ = self.request_json(
            "PATCH",
            f"/api/admin/tickets/{encoded_new_id}",
            payload={"status": "invalid_status"},
            headers=auth,
        )
        self.assertEqual(status, 400)

        # Публичный просмотр жителем отражает ответ и связь, но НЕ раскрывает staffNote
        status, _, public_view = self.request_json(
            "GET",
            f"/api/reports/{encoded_new_id}?token={quote(track_token, safe='')}",
        )
        self.assertEqual(status, 200)
        self.assertEqual(public_view["status"], "linked")
        self.assertEqual(public_view["linkedToId"], "УЧ-2026-0001")
        self.assertEqual(public_view["publicReply"], public_reply)
        self.assertNotIn(secret_staff_note, json.dumps(public_view, ensure_ascii=False))

        # После связывания дубля у УЧ-2026-0001 duplicateCandidateId сбрасывается
        status, _, listing_after = self.request_json("GET", "/api/admin/tickets", headers=auth)
        self.assertEqual(status, 200)
        by_id_after = {t["id"]: t for t in listing_after["tickets"]}
        self.assertIsNone(by_id_after["УЧ-2026-0001"]["duplicateCandidateId"])
        self.assertIsNone(by_id_after[new_id]["duplicateCandidateId"])
        self.assertEqual(by_id_after["УЧ-2026-0001"]["duplicateIds"], [new_id])
        self.assertEqual(by_id_after["УЧ-2026-0001"]["duplicateCount"], 1)

        # Объединение дубля с дублем (C -> B при B -> A выравнивается к корню A) и слияние двух групп
        _, _, c_rep = self.request_json(
            "POST", "/api/reports", payload={"text": "Фонарь на той же остановке в Краснолесье", "locality": "Краснолесье"}
        )
        _, _, d_rep = self.request_json(
            "POST", "/api/reports", payload={"text": "Темно у остановки в Краснолесье четвёртый вечер", "locality": "Краснолесье"}
        )
        c_id, d_id = c_rep["id"], d_rep["id"]
        # Собираем вторую группу: D -> C
        st, _, _ = self.request_json(
            "PATCH", f"/api/admin/tickets/{quote(d_id, safe='')}", payload={"status": "linked", "linkedToId": c_id}, headers=auth
        )
        self.assertEqual(st, 200)
        # Связываем C с дублем B (new_id -> УЧ-2026-0001): обе C и D должны выровняться к УЧ-2026-0001
        st, _, merged = self.request_json(
            "PATCH", f"/api/admin/tickets/{quote(c_id, safe='')}", payload={"status": "linked", "linkedToId": new_id}, headers=auth
        )
        self.assertEqual(st, 200)
        self.assertEqual(merged["ticket"]["linkedToId"], "УЧ-2026-0001")
        _, _, after_merge = self.request_json("GET", "/api/admin/tickets", headers=auth)
        m_map = {t["id"]: t for t in after_merge["tickets"]}
        self.assertEqual(m_map[new_id]["linkedToId"], "УЧ-2026-0001")
        self.assertEqual(m_map[c_id]["linkedToId"], "УЧ-2026-0001")
        self.assertEqual(m_map[d_id]["linkedToId"], "УЧ-2026-0001")
        self.assertEqual(m_map["УЧ-2026-0001"]["duplicateCount"], 3)
        self.assertEqual(m_map[c_id]["duplicateCount"], 0)
        # Попытка замкнуть цикл (A -> D) отклоняется с 400
        st, _, cyc_err = self.request_json(
            "PATCH", "/api/admin/tickets/" + quote("УЧ-2026-0001", safe=""), payload={"linkedToId": d_id}, headers=auth
        )
        self.assertEqual(st, 400)
        self.assertIn("замкнутую", cyc_err["error"])

    def test_cms_mutations_reflect_in_catalog_and_audit_log(self) -> None:
        _, cookie_header = self.login_admin()
        auth = {"Cookie": cookie_header}

        # 1. Создаём новую публикацию с истекшим сроком + черновик
        status, _, created_pub = self.request_json(
            "POST",
            "/api/admin/publications",
            payload={
                "pubDate": "15 декабря 2026",
                "category": "Объявление",
                "title": "График работы пунктов обогрева в округе",
                "summary": "Опубликован обновлённый график пунктов обогрева на зимний период.",
                "keywords": "обогрев зима график",
                "validUntil": "2026-12-01",
                "published": 1,
            },
            headers=auth,
        )
        self.assertEqual(status, 201)
        pub_id = created_pub["publication"]["id"]
        self.assertTrue(created_pub["publication"]["expired"])

        status, _, draft_pub = self.request_json(
            "POST",
            "/api/admin/publications",
            payload={
                "category": "Черновик",
                "title": "Скрытый черновик новости",
                "summary": "Не должен попадать в публичный каталог до публикации.",
                "published": 0,
            },
            headers=auth,
        )
        self.assertEqual(status, 201)
        draft_id = draft_pub["publication"]["id"]

        # Проверяем отражение в /api/catalog
        status, _, cat = self.request_json("GET", "/api/catalog")
        self.assertEqual(status, 200)
        cat_pub_ids = [p["id"] for p in cat["publications"]]
        self.assertEqual(cat_pub_ids[0], pub_id)
        self.assertTrue(cat["publications"][0]["expired"])
        self.assertNotIn(draft_id, cat_pub_ids)

        # 2. Обновляем публикацию и скрываем с витрины
        status, _, patched_pub = self.request_json(
            "PATCH",
            f"/api/admin/publications/{pub_id}",
            payload={
                "title": "Обновлённый график пунктов обогрева",
                "validUntil": "2027-02-01",
                "published": 0,
            },
            headers=auth,
        )
        self.assertEqual(status, 200)
        self.assertFalse(patched_pub["publication"]["expired"])
        self.assertFalse(patched_pub["publication"]["published"])

        status, _, cat2 = self.request_json("GET", "/api/catalog")
        self.assertNotIn(pub_id, [p["id"] for p in cat2["publications"]])

        # 3. Удаляем публикацию
        status, _, deleted = self.request_json(
            "DELETE", f"/api/admin/publications/{pub_id}", headers=auth
        )
        self.assertEqual(status, 200)
        self.assertEqual(deleted["deleted"], pub_id)

        status, _, _ = self.request_json(
            "DELETE", f"/api/admin/publications/{pub_id}", headers=auth
        )
        self.assertEqual(status, 404)

        # 4. Обновляем постановление № 1526
        status, _, bad_doc = self.request_json(
            "PATCH",
            "/api/admin/documents/1526",
            payload={"sourceUrl": "javascript:alert(1)"},
            headers=auth,
        )
        self.assertEqual(status, 400)
        self.assertIn("error", bad_doc)

        status, _, patched_doc = self.request_json(
            "PATCH",
            "/api/admin/documents/1526",
            payload={
                "verifiedPages": "стр. 1–2 PDF",
                "limitNote": "Уточнено примечание по постановлению № 1526.",
            },
            headers=auth,
        )
        self.assertEqual(status, 200)
        self.assertEqual(patched_doc["document"]["verifiedPages"], "стр. 1–2 PDF")

        # 5. Обновляем отдел ЖКХ (id=1)
        status, _, patched_dept = self.request_json(
            "PATCH",
            "/api/admin/departments/1",
            payload={
                "phone": "21123",
                "meta": "ул. Черняховского, 20, каб. 12 · пн–пт 8:00–17:00",
            },
            headers=auth,
        )
        self.assertEqual(status, 200)
        self.assertEqual(patched_dept["department"]["phoneFormatted"], "+7 (40144) 2-11-23")

        # Проверяем, что правки документа и отдела видны в /api/catalog
        status, _, cat3 = self.request_json("GET", "/api/catalog")
        doc_1526 = next(d for d in cat3["documents"] if d["num"] == "1526")
        dept_1 = next(d for d in cat3["departments"] if d["id"] == 1)
        self.assertEqual(doc_1526["verifiedPages"], "стр. 1–2 PDF")
        self.assertEqual(doc_1526["limitNote"], "Уточнено примечание по постановлению № 1526.")
        self.assertEqual(dept_1["phone"], "21123")
        self.assertEqual(dept_1["phoneFormatted"], "+7 (40144) 2-11-23")
        self.assertIn("каб. 12", dept_1["meta"])

        # 6. Проверяем /api/admin/content и журнал аудита auditLog
        status, _, content = self.request_json("GET", "/api/admin/content", headers=auth)
        self.assertEqual(status, 200)
        self.assertIn(draft_id, [p["id"] for p in content["publications"]])
        self.assertNotIn(pub_id, [p["id"] for p in content["publications"]])
        self.assertLessEqual(len(content["auditLog"]), 50)

        audit_pairs = {(e["entityType"], e["action"]) for e in content["auditLog"]}
        self.assertIn(("publication", "create"), audit_pairs)
        self.assertIn(("publication", "update"), audit_pairs)
        self.assertIn(("publication", "delete"), audit_pairs)
        self.assertIn(("document", "update"), audit_pairs)
        self.assertIn(("department", "update"), audit_pairs)


class TestAttachmentsSortingAndAuthStub(BackendTestBase):
    def _admin_headers(self) -> dict[str, str]:
        status, _, data = self.request_json(
            "POST",
            "/api/admin/login",
            payload={"password": self.admin_password},
        )
        self.assertEqual(status, 200)
        return {"X-Admin-Token": data["token"]}

    @staticmethod
    def _tiny_wav() -> bytes:
        # Минимальный валидный RIFF/WAVE заголовок (44 байта + 4 байта тишины)
        import struct
        data = b"\x00\x00\x00\x00"
        return (
            b"RIFF"
            + struct.pack("<I", 36 + len(data))
            + b"WAVEfmt "
            + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 16000, 2, 16)
            + b"data"
            + struct.pack("<I", len(data))
            + data
        )

    @staticmethod
    def _tiny_jpeg() -> bytes:
        return b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xd9"

    def test_auth_stub_attachments_security_and_sorting(self) -> None:
        # Недопустимый authStub → 400
        status, _, _ = self.request_json(
            "POST",
            "/api/reports",
            payload={"text": "Тестовое обращение про дорогу", "authStub": "evil_provider"},
        )
        self.assertEqual(status, 400)

        # Заявка с валидной заглушкой Госуслуг
        status, _, created = self.request_json(
            "POST",
            "/api/reports",
            payload={
                "text": "В Ясной Поляне нужна справка из архива",
                "locality": "Ясная Поляна",
                "authStub": "gosuslugi_stub",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(created["authStub"], "gosuslugi_stub")
        self.assertIn("заглушка", created["authStubLabel"].lower())
        tid = created["id"]
        tok = created["trackToken"]
        tid_enc = quote(tid, safe="")

        jpeg_b64 = "data:image/jpeg;base64," + base64.b64encode(self._tiny_jpeg()).decode("ascii")
        wav_b64 = base64.b64encode(self._tiny_wav()).decode("ascii")

        # Неверный токен → 403
        status, _, _ = self.request_json(
            "POST",
            f"/api/reports/{tid_enc}/attachments?token=wrong",
            payload={"kind": "photo", "filename": "a.jpg", "mimeType": "image/jpeg", "dataBase64": jpeg_b64},
        )
        self.assertEqual(status, 403)

        # Запрещённый SVG → 400
        svg_b64 = base64.b64encode(b"<svg xmlns='http://www.w3.org/2000/svg'/>").decode("ascii")
        status, _, _ = self.request_json(
            "POST",
            f"/api/reports/{tid_enc}/attachments?token={quote(tok)}",
            payload={"kind": "photo", "filename": "x.svg", "mimeType": "image/svg+xml", "dataBase64": svg_b64},
        )
        self.assertEqual(status, 400)

        # Подмена MIME (HTML под видом JPEG) → 400 по magic bytes
        html_b64 = base64.b64encode(b"<html><script>alert(1)</script></html>").decode("ascii")
        status, _, _ = self.request_json(
            "POST",
            f"/api/reports/{tid_enc}/attachments?token={quote(tok)}",
            payload={"kind": "photo", "filename": "x.jpg", "mimeType": "image/jpeg", "dataBase64": html_b64},
        )
        self.assertEqual(status, 400)

        # Превышение лимита ~1.2 МБ на вложение → 413 (сервер отклоняет сразу по Content-Length)
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1], timeout=5.0)
        try:
            conn.putrequest("POST", f"/api/reports/{tid_enc}/attachments?token={quote(tok)}")
            conn.putheader("Content-Type", "application/json")
            conn.putheader("Content-Length", "1300000")
            conn.endheaders()
            resp = conn.getresponse()
            self.assertEqual(resp.status, 413)
            self.assertEqual((resp.getheader("Connection") or "").lower(), "close")
        finally:
            conn.close()

        # 1) Валидное фото JPEG с idempotencyKey
        status, _, up1 = self.request_json(
            "POST",
            f"/api/reports/{tid_enc}/attachments?token={quote(tok)}",
            payload={
                "kind": "photo",
                "filename": "../../улица.png",
                "mimeType": "image/jpeg",
                "dataBase64": jpeg_b64,
                "originalSizeBytes": 50000,
                "exifStripped": True,
                "idempotencyKey": "att-photo-1",
            },
        )
        self.assertEqual(status, 201)
        att_id = up1["attachment"]["id"]
        self.assertNotIn("..", up1["attachment"]["filename"])
        self.assertTrue(up1["attachment"]["filename"].endswith(".jpg"))
        self.assertTrue(up1["attachment"]["exifStripped"])

        # Повтор с тем же idempotencyKey → 200 без дубля (даже без повторного валидного base64)
        status, _, up1_replay = self.request_json(
            "POST",
            f"/api/reports/{tid_enc}/attachments?token={quote(tok)}",
            payload={
                "kind": "photo",
                "filename": "other.jpg",
                "mimeType": "image/jpeg",
                "dataBase64": "!!!not-decoded!!!",
                "idempotencyKey": "att-photo-1",
            },
        )
        self.assertEqual(status, 200)
        self.assertEqual(up1_replay["attachment"]["id"], att_id)

        # 2) Валидное голосовое WAV
        status, _, up2 = self.request_json(
            "POST",
            f"/api/reports/{tid_enc}/attachments?token={quote(tok)}",
            payload={
                "kind": "audio",
                "filename": "voice.wav",
                "mimeType": "audio/wav",
                "dataBase64": wav_b64,
                "durationSec": 4,
            },
        )
        self.assertEqual(status, 201)
        wav_id = up2["attachment"]["id"]

        # 3) Кадр из видео JPEG
        status, _, _ = self.request_json(
            "POST",
            f"/api/reports/{tid_enc}/attachments?token={quote(tok)}",
            payload={"kind": "video_frame", "filename": "f.jpg", "mimeType": "image/jpeg", "dataBase64": jpeg_b64},
        )
        self.assertEqual(status, 201)

        # 4) Четвёртое вложение → 400 (лимит 3)
        status, _, _ = self.request_json(
            "POST",
            f"/api/reports/{tid_enc}/attachments?token={quote(tok)}",
            payload={"kind": "photo", "filename": "extra.jpg", "mimeType": "image/jpeg", "dataBase64": jpeg_b64},
        )
        self.assertEqual(status, 400)

        # Повтор по заголовку Idempotency-Key уже существующего ключа при лимите 3/3 → 200
        status, _, up1_hdr_replay = self.request_json(
            "POST",
            f"/api/reports/{tid_enc}/attachments?token={quote(tok)}",
            payload={"kind": "photo", "filename": "a.jpg", "mimeType": "image/jpeg", "dataBase64": jpeg_b64},
            headers={"Idempotency-Key": "att-photo-1"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(up1_hdr_replay["attachment"]["id"], att_id)

        # Доступ к вложению без токена админа → 401
        status, _, _ = self.request_raw("GET", f"/api/admin/attachments/{att_id}")
        self.assertEqual(status, 401)

        # Доступ к вложению админа → 200 + nosniff
        auth = self._admin_headers()
        status, hdrs, raw = self.request_raw("GET", f"/api/admin/attachments/{att_id}", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(raw, self._tiny_jpeg())
        self.assertEqual(hdrs.get("X-Content-Type-Options"), "nosniff")

        # Range-запрос для аудио → 206 Partial Content (включая регистронезависимый BYTES=)
        status, hdrs, part = self.request_raw(
            "GET",
            f"/api/admin/attachments/{wav_id}",
            headers={**auth, "Range": "BYTES=0-11"},
        )
        self.assertEqual(status, 206)
        self.assertEqual(part[:4], b"RIFF")
        self.assertEqual(len(part), 12)

        # Неудовлетворимые Range-запросы → 416 Range Not Satisfiable без тела
        wav_len = len(self._tiny_wav())
        for bad_range in (f"bytes={wav_len}-", "bytes=999-1000", "bytes=10-5", "bytes=-0"):
            status, hdrs, body_416 = self.request_raw(
                "GET",
                f"/api/admin/attachments/{wav_id}",
                headers={**auth, "Range": bad_range},
            )
            self.assertEqual(status, 416, bad_range)
            self.assertEqual(hdrs.get("Content-Range"), f"bytes */{wav_len}", bad_range)
            self.assertEqual(hdrs.get("Content-Length"), "0", bad_range)
            self.assertEqual(body_416, b"", bad_range)

        # Публичный доступ заявителя по токену
        status, _, _ = self.request_raw("GET", f"/api/reports/{tid_enc}/attachments/{att_id}?token=bad")
        self.assertEqual(status, 403)
        status, _, pub_raw = self.request_raw("GET", f"/api/reports/{tid_enc}/attachments/{att_id}?token={quote(tok)}")
        self.assertEqual(status, 200)
        self.assertEqual(pub_raw, self._tiny_jpeg())

        # Сортировки в /api/admin/tickets
        status, _, oldest = self.request_json("GET", "/api/admin/tickets?sort=oldest", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(oldest["tickets"][0]["id"], "УЧ-2026-0001")

        status, _, by_att = self.request_json("GET", "/api/admin/tickets?sort=attachments", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(by_att["tickets"][0]["id"], tid)
        self.assertEqual(by_att["tickets"][0]["attachmentCount"], 3)

        status, _, by_status = self.request_json("GET", "/api/admin/tickets?sort=status", headers=auth)
        self.assertEqual(status, 200)
        self.assertEqual(by_status["tickets"][-1]["status"], "in_progress")

        for s_mode in ("newest", "department", "locality"):
            status, _, s_res = self.request_json("GET", f"/api/admin/tickets?sort={s_mode}", headers=auth)
            self.assertEqual(status, 200, s_mode)
            self.assertEqual(s_res["sort"], s_mode)

        status, _, _ = self.request_json("GET", "/api/admin/tickets?sort=invalid_sort", headers=auth)
        self.assertEqual(status, 400)

        # Мягкая миграция старой БД без колонок auth_stub и ticket_attachments.idempotency_key
        legacy_path = self.tmp_path / "legacy.db"
        with sqlite3.connect(legacy_path) as conn:
            conn.execute(
                """
                CREATE TABLE tickets (
                    id TEXT PRIMARY KEY, track_token TEXT NOT NULL, idempotency_key TEXT UNIQUE, text TEXT NOT NULL,
                    locality TEXT NOT NULL DEFAULT 'Весь округ', status TEXT NOT NULL DEFAULT 'new',
                    topic TEXT NOT NULL, department_id INTEGER, routing_reason TEXT NOT NULL DEFAULT '',
                    linked_to_id TEXT, staff_note TEXT NOT NULL DEFAULT '', public_reply TEXT NOT NULL DEFAULT '',
                    is_demo INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE ticket_attachments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticket_id TEXT NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
                    kind TEXT NOT NULL CHECK (kind IN ('photo', 'video_frame', 'audio')),
                    filename TEXT NOT NULL, mime_type TEXT NOT NULL, size_bytes INTEGER NOT NULL,
                    original_size_bytes INTEGER, exif_stripped INTEGER NOT NULL DEFAULT 0,
                    duration_sec INTEGER, data_b64 TEXT NOT NULL, created_at TEXT NOT NULL
                )
                """
            )
        migrated = Database(legacy_path)
        with migrated.connect() as conn:
            cols = {r["name"] for r in conn.execute("PRAGMA table_info(tickets)").fetchall()}
            att_cols = {r["name"] for r in conn.execute("PRAGMA table_info(ticket_attachments)").fetchall()}
            idx_names = {r["name"] for r in conn.execute("PRAGMA index_list(ticket_attachments)").fetchall()}
        self.assertIn("auth_stub", cols)
        self.assertIn("idempotency_key", att_cols)
        self.assertIn("idx_ticket_attachments_idem", idx_names)


class TestSecurityHardening(BackendTestBase):
    def test_csrf_cookie_attributes_and_source_url_validation(self) -> None:
        # Secure cookie при X-Forwarded-Proto: https
        status, headers, data = self.request_json(
            "POST",
            "/api/admin/login",
            payload={"password": self.admin_password},
            headers={"X-Forwarded-Proto": "https, http"},
        )
        self.assertEqual(status, 200)
        token = data["token"]
        cookie_hdr = f"nest_admin={token}"
        set_cookie = headers.get("Set-Cookie", "")
        self.assertIn("Path=/api/admin", set_cookie)
        self.assertIn("; Secure", set_cookie)

        # Origin mismatch с Cookie → 403
        status, _, _ = self.request_json(
            "POST",
            "/api/admin/publications",
            payload={"category": "Тест", "title": "Проверка", "summary": "Текст"},
            headers={"Cookie": cookie_hdr, "Origin": "https://evil.example"},
        )
        self.assertEqual(status, 403)

        # Origin: null с Cookie → 403
        status, _, _ = self.request_json(
            "POST",
            "/api/admin/publications",
            payload={"category": "Тест", "title": "Проверка", "summary": "Текст"},
            headers={"Cookie": cookie_hdr, "Origin": "null"},
        )
        self.assertEqual(status, 403)

        # Sec-Fetch-Site != same-origin с Cookie → 403
        status, _, _ = self.request_json(
            "POST",
            "/api/admin/publications",
            payload={"category": "Тест", "title": "Проверка", "summary": "Текст"},
            headers={"Cookie": cookie_hdr, "Sec-Fetch-Site": "cross-site"},
        )
        self.assertEqual(status, 403)

        # Непустое тело с не-JSON Content-Type и Cookie → 415
        status, resp_hdrs, _ = self.request_raw(
            "POST",
            "/api/admin/publications",
            body=b"category=test",
            headers={"Cookie": cookie_hdr, "Content-Type": "text/plain"},
        )
        self.assertEqual(status, 415)
        self.assertEqual(resp_hdrs.get("Connection", "").lower(), "close")

        # Валидные same-origin заголовки с Cookie → 201
        status, _, created = self.request_json(
            "POST",
            "/api/admin/publications",
            payload={"category": "Тест", "title": "Совпадающий Origin", "summary": "Текст проверки"},
            headers={
                "Cookie": cookie_hdr,
                "Origin": f"http://{self.host}:{self.port}",
                "Sec-Fetch-Site": "same-origin",
            },
        )
        self.assertEqual(status, 201)

        # Заголовок X-Admin-Token освобождает от cookie-CSRF проверки
        status, _, _ = self.request_json(
            "DELETE",
            f"/api/admin/publications/{created['publication']['id']}",
            headers={"X-Admin-Token": token, "Origin": "https://other.example"},
        )
        self.assertEqual(status, 200)

        # sourceUrl с запрещёнными символами → 400
        for bad_url in (
            'https://admnesterov.ru/"onclick=1',
            "https://admnesterov.ru/'test",
            "https://admnesterov.ru/<script>",
            "https://admnesterov.ru/a b",
            "https://admnesterov.ru/a\x00b",
            "https://admnesterov.ru/a\r\nb",
            "https://admnesterov.ru/a\tb",
        ):
            status, _, err = self.request_json(
                "PATCH",
                "/api/admin/documents/1526",
                payload={"sourceUrl": bad_url},
                headers={"X-Admin-Token": token},
            )
            self.assertEqual(status, 400, f"Expected 400 for {bad_url!r}: {err}")

        # Logout с X-Forwarded-Proto: https сохраняет Path=/api/admin и Secure
        status, out_hdrs, _ = self.request_json(
            "POST",
            "/api/admin/logout",
            headers={"Cookie": cookie_hdr, "X-Forwarded-Proto": "https"},
        )
        self.assertEqual(status, 200)
        clear_cookie = out_hdrs.get("Set-Cookie", "")
        self.assertIn("Path=/api/admin", clear_cookie)
        self.assertIn("Max-Age=0", clear_cookie)
        self.assertIn("; Secure", clear_cookie)

    def test_attachment_magic_bytes_infinity_and_closed_ticket(self) -> None:
        token, _ = self.login_admin()
        status, _, created = self.request_json(
            "POST",
            "/api/reports",
            payload={"text": "Тестовое обращение для проверки вложений", "locality": "Нестеров"},
        )
        self.assertEqual(status, 201)
        tid = created["id"]
        tok = created["trackToken"]
        tid_enc = quote(tid, safe="")
        url = f"/api/reports/{tid_enc}/attachments?token={quote(tok)}"

        # Фейковые MP3 (UTF-16LE BOM / слишком короткий / зарезервированный слой / плохой ID3) → 400
        for fake_mp3 in (
            b"\xff\xfe",
            b"\xff\xfe\x3c\x00",
            b"\xff\xfe\xf0\x00",
            b"\xff\xe0\x00\x00",
            b"\xff\xea\x90\x00",
            b"ID3\x03\x00\x00\x80\x00\x00\x00",
            b"ID3\x03\x00",
        ):
            status, _, _ = self.request_json(
                "POST",
                url,
                payload={
                    "kind": "audio",
                    "filename": "fake.mp3",
                    "mimeType": "audio/mpeg",
                    "dataBase64": base64.b64encode(fake_mp3).decode("ascii"),
                },
            )
            self.assertEqual(status, 400, f"Fake MP3 accepted: {fake_mp3!r}")

        # Фейковый MP4 (ftypheic) → 400
        status, _, _ = self.request_json(
            "POST",
            url,
            payload={
                "kind": "audio",
                "filename": "fake.m4a",
                "mimeType": "audio/mp4",
                "dataBase64": base64.b64encode(b"\x00\x00\x00\x18ftypheic").decode("ascii"),
            },
        )
        self.assertEqual(status, 400)

        # Infinity в durationSec и originalSizeBytes не приводит к 500
        valid_mp3_id3 = base64.b64encode(b"ID3\x03\x00\x00\x00\x00\x00\x00\xff\xfb\x90\x00").decode("ascii")
        status, _, res = self.request_json(
            "POST",
            url,
            payload={
                "kind": "audio",
                "filename": "voice.mp3",
                "mimeType": "audio/mpeg",
                "dataBase64": valid_mp3_id3,
                "durationSec": "Infinity",
                "originalSizeBytes": "Infinity",
            },
        )
        self.assertEqual(status, 201)
        self.assertIsNone(res["attachment"]["durationSec"])
        self.assertIsNone(res["attachment"]["originalSizeBytes"])

        # Валидный M4A с JSON-литералом Infinity / 1e400 в сыром теле
        valid_m4a = base64.b64encode(b"\x00\x00\x00\x18ftypM4A ").decode("ascii")
        raw_json = (
            '{"kind":"audio","filename":"v.m4a","mimeType":"audio/mp4",'
            f'"dataBase64":"{valid_m4a}","durationSec":Infinity,"originalSizeBytes":1e400}}'
        ).encode("utf-8")
        status, _, raw_body = self.request_raw(
            "POST",
            url,
            body=raw_json,
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(status, 201)
        parsed = json.loads(raw_body.decode("utf-8"))
        self.assertIsNone(parsed["attachment"]["durationSec"])
        self.assertIsNone(parsed["attachment"]["originalSizeBytes"])

        # Переводим заявку в resolved → загрузка вложения отклоняется с 400 (до b64decode)
        status, _, _ = self.request_json(
            "PATCH",
            f"/api/admin/tickets/{tid_enc}",
            payload={"status": "resolved"},
            headers={"X-Admin-Token": token},
        )
        self.assertEqual(status, 200)

        status, _, err = self.request_json(
            "POST",
            url,
            payload={
                "kind": "audio",
                "filename": "late.mp3",
                "mimeType": "audio/mpeg",
                "dataBase64": "!!!not-base64!!!",
            },
        )
        self.assertEqual(status, 400)
        self.assertIn("закрытой", err["error"].lower())

    def test_login_rate_limit_default_admin_pass_and_helpers(self) -> None:
        # По умолчанию на сервере раздельные лимитеры: 15 (reports), 60 (attachments), 15 (login)
        self.assertEqual(self.server.attachment_rate_limiter.max_requests, 60)
        self.assertEqual(self.server.login_rate_limiter.max_requests, 15)

        # Лимит на /api/admin/login → 429 + Connection: close + Retry-After
        with tempfile.TemporaryDirectory() as tmp:
            srv = create_server(
                host="127.0.0.1",
                port=0,
                db_path=Path(tmp) / "login_rl.db",
                public_dir=PROJECT_ROOT / "public",
                admin_password=DEFAULT_ADMIN_PASS,
                rate_limit_max=1,
                login_rate_limiter=SlidingWindowRateLimiter(max_requests=3, window_seconds=60.0),
                quiet=True,
            )
            t = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
            t.start()
            try:
                h, p = srv.server_address
                # defaultAdminPass == True при стандартном пароле, сам пароль не отдаётся
                with urlopen(f"http://{h}:{p}/api/health", timeout=5.0) as resp:
                    raw = resp.read().decode("utf-8")
                    self.assertNotIn(DEFAULT_ADMIN_PASS, raw)
                    self.assertIs(json.loads(raw)["defaultAdminPass"], True)

                for _ in range(3):
                    req = Request(
                        f"http://{h}:{p}/api/admin/login",
                        data=b'{"password":"bad"}',
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with self.assertRaises(HTTPError) as ctx:
                        urlopen(req, timeout=5.0)
                    self.assertEqual(ctx.exception.code, 401)
                    ctx.exception.read()

                req = Request(
                    f"http://{h}:{p}/api/admin/login",
                    data=b'{"password":"bad"}',
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with self.assertRaises(HTTPError) as ctx:
                    urlopen(req, timeout=5.0)
                self.assertEqual(ctx.exception.code, 429)
                self.assertIn("Retry-After", ctx.exception.headers)
                self.assertEqual((ctx.exception.headers.get("Connection") or "").lower(), "close")
                ctx.exception.read()
            finally:
                srv.shutdown()
                srv.server_close()
                t.join(timeout=3.0)

        # Очистка устаревших бакетов SlidingWindowRateLimiter
        rl = SlidingWindowRateLimiter(max_requests=5, window_seconds=1.0)
        stale_ts = time.monotonic() - 10.0
        for i in range(260):
            rl._hits[f"10.0.0.{i}"] = deque([stale_ts])
        ok, _ = rl.allow("10.0.1.1")
        self.assertTrue(ok)
        self.assertEqual(list(rl._hits.keys()), ["10.0.1.1"])

        # Маскирование token= в log_message (включая %-кодировку в URL)
        handler = NesterovRequestHandler.__new__(NesterovRequestHandler)
        handler.server = self.server
        handler.client_address = ("127.0.0.1", 12345)
        old_quiet = self.server.quiet
        self.server.quiet = False
        buf = io.StringIO()
        try:
            with patch.object(sys, "stderr", buf):
                handler.log_message(
                    '"%s" %s %s',
                    "GET /api/reports/%D0%A3%D0%A7-2026-0001?token=superSecret123&x=1 HTTP/1.1",
                    "200",
                    "-",
                )
        finally:
            self.server.quiet = old_quiet
        logged = buf.getvalue()
        self.assertNotIn("superSecret123", logged)
        self.assertIn("token=***&x=1", logged)
        self.assertIn("%D0%A3%D0%A7", logged)

        # Сортировка по locality с буквой «ё» (Ёлкино между Д и Ж, не после Я)
        for loc in ("Янтарный", "Ёлкино", "Дворики", "Жуково"):
            status, _, _ = self.request_json(
                "POST",
                "/api/reports",
                payload={"text": f"Проверка сортировки для {loc}", "locality": loc},
            )
            self.assertEqual(status, 201)
        token, _ = self.login_admin()
        status, _, sorted_loc = self.request_json(
            "GET", "/api/admin/tickets?sort=locality", headers={"X-Admin-Token": token}
        )
        self.assertEqual(status, 200)
        locs = [t["locality"] for t in sorted_loc["tickets"] if t["locality"] in ("Янтарный", "Ёлкино", "Дворики", "Жуково")]
        self.assertEqual(locs, ["Дворики", "Ёлкино", "Жуково", "Янтарный"])


class TestSttGuardsAndTranscript(BackendTestBase):
    @staticmethod
    def _tiny_wav() -> bytes:
        import struct
        data = b"\x00\x00\x00\x00"
        return (
            b"RIFF"
            + struct.pack("<I", 36 + len(data))
            + b"WAVEfmt "
            + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 16000, 2, 16)
            + b"data"
            + struct.pack("<I", len(data))
            + data
        )

    def test_stt_disabled_guards_and_transcript_persistence(self) -> None:
        status, _, _ = self.request_json("GET", "/api/stt")
        self.assertEqual(status, 405)

        old_dis = os.environ.get("NESTEROV_STT_DISABLED")
        os.environ["NESTEROV_STT_DISABLED"] = "1"
        try:
            status, _, health = self.request_json("GET", "/api/health")
            self.assertEqual(status, 200)
            self.assertFalse(health["stt"]["available"])

            wav_b64 = base64.b64encode(self._tiny_wav()).decode("ascii")
            status, _, _ = self.request_json(
                "POST",
                "/api/stt",
                payload={"mimeType": "audio/wav", "dataBase64": wav_b64},
            )
            self.assertEqual(status, 503)

            status, _, rep = self.request_json(
                "POST",
                "/api/reports",
                payload={"text": "Тестовая заявка с расшифровкой"},
            )
            self.assertEqual(status, 201)
            tid_enc = quote(rep["id"], safe="")
            tok = rep["trackToken"]
            status, _, up_audio = self.request_json(
                "POST",
                f"/api/reports/{tid_enc}/attachments",
                payload={
                    "kind": "audio",
                    "filename": "v.wav",
                    "mimeType": "audio/wav",
                    "dataBase64": wav_b64,
                    "transcript": "  В Краснолесье   не горит фонарь  ",
                },
                headers={"X-Track-Token": tok},
            )
            self.assertEqual(status, 201)
            self.assertEqual(
                up_audio["attachment"]["transcript"],
                "В Краснолесье не горит фонарь",
            )
            att_id = up_audio["attachment"]["id"]

            status, _, _ = self.request_json("POST", f"/api/admin/attachments/{att_id}/transcribe", payload={})
            self.assertEqual(status, 401)

            status, _, login = self.request_json(
                "POST", "/api/admin/login", payload={"password": self.admin_password}
            )
            self.assertEqual(status, 200)
            auth = {"X-Admin-Token": login["token"]}
            status, _, _ = self.request_json(
                "GET", f"/api/admin/attachments/{att_id}/transcribe", headers=auth
            )
            self.assertEqual(status, 405)
            status, _, _ = self.request_json(
                "POST", f"/api/admin/attachments/{att_id}/transcribe", payload={}, headers=auth
            )
            self.assertEqual(status, 503)

            status, _, tickets = self.request_json("GET", "/api/admin/tickets", headers=auth)
            self.assertEqual(status, 200)
            found = next(t for t in tickets["tickets"] if t["id"] == rep["id"])
            self.assertEqual(found["attachments"][0]["transcript"], "В Краснолесье не горит фонарь")
        finally:
            if old_dis is None:
                os.environ.pop("NESTEROV_STT_DISABLED", None)
            else:
                os.environ["NESTEROV_STT_DISABLED"] = old_dis


class TestCmsGuides(BackendTestBase):
    def test_guide_school_seed_update_preserves_editor_changes(self) -> None:
        db = self.server.db
        old = "Начните со сквера С. К. Нестерова, исторической застройки, пожарного депо и центра «ПлатФорма»."
        for text in [old, "Описание от редактора"]:
            with db.connect() as conn:
                conn.execute("UPDATE guides SET summary = ? WHERE locality = 'Нестеров'", (text,))
            db.init_db()
            _, _, catalog = self.request_json("GET", "/api/catalog")
            guide = next(g for g in catalog["guides"] if g["locality"] == "Нестеров")
            self.assertEqual(guide["summary"], text.replace('центра «ПлатФорма»', 'Школы креативных индустрий'))

    def test_cms_guides_crud_primary_and_photo_validation(self) -> None:
        # Public catalog includes 6 starter guides
        status, _, cat = self.request_json("GET", "/api/catalog")
        self.assertEqual(status, 200)
        self.assertEqual(len(cat["guides"]), 6)

        # Unauthenticated creation rejected
        status, _, _ = self.request_json(
            "POST", "/api/admin/guides", payload={"locality": "Илюшино", "title": "Тест", "summary": "Описание"}
        )
        self.assertEqual(status, 401)

        _, _, login = self.request_json("POST", "/api/admin/login", payload={"password": self.admin_password})
        auth = {"X-Admin-Token": login["token"]}

        # Traversal / external photo rejected
        for bad_photo in ("../secret.jpg", "https://evil.example/x.jpg", "assets/x.svg"):
            status, _, _ = self.request_json(
                "POST",
                "/api/admin/guides",
                payload={"locality": "Илюшино", "title": "Дом культуры", "summary": "Мероприятия", "photo": bad_photo},
                headers=auth,
            )
            self.assertEqual(status, 400, bad_photo)

        # Create primary guide for Илюшино
        status, _, created1 = self.request_json(
            "POST",
            "/api/admin/guides",
            payload={
                "locality": "Илюшино",
                "title": "Центр посёлка Илюшино",
                "summary": "Парк и дом культуры в центре посёлка.",
                "photo": "assets/photo-alley.jpg",
                "isPrimary": True,
                "published": True,
            },
            headers=auth,
        )
        self.assertEqual(status, 201)
        g1 = created1["guide"]["id"]
        self.assertTrue(created1["guide"]["isPrimary"])

        # Create second primary guide for same locality -> first loses isPrimary
        status, _, created2 = self.request_json(
            "POST",
            "/api/admin/guides",
            payload={
                "locality": "Илюшино",
                "title": "Аллея в Илюшине",
                "summary": "Тихая прогулочная аллея для жителей.",
                "isPrimary": True,
                "published": True,
            },
            headers=auth,
        )
        self.assertEqual(status, 201)
        g2 = created2["guide"]["id"]

        _, _, content = self.request_json("GET", "/api/admin/content", headers=auth)
        by_id = {g["id"]: g for g in content["guides"]}
        self.assertFalse(by_id[g1]["isPrimary"])
        self.assertTrue(by_id[g2]["isPrimary"])

        # Hide g2 -> disappears from public catalog, stays in admin content
        status, _, _ = self.request_json(
            "PATCH", f"/api/admin/guides/{g2}", payload={"published": False}, headers=auth
        )
        self.assertEqual(status, 200)
        _, _, cat2 = self.request_json("GET", "/api/catalog")
        pub_ids = {g["id"] for g in cat2["guides"]}
        self.assertIn(g1, pub_ids)
        self.assertNotIn(g2, pub_ids)

        # Delete g1 & g2; restart DB must not re-seed if user removed a starter guide
        for gid in (g1, g2):
            status, _, _ = self.request_json("DELETE", f"/api/admin/guides/{gid}", headers=auth)
            self.assertEqual(status, 200)
        starter_id = content["guides"][0]["id"]
        status, _, _ = self.request_json("DELETE", f"/api/admin/guides/{starter_id}", headers=auth)
        self.assertEqual(status, 200)
        self.server.db.init_db()
        _, _, content_after = self.request_json("GET", "/api/admin/content", headers=auth)
        self.assertEqual(len(content_after["guides"]), 5)


class TestBroadcastAndQuestions(BackendTestBase):
    def test_broadcast_config_and_questions_lifecycle(self) -> None:
        status, _, cat = self.request_json("GET", "/api/catalog")
        self.assertEqual(status, 200)
        self.assertEqual(cat["broadcast"]["status"], "archive")
        self.assertFalse(cat["broadcast"]["questionsOpen"])
        self.assertNotIn("broadcastQuestions", cat)

        # Public GET of questions is blocked
        status, _, _ = self.request_json("GET", "/api/broadcast/questions")
        self.assertEqual(status, 405)

        question = {"question": "Когда будет следующая встреча?"}
        status, _, _ = self.request_json("POST", "/api/broadcast/questions", payload=question)
        self.assertEqual(status, 409)
        _, _, login = self.request_json("POST", "/api/admin/login", payload={"password": self.admin_password})
        auth = {"X-Admin-Token": login["token"]}
        config = {"status": "scheduled", "title": "Встреча по вопросам ЖКХ", "questionsOpen": True}
        for invalid in ("", "2001-03-01T12:00", "скоро"):
            status, _, _ = self.request_json("PATCH", "/api/admin/broadcast",
                payload={**config, "scheduledAt": invalid}, headers=auth)
            self.assertEqual(status, 400)
        status, _, res = self.request_json("PATCH", "/api/admin/broadcast",
            payload={**config, "scheduledAt": "2099-03-01T12:00"}, headers=auth)
        self.assertEqual(status, 200)
        self.assertTrue(res["broadcast"]["questionsOpen"])
        with patch("backend.db.upcoming_broadcast", return_value=False):
            status, _, _ = self.request_json("POST", "/api/broadcast/questions", payload=question)
            self.assertEqual(status, 409)

        # Submit a public question
        status, _, created = self.request_json(
            "POST",
            "/api/broadcast/questions",
            payload={"question": "Когда отремонтируют фонари в Токаревке?", "locality": "Токаревка", "authorName": "Иван"},
        )
        self.assertEqual(status, 201)
        qid = created["id"]

        # Unauthenticated PATCH blocked
        status, _, _ = self.request_json("PATCH", "/api/admin/broadcast", payload={"status": "live"})
        self.assertEqual(status, 401)

        _, _, login = self.request_json("POST", "/api/admin/login", payload={"password": self.admin_password})
        auth = {"X-Admin-Token": login["token"]}

        # Invalid URL rejected
        for bad in ("http://vk.com/video-1_2", "javascript:alert(1)", "https://ok.ru/a b"):
            status, _, _ = self.request_json("PATCH", "/api/admin/broadcast", payload={"streamUrl": bad}, headers=auth)
            self.assertEqual(status, 400, bad)

        # Switch to live + close questions
        status, _, upd = self.request_json(
            "PATCH",
            "/api/admin/broadcast",
            payload={
                "status": "live",
                "title": "Онлайн-встреча по ЖКХ",
                "streamUrl": "https://vkvideo.ru/video-12345_67890",
                "questionsOpen": False,
            },
            headers=auth,
        )
        self.assertEqual(status, 200)
        self.assertEqual(upd["broadcast"]["status"], "live")
        self.assertFalse(upd["broadcast"]["questionsOpen"])

        # Closed questions rejected with 409
        status, _, _ = self.request_json(
            "POST", "/api/broadcast/questions", payload={"question": "Ещё один вопрос к эфиру?"}
        )
        self.assertEqual(status, 409)

        # Moderate & delete question in admin
        _, _, content = self.request_json("GET", "/api/admin/content", headers=auth)
        self.assertTrue(any(q["id"] == qid and q["locality"] == "Токаревка" for q in content["broadcastQuestions"]))
        status, _, q_upd = self.request_json(
            "PATCH", f"/api/admin/broadcast/questions/{qid}", payload={"status": "answered"}, headers=auth
        )
        self.assertEqual(status, 200)
        self.assertEqual(q_upd["question"]["status"], "answered")
        status, _, _ = self.request_json("DELETE", f"/api/admin/broadcast/questions/{qid}", headers=auth)
        self.assertEqual(status, 200)


class TestModeration(BackendTestBase):
    def test_ticket_and_recording_deletion(self):
        db = self.server.db
        child, _ = db.create_report(text="Соседнее обращение о фонаре")
        parent, _ = db.create_report(text="Не горит фонарь у дома")
        db.update_ticket(child["id"], {"status": "linked", "linkedToId": parent["id"]})
        path = "/api/admin/tickets/" + quote(parent["id"])
        db.add_report_attachment(parent["id"], parent["trackToken"], kind="photo", filename="a.jpg",
                                 mime_type="image/jpeg", data_b64="/9j/AA==")
        for endpoint in (path, "/api/admin/attachments/1", "/api/admin/broadcast", "/api/admin/recordings/1"):
            self.assertEqual(self.request_json("DELETE", endpoint)[0], 401)
        _, _, session = self.request_json("POST", "/api/admin/login", payload={"password": self.admin_password})
        auth = {"X-Admin-Token": session["token"]}
        self.assertEqual(self.request_json("DELETE", path, headers=auth)[0], 200)
        self.assertEqual(self.request_json("DELETE", path, headers=auth)[0], 404)
        with db.connect() as conn:
            for table in ("ticket_history", "ticket_attachments"):
                self.assertEqual(conn.execute(f"SELECT count(*) FROM {table} WHERE ticket_id=?", (parent["id"],)).fetchone()[0], 0)
            row = conn.execute("SELECT status,linked_to_id FROM tickets WHERE id=?", (child["id"],)).fetchone()
            self.assertEqual(tuple(row), ("new", None))
        latest, _ = db.create_report(text="Повторная заявка о фонаре")
        self.assertNotEqual(parent["id"], latest["id"])
        self.assertEqual(db.list_recordings(), [])
        old = db.list_recordings(include_hidden=True)[0]
        self.assertTrue(old["hidden"])
        self.assertEqual(self.request_json("DELETE", "/api/admin/recordings/" + str(old["id"]), headers=auth)[0], 200)
        for url in ("/api/catalog", "/api/broadcast/status"):
            self.assertNotIn("ok.ru/nesterovonline", str(self.request_json("GET", url)[2]["broadcast"]))
        data = {"status":"archive", "title":"Запись встречи", "streamUrl":"https://example.org/meeting"}
        db.update_broadcast(data)
        self.assertEqual(self.request_json("POST", "/api/admin/broadcast/archive", headers=auth)[0], 200)
        archived = db.list_recordings()[0]
        self.assertEqual(archived["streamUrl"], data["streamUrl"])
        self.assertEqual(self.request_json("DELETE", "/api/admin/recordings/" + str(archived["id"]), headers=auth)[0], 200)
        db.update_broadcast(data)
        self.assertEqual(self.request_json("DELETE", "/api/admin/broadcast", headers=auth)[0], 200)
        db.init_db()
        self.assertFalse(db.get_broadcast()["streamUrl"])
        self.assertEqual(db.list_recordings(include_hidden=True), [])


class TestTicketArchiveAndMigration(BackendTestBase):
    def test_archive_status_filter_and_legacy_migration(self) -> None:
        # 1) Create a legacy SQLite DB with old CHECK(status) + attachment + history + linked_to_id
        with tempfile.TemporaryDirectory() as td:
            legacy_path = Path(td) / "legacy.db"
            Database(legacy_path)
            raw = sqlite3.connect(str(legacy_path), isolation_level=None)
            try:
                raw.execute("PRAGMA foreign_keys = OFF")
                raw.execute("PRAGMA legacy_alter_table = ON")
                raw.execute("BEGIN")
                raw.execute("ALTER TABLE tickets RENAME TO tmp_t")
                raw.execute(
                    """
                    CREATE TABLE tickets (
                        id TEXT PRIMARY KEY,
                        track_token TEXT NOT NULL,
                        idempotency_key TEXT UNIQUE,
                        text TEXT NOT NULL,
                        locality TEXT NOT NULL DEFAULT 'Весь округ',
                        status TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'in_progress', 'linked', 'resolved')),
                        topic TEXT NOT NULL,
                        department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL,
                        routing_reason TEXT NOT NULL DEFAULT '',
                        linked_to_id TEXT REFERENCES tickets(id) ON DELETE SET NULL,
                        staff_note TEXT NOT NULL DEFAULT '',
                        public_reply TEXT NOT NULL DEFAULT '',
                        auth_stub TEXT NOT NULL DEFAULT '',
                        latitude REAL,
                        longitude REAL,
                        is_demo INTEGER NOT NULL DEFAULT 1,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                    """
                )
                raw.execute("INSERT INTO tickets SELECT * FROM tmp_t")
                raw.execute("DROP TABLE tmp_t")
                raw.execute("UPDATE tickets SET linked_to_id = 'УЧ-2026-0001' WHERE id = 'УЧ-2026-0002'")
                raw.execute(
                    """
                    INSERT INTO ticket_attachments (
                        ticket_id, kind, filename, mime_type, size_bytes,
                        original_size_bytes, exif_stripped, data_b64, created_at
                    )
                    VALUES ('УЧ-2026-0001', 'photo', 'x.jpg', 'image/jpeg', 4, 4, 1, '/9j/2Q==', '2026-12-16T00:00:00Z')
                    """
                )
                raw.execute("COMMIT")
                raw.execute("PRAGMA legacy_alter_table = OFF")
                raw.execute("PRAGMA foreign_keys = ON")
            finally:
                raw.close()

            # Re-open via Database -> triggers safe rebuild migration
            migrated = Database(legacy_path)
            chk = sqlite3.connect(str(legacy_path))
            try:
                chk.execute("PRAGMA foreign_keys = ON")
                self.assertEqual(chk.execute("PRAGMA foreign_key_check").fetchall(), [])
                ddls = "\n".join(
                    r[0] or "" for r in chk.execute("SELECT sql FROM sqlite_master WHERE type='table'").fetchall()
                )
                self.assertNotIn("old_tickets", ddls)
                self.assertIn("'archived'", ddls)
                self.assertEqual(chk.execute("SELECT COUNT(*) FROM tickets").fetchone()[0], 2)
                self.assertEqual(chk.execute("SELECT COUNT(*) FROM ticket_attachments").fetchone()[0], 1)
                self.assertEqual(
                    chk.execute("SELECT linked_to_id FROM tickets WHERE id='УЧ-2026-0002'").fetchone()[0],
                    "УЧ-2026-0001",
                )
                self.assertGreaterEqual(chk.execute("SELECT COUNT(*) FROM ticket_history").fetchone()[0], 2)
            finally:
                chk.close()
            migrated.update_ticket("УЧ-2026-0002", {"status": "archived"}, actor="staff")

        # 2) HTTP API: archive, status=active excludes archived, status=archived includes it, attachment blocked
        _, _, rep = self.request_json("POST", "/api/reports", payload={"text": "Тестовая заявка для переноса в архив"})
        tid, tok = rep["id"], rep["trackToken"]
        _, _, login = self.request_json("POST", "/api/admin/login", payload={"password": self.admin_password})
        auth = {"X-Admin-Token": login["token"]}

        st, _, upd = self.request_json(
            "PATCH", f"/api/admin/tickets/{quote(tid, safe='')}", payload={"status": "archived"}, headers=auth
        )
        self.assertEqual(st, 200)
        self.assertEqual(upd["ticket"]["status"], "archived")

        _, _, active_list = self.request_json("GET", "/api/admin/tickets?status=active", headers=auth)
        self.assertNotIn(tid, {t["id"] for t in active_list["tickets"]})
        self.assertEqual(active_list["counts"]["archived"], 1)
        self.assertEqual(active_list["counts"]["active"], active_list["counts"]["total"] - 1)

        _, _, arch_list = self.request_json("GET", "/api/admin/tickets?status=archived", headers=auth)
        self.assertEqual([t["id"] for t in arch_list["tickets"]], [tid])

        # Uploading attachment to archived ticket is rejected
        st, _, _ = self.request_raw(
            "POST",
            f"/api/reports/{quote(tid, safe='')}/attachments?token={quote(tok, safe='')}",
            body=b"\xff\xd8\xff\xd9",
            headers={"Content-Type": "image/jpeg", "X-Attachment-Kind": "photo", "X-Attachment-Filename": "a.jpg"},
        )
        self.assertEqual(st, 400)


class TestStudioSignaling(BackendTestBase):
    def test_studio_webrtc_signaling_and_isolation(self) -> None:
        # Offline by default
        st, _, status_body = self.request_json("GET", "/api/broadcast/status")
        self.assertEqual(st, 200)
        self.assertFalse(status_body["broadcast"]["studioLive"])
        self.assertEqual(status_body["broadcast"]["status"], "archive")

        # Viewer cannot join while offline
        st, _, _ = self.request_json("POST", "/api/broadcast/viewers", payload={})
        self.assertEqual(st, 409)

        # Unauthenticated host start rejected
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/start", payload={})
        self.assertEqual(st, 401)

        _, _, login = self.request_json("POST", "/api/admin/login", payload={"password": self.admin_password})
        auth = {"X-Admin-Token": login["token"]}

        st, _, started = self.request_json("POST", "/api/admin/broadcast/studio/start", payload={}, headers=auth)
        self.assertEqual(st, 200)
        sid = started["sessionId"]
        self.assertTrue(started["iceServers"])

        # Public status now automatically reports live + studioLive
        st, _, status_live = self.request_json("GET", "/api/broadcast/status")
        self.assertEqual(st, 200)
        self.assertTrue(status_live["broadcast"]["studioLive"])
        self.assertEqual(status_live["broadcast"]["status"], "live")

        # Viewer joins
        st, _, v1 = self.request_json("POST", "/api/broadcast/viewers", payload={})
        self.assertEqual(st, 201)
        vid, vtok = v1["viewerId"], v1["viewerToken"]

        # Host sees pending viewer
        st, _, hp = self.request_json("POST", "/api/admin/broadcast/studio/poll", payload={"sessionId": sid}, headers=auth)
        self.assertEqual(st, 200)
        self.assertEqual(hp["pendingViewers"], [vid])
        self.assertEqual(hp["viewerCount"], 1)

        # Host posts offer
        offer = {"type": "offer", "sdp": "v=0\r\no=- 1 1 IN IP4 127.0.0.1\r\ns=-\r\n"}
        st, _, _ = self.request_json(
            "POST", "/api/admin/broadcast/studio/offer", payload={"sessionId": sid, "viewerId": vid, "offer": offer}, headers=auth
        )
        self.assertEqual(st, 200)

        # Wrong token cannot read offer or submit answer
        st, _, bad_poll = self.request_json("POST", "/api/broadcast/viewers/poll", payload={"viewerId": vid, "viewerToken": "wrong"})
        self.assertEqual(st, 200)
        self.assertFalse(bad_poll["active"])
        self.assertIsNone(bad_poll["offer"])
        answer = {"type": "answer", "sdp": "v=0\r\no=- 2 2 IN IP4 127.0.0.1\r\ns=-\r\n"}
        st, _, _ = self.request_json("POST", "/api/broadcast/viewers/answer", payload={"viewerId": vid, "viewerToken": "wrong", "answer": answer})
        self.assertEqual(st, 404)

        # Right token gets offer and sends answer
        st, _, vp = self.request_json("POST", "/api/broadcast/viewers/poll", payload={"viewerId": vid, "viewerToken": vtok})
        self.assertEqual(st, 200)
        self.assertEqual(vp["offer"]["type"], "offer")
        st, _, _ = self.request_json("POST", "/api/broadcast/viewers/answer", payload={"viewerId": vid, "viewerToken": vtok, "answer": answer})
        self.assertEqual(st, 200)

        # Host receives answer once
        st, _, hp2 = self.request_json("POST", "/api/admin/broadcast/studio/poll", payload={"sessionId": sid}, headers=auth)
        self.assertIn(vid, hp2["answers"])
        st, _, hp3 = self.request_json("POST", "/api/admin/broadcast/studio/poll", payload={"sessionId": sid}, headers=auth)
        self.assertEqual(hp3["answers"], {})

        # Stop studio -> returns to archive
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/stop", payload={}, headers=auth)
        self.assertEqual(st, 200)
        st, _, status_after = self.request_json("GET", "/api/broadcast/status")
        self.assertFalse(status_after["broadcast"]["studioLive"])
        self.assertEqual(status_after["broadcast"]["status"], "archive")

    def test_studio_start_persists_closed_questions_after_early_stop(self) -> None:
        _, _, login = self.request_json("POST", "/api/admin/login", payload={"password": self.admin_password})
        auth = {"X-Admin-Token": login["token"]}
        future = "2099-03-01T12:00"
        next_future = "2099-05-01T12:00"

        # Publish upcoming scheduled announcement with open questions
        st, _, upd = self.request_json(
            "PATCH",
            "/api/admin/broadcast",
            payload={"status": "scheduled", "title": "Прямая линия по ЖКХ", "scheduledAt": future, "questionsOpen": True},
            headers=auth,
        )
        self.assertEqual(st, 200)
        self.assertTrue(upd["broadcast"]["questionsOpen"])

        # Unauthenticated studio start must not close questions
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/start", payload={})
        self.assertEqual(st, 401)
        st, _, q_before = self.request_json("POST", "/api/broadcast/questions", payload={"question": "Вопрос до начала эфира"})
        self.assertEqual(st, 201)

        # Start studio early -> questions are closed in memory and persisted in SQLite
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/start", payload={}, headers=auth)
        self.assertEqual(st, 200)
        with self.server.db.connect() as conn:
            self.assertEqual(conn.execute("SELECT questions_open FROM broadcast_config WHERE id = 1").fetchone()[0], 0)
        st, _, _ = self.request_json("POST", "/api/broadcast/questions", payload={"question": "Вопрос во время эфира"})
        self.assertEqual(st, 409)

        # Stop studio while scheduled_at is still in the future -> questions stay closed
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/stop", payload={}, headers=auth)
        self.assertEqual(st, 200)
        st, _, after_stop = self.request_json("GET", "/api/broadcast/status")
        self.assertEqual(st, 200)
        self.assertFalse(after_stop["broadcast"]["studioLive"])
        self.assertEqual(after_stop["broadcast"]["status"], "scheduled")
        self.assertFalse(after_stop["broadcast"]["questionsOpen"])
        st, _, cat_after = self.request_json("GET", "/api/catalog")
        self.assertEqual(st, 200)
        self.assertFalse(cat_after["broadcast"]["questionsOpen"])
        st, _, _ = self.request_json("POST", "/api/broadcast/questions", payload={"question": "Вопрос после ранней остановки"})
        self.assertEqual(st, 409)

        # Restarted Database instance still sees closed questions (persisted)
        reopened = Database(self.db_path)
        self.assertFalse(reopened.get_broadcast()["questionsOpen"])
        with self.assertRaises(ConflictError):
            reopened.create_broadcast_question(question="Вопрос после перезапуска")

        # Unrelated metadata PATCH does not re-open questions
        st, _, meta_upd = self.request_json(
            "PATCH", "/api/admin/broadcast", payload={"summary": "Уточнённая повестка"}, headers=auth
        )
        self.assertEqual(st, 200)
        self.assertFalse(meta_upd["broadcast"]["questionsOpen"])

        # Explicit re-opening by editor works for the same upcoming announcement
        st, _, reopen = self.request_json(
            "PATCH", "/api/admin/broadcast", payload={"questionsOpen": True}, headers=auth
        )
        self.assertEqual(st, 200)
        self.assertTrue(reopen["broadcast"]["questionsOpen"])
        st, _, _ = self.request_json("POST", "/api/broadcast/questions", payload={"question": "Вопрос после явного открытия"})
        self.assertEqual(st, 201)

        # Heartbeat TTL expiry (without calling /studio/stop) also keeps questions closed
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/start", payload={}, headers=auth)
        self.assertEqual(st, 200)
        with self.server.signaling._lock:
            self.server.signaling._last_heartbeat -= self.server.signaling.heartbeat_ttl + 1.0
        st, _, after_ttl = self.request_json("GET", "/api/broadcast/status")
        self.assertFalse(after_ttl["broadcast"]["studioLive"])
        self.assertFalse(after_ttl["broadcast"]["questionsOpen"])
        st, _, _ = self.request_json("POST", "/api/broadcast/questions", payload={"question": "Вопрос после истечения TTL"})
        self.assertEqual(st, 409)

        # Starting studio again when already closed is a no-op for audit log
        with self.server.db.connect() as conn:
            audit_before = conn.execute("SELECT COUNT(*) FROM audit_log WHERE entity_type = 'broadcast'").fetchone()[0]
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/start", payload={}, headers=auth)
        self.assertEqual(st, 200)
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/stop", payload={}, headers=auth)
        self.assertEqual(st, 200)
        with self.server.db.connect() as conn:
            audit_after = conn.execute("SELECT COUNT(*) FROM audit_log WHERE entity_type = 'broadcast'").fetchone()[0]
        self.assertEqual(audit_before, audit_after)

        # Expired scheduled row with legacy questions_open=1 does not block studio start
        with self.server.db.connect() as conn:
            conn.execute(
                "UPDATE broadcast_config SET scheduled_at = '2001-01-01T12:00', questions_open = 1 WHERE id = 1"
            )
            conn.commit()
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/start", payload={}, headers=auth)
        self.assertEqual(st, 200)
        with self.server.db.connect() as conn:
            self.assertEqual(conn.execute("SELECT questions_open FROM broadcast_config WHERE id = 1").fetchone()[0], 0)
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/stop", payload={}, headers=auth)
        self.assertEqual(st, 200)

        # Next announcement opens cleanly and earlier question remains intact
        st, _, nxt = self.request_json(
            "PATCH",
            "/api/admin/broadcast",
            payload={"status": "scheduled", "title": "Следующая встреча", "scheduledAt": next_future, "questionsOpen": True},
            headers=auth,
        )
        self.assertEqual(st, 200)
        self.assertTrue(nxt["broadcast"]["questionsOpen"])
        st, _, _ = self.request_json("POST", "/api/broadcast/questions", payload={"question": "Вопрос к следующему анонсу"})
        self.assertEqual(st, 201)
        st, _, content = self.request_json("GET", "/api/admin/content", headers=auth)
        self.assertEqual(st, 200)
        self.assertTrue(any(q["id"] == q_before["id"] for q in content["broadcastQuestions"]))

    def test_guide_photos_seed_and_non_destructive_migration(self) -> None:
        from backend.db import Database, GUIDE_PHOTOS_MIGRATION_ID

        # Fresh DB includes verified photos for all 6 primary guide cards
        st, _, catalog = self.request_json("GET", "/api/catalog")
        self.assertEqual(st, 200)
        by_loc = {g["locality"]: g for g in catalog["guides"] if g["isPrimary"]}
        self.assertEqual(by_loc["Краснолесье"]["photo"], "assets/krasnolesye.jpg")
        self.assertEqual(by_loc["Ясная Поляна"]["photo"], "assets/yasnaya-polyana.jpg")
        self.assertEqual(by_loc["Чистые Пруды"]["photo"], "assets/chistye-prudy.jpg")

        # Existing DB without the new migration: fills only empty photos and never overwrites CMS edits
        with tempfile.TemporaryDirectory() as tmp:
            legacy_path = Path(tmp) / "legacy_guides.db"
            db1 = Database(legacy_path)
            with db1.connect() as conn:
                conn.execute(
                    "DELETE FROM audit_log WHERE entity_type = 'migration' AND entity_id = ?",
                    (GUIDE_PHOTOS_MIGRATION_ID,),
                )
                conn.execute(
                    "UPDATE guides SET photo = '', photo_alt = '' WHERE locality IN ('Краснолесье', 'Чистые Пруды')"
                )
                conn.execute(
                    "UPDATE guides SET photo = 'assets/photo-street.jpg', photo_alt = 'Выбор редактора' WHERE locality = 'Ясная Поляна'"
                )
                conn.commit()

            db2 = Database(legacy_path)
            migrated = {g["locality"]: g for g in db2.get_catalog()["guides"] if g["isPrimary"]}
            self.assertEqual(migrated["Краснолесье"]["photo"], "assets/krasnolesye.jpg")
            self.assertEqual(migrated["Чистые Пруды"]["photo"], "assets/chistye-prudy.jpg")
            self.assertEqual(migrated["Ясная Поляна"]["photo"], "assets/photo-street.jpg")

            # Subsequent intentional removal by editor is preserved on restart
            db2.update_guide(migrated["Краснолесье"]["id"], {"photo": "", "photoAlt": ""})
            db3 = Database(legacy_path)
            after_clear = {g["locality"]: g for g in db3.get_catalog()["guides"] if g["isPrimary"]}
            self.assertEqual(after_clear["Краснолесье"]["photo"], "")

    def test_live_broadcast_comments_lifecycle_and_moderation(self) -> None:
        _, _, login = self.request_json("POST", "/api/admin/login", payload={"password": self.admin_password})
        auth = {"X-Admin-Token": login["token"]}

        # Offline: public GET returns empty list & live=False; public POST rejected with 409
        st, _, data = self.request_json("GET", "/api/broadcast/comments")
        self.assertEqual(st, 200)
        self.assertFalse(data["live"])
        self.assertEqual(data["comments"], [])
        st, _, _ = self.request_json("POST", "/api/broadcast/comments", payload={"body": "Проверка офлайн"})
        self.assertEqual(st, 409)
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/comments", payload={"body": "Ответ офлайн"}, headers=auth)
        self.assertEqual(st, 409)

        # Cross-origin public POST blocked
        st, _, _ = self.request_json(
            "POST",
            "/api/broadcast/comments",
            payload={"body": "Кросс-сайт"},
            headers={"Origin": "https://evil.example"},
        )
        self.assertEqual(st, 403)

        # Start studio broadcast -> live chat opens
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/start", payload={}, headers=auth)
        self.assertEqual(st, 200)

        # Validation: too short / too long / control chars
        st, _, _ = self.request_json("POST", "/api/broadcast/comments", payload={"body": "а"})
        self.assertEqual(st, 400)
        st, _, _ = self.request_json("POST", "/api/broadcast/comments", payload={"body": "x" * 401})
        self.assertEqual(st, 400)
        st, _, _ = self.request_json("POST", "/api/broadcast/comments", payload={"body": "плохо\x07текст"})
        self.assertEqual(st, 400)

        # Public post succeeds, includes cookie/payload
        st, _, created = self.request_json(
            "POST",
            "/api/broadcast/comments",
            payload={"body": "Здравствуйте, когда ремонт дороги в Краснолесье?", "authorName": "Ольга", "locality": "Краснолесье"},
        )
        self.assertEqual(st, 201)
        cid = created["comment"]["id"]
        self.assertFalse(created["comment"]["isStaff"])
        self.assertEqual(created["comment"]["status"], "visible")

        # Staff reply succeeds with isStaff=True
        st, _, reply = self.request_json(
            "POST",
            "/api/admin/broadcast/comments",
            payload={"body": "Добрый вечер! Ответим в прямом эфире через 5 минут."},
            headers=auth,
        )
        self.assertEqual(st, 201)
        rid = reply["comment"]["id"]
        self.assertTrue(reply["comment"]["isStaff"])
        self.assertEqual(reply["comment"]["authorName"], "Администрация")

        # Public GET returns chronological list while live
        st, _, pub = self.request_json("GET", "/api/broadcast/comments")
        self.assertEqual(st, 200)
        self.assertTrue(pub["live"])
        self.assertEqual([c["id"] for c in pub["comments"]], [cid, rid])

        # Hide resident comment -> hidden from public, visible in admin
        st, _, upd = self.request_json(
            "PATCH",
            f"/api/admin/broadcast/comments/{cid}",
            payload={"status": "hidden"},
            headers=auth,
        )
        self.assertEqual(st, 200)
        self.assertEqual(upd["comment"]["status"], "hidden")
        st, _, pub2 = self.request_json("GET", "/api/broadcast/comments")
        self.assertEqual([c["id"] for c in pub2["comments"]], [rid])
        st, _, adm = self.request_json("GET", "/api/admin/broadcast/comments", headers=auth)
        self.assertEqual(st, 200)
        self.assertEqual([c["id"] for c in adm["comments"]], [rid, cid])

        # Delete single comment
        st, _, _ = self.request_json("DELETE", f"/api/admin/broadcast/comments/{cid}", headers=auth)
        self.assertEqual(st, 200)

        # Stop studio -> public GET no longer leaks comments, admin still sees remaining reply
        st, _, _ = self.request_json("POST", "/api/admin/broadcast/studio/stop", payload={}, headers=auth)
        self.assertEqual(st, 200)
        st, _, pub_off = self.request_json("GET", "/api/broadcast/comments")
        self.assertFalse(pub_off["live"])
        self.assertEqual(pub_off["comments"], [])
        st, _, adm_off = self.request_json("GET", "/api/admin/broadcast/comments", headers=auth)
        self.assertEqual(len(adm_off["comments"]), 1)

        # Clear all comments in admin
        st, _, clr = self.request_json("DELETE", "/api/admin/broadcast/comments", headers=auth)
        self.assertEqual(st, 200)
        self.assertEqual(clr["deleted"], 1)
        st, _, adm_empty = self.request_json("GET", "/api/admin/broadcast/comments", headers=auth)
        self.assertEqual(adm_empty["comments"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
