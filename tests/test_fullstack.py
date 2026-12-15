"""End-to-end Playwright test for full-stack portal + SQLite CRM + CMS.

Run from the repository:
    python3 tests/test_fullstack.py
Set WEBKIT_BIN=/path/to/pw_run.sh or RUN_WEBKIT=1 to include WebKit.
"""
from pathlib import Path
import os
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

from backend.db import Database
from backend.server import NesterovHTTPServer, SlidingWindowRateLimiter


def run_e2e(page, engine, base_url):
    errors, external_reqs = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on(
        "request",
        lambda req: external_reqs.append(req.url)
        if req.url.startswith("http") and not req.url.startswith(base_url)
        else None,
    )

    # 1. Open resident portal connected to live SQLite backend
    page.set_viewport_size(dict(width=1440, height=900))
    page.goto(base_url + "/", wait_until="networkidle")
    page.wait_for_function("apiReady === true")

    # Submit a textbook resident ticket into SQLite CRM
    page.click('[data-place-chip="2"]')  # Краснолесье
    page.locator('[data-go="report"]:visible').first.click()
    page.fill("#draft", "У остановки в Краснолесье не горит уличный фонарь")
    page.click('dialog [data-go="submitDemoReport"]')
    page.wait_for_selector("#crmResult .info")
    crm_txt = page.inner_text("#crmResult")
    assert "УЧ-2026-" in crm_txt, (engine, crm_txt)
    assert "УЧ-2026-0001" in crm_txt, (engine, "expected duplicate candidate")
    ticket_id = page.input_value("#trackId")
    track_token = page.input_value("#trackToken")
    assert ticket_id.startswith("УЧ-2026-") and len(track_token) >= 8
    page.keyboard.press("Escape")

    # 2. Open /admin CRM & CMS console, log in, process the resident's ticket
    page.goto(base_url + "/admin", wait_until="networkidle")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.fill("#loginPassword", "nesterov2026")
    page.click("#loginSubmitBtn")
    page.wait_for_selector("#workspaceView:not([hidden])")

    # Open newly created ticket, set status -> in_progress + public reply + save
    page.locator(f'#ticketList button:has-text("{ticket_id}")').first.click()
    page.select_option("#editTicketStatus", "in_progress")
    reply_text = "Учебный ответ: бригада проверит фонарь 16 декабря."
    page.fill("#editTicketPublicReply", reply_text)
    page.click("#saveTicketBtn")
    page.wait_for_function(
        "() => (document.getElementById('ticketSaveStatus')?.textContent || '').length > 0"
    )

    # 3. CMS: add a new publication and verify it appears live on the resident homepage
    page.click("#tab-publications")
    page.click("#newPubBtn")
    cms_title = "Тестовое объявление из CMS на 15 декабря"
    page.fill("#pubDate", "15 декабря 2026")
    page.fill("#pubCategory", "Важное")
    page.fill("#pubTitle", cms_title)
    page.fill("#pubSummary", "Проверка живого обновления ленты новостей из SQLite.")
    page.fill("#pubKeywords", "тест cms проверка")
    page.fill("#pubValidUntil", "2027-01-20")
    page.click("#pubSubmitBtn")
    page.wait_for_function(
        "() => (document.getElementById('pubList')?.innerText || '').includes('Тестовое объявление из CMS')"
    )

    # Check mobile 320px overflow on /admin
    page.set_viewport_size(dict(width=320, height=844))
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), (
        engine,
        "admin 320px overflow",
    )

    # 4. Return to resident portal -> verify CMS post + live ticket status lookup
    page.set_viewport_size(dict(width=1440, height=900))
    page.goto(base_url + "/", wait_until="networkidle")
    page.wait_for_function("apiReady === true")
    page.wait_for_function(
        "(t) => document.querySelector('#news')?.innerText.includes(t)",
        arg=cms_title,
    )

    page.locator('[data-go="report"]:visible').first.click()
    page.click('dialog details.source-check summary:has-text("Проверить статус")')
    page.fill("#trackId", ticket_id)
    page.fill("#trackToken", track_token)
    page.click('dialog [data-go="checkTicketStatus"]')
    page.wait_for_selector("#trackResult .info")
    status_txt = page.inner_text("#trackResult")
    assert "В работе" in status_txt, (engine, status_txt)
    assert reply_text in status_txt, (engine, status_txt)
    page.keyboard.press("Escape")

    assert not external_reqs, f"{engine} external requests: {external_reqs}"
    assert not errors, f"{engine} JS errors: {errors}"
    print(f"  {engine} / fullstack: OK", flush=True)


def main():
    engines = ["chromium"]
    if os.getenv("WEBKIT_BIN") or os.getenv("RUN_WEBKIT") == "1":
        engines.append("webkit")

    with sync_playwright() as pw:
        for engine in engines:
            with tempfile.TemporaryDirectory() as td:
                db = Database(Path(td) / "e2e.db")
                srv = NesterovHTTPServer(
                    ("127.0.0.1", 0),
                    db=db,
                    public_dir=root / "public",
                    admin_password="nesterov2026",
                    rate_limiter=SlidingWindowRateLimiter(max_requests=50, window_seconds=60),
                    quiet=True,
                )
                port = srv.server_address[1]
                th = threading.Thread(target=srv.serve_forever, daemon=True)
                th.start()
                try:
                    opts = {}
                    if engine == "webkit" and os.getenv("WEBKIT_BIN"):
                        opts["executable_path"] = os.environ["WEBKIT_BIN"]
                    browser = getattr(pw, engine).launch(**opts)
                    ctx = browser.new_context()
                    page = ctx.new_page()
                    page.set_default_timeout(8000)
                    run_e2e(page, engine, f"http://127.0.0.1:{port}")
                    ctx.close()
                    browser.close()
                finally:
                    srv.shutdown()
                    srv.server_close()


if __name__ == "__main__":
    main()
