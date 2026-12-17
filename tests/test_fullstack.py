"""End-to-end Playwright test for full-stack portal + SQLite CRM + CMS.

Run from the repository:
    python3 tests/test_fullstack.py
Set WEBKIT_BIN=/path/to/pw_run.sh or RUN_WEBKIT=1 to include WebKit.
"""
import base64
from pathlib import Path
import re
import os
import struct
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

from backend.db import Database
from backend.server import NesterovHTTPServer, SlidingWindowRateLimiter


def _tiny_png_bytes() -> bytes:
    # Валидный 1x1 RGB PNG (67 байт)
    return base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC"
    )


def _tiny_wav_bytes() -> bytes:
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


def run_e2e(page, engine, base_url):
    errors, external_reqs = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on(
        "request",
        lambda req: external_reqs.append(req.url)
        if req.url.startswith("http") and not req.url.startswith(base_url)
        else None,
    )

    # Public links for the three mobile journeys. Never submit to the official reception.
    page.set_viewport_size(dict(width=390, height=844))
    for section, control in (("docs", "#filter"), ("people", "#dept"), ("report", "#draft")):
        page.goto(base_url + "/?section=" + section, wait_until="networkidle")
        page.wait_for_selector(control)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if section == "docs":
            page.fill(control, "отопление")
            page.click('#docsList [data-go="doc6"]')
            assert page.locator(".doc-download").get_attribute("href") == "files/1224.pdf"
            assert page.locator('dialog a[href="tel:+74014421122"]').is_visible()
            page.click('dialog [data-go="reportFromDoc6"]')
            assert "1224" in page.input_value("#draft")
        elif section == "people":
            page.fill(control, "дороги")
            assert page.locator('dialog a[href="tel:+74014421122"]').is_visible()
        else:
            assert not page.locator('dialog .official-reception, dialog [data-go="staff"]').count()
            assert page.inner_text("#squareBtn") == "Записать видео"
        page.click('dialog [data-go="close"]')
        page.wait_for_function("!location.search")
    page.goto(base_url + "/?document=170", wait_until="networkidle")
    assert page.locator(".doc-download").get_attribute("href") == "files/170.pdf"

    # 1. Open resident portal connected to live SQLite backend
    page.set_viewport_size(dict(width=1440, height=900))
    page.goto(base_url + "/", wait_until="networkidle")
    page.wait_for_function("apiReady === true")
    assert "Учебный режим (SQLite)" not in page.inner_text("body")
    assert "Официальные обращения не отправляются" not in page.inner_text("body")

    # 1a. Check demo auth stub flow (Госуслуги заглушка — без полей пароля)
    page.click('.p-auth-btn[data-go="auth"]')
    assert page.locator('dialog input[type="password"]').count() == 0, "stub must not ask for password"
    page.click('dialog [data-go="authPreviewGu"]')
    assert "заглушка" in page.inner_text("dialog").lower()
    page.click('dialog [data-go="authConfirmGu"]')
    assert "ГУ · заглушка" in page.inner_text("#authTopLabel")
    page.keyboard.press("Escape")

    # Submit a textbook resident ticket with encoded photo (PNG->JPEG, EXIF stripped) + audio (WAV)
    page.click('[data-place-chip="2"]')  # Краснолесье
    page.locator('[data-go="report"]:visible').first.click()
    page.fill("#draft", "У остановки в Краснолесье не горит уличный фонарь")
    page.wait_for_function(
        "() => (document.getElementById('draftRouteHint')?.innerText || '').includes('Уличное освещение')"
    )
    page.set_input_files(
        "#photoFile",
        dict(name="fonar.png", mimeType="image/png", buffer=_tiny_png_bytes()),
    )
    page.wait_for_function(
        "() => (document.getElementById('photoStatus')?.textContent || '').includes('EXIF удалён')"
    )
    page.set_input_files(
        "#audioFile",
        dict(name="golos.wav", mimeType="audio/wav", buffer=_tiny_wav_bytes()),
    )
    page.wait_for_function(
        "() => (document.getElementById('mediaQueue')?.innerText || '').includes('2/3')"
    )
    sample = Path(__file__).parent / "fixtures" / "sample-demo.webm"
    page.set_input_files("#file", str(sample))
    assert "3/3" in page.inner_text("#mediaQueue")
    page.evaluate("""() => Object.defineProperty(navigator, 'geolocation', {configurable:true, value:{
        getCurrentPosition: ok => ok({coords:{latitude:54.63, longitude:22.57, accuracy:11}})
    }})""")
    # No requests go to the tile service during tests. Exercise tap, cancel and manual input.
    def tile(route):
        route.fulfill(status=200, content_type="image/png", body=_tiny_png_bytes())
    page.route("https://tile.openstreetmap.org/**", tile)
    assert not external_reqs
    page.click("#openReportMap")
    page.wait_for_selector("#pointCanvas.leaflet-container")
    page.locator("#pointCanvas").click(position={"x": 180, "y": 120})
    assert page.is_enabled("#pinApply") and page.input_value("#pinLat")
    page.click("#pinApply")
    page.wait_for_selector("#mapPicker", state="detached")
    assert "Метка добавлена" in page.inner_text("#pointStatus")
    page.click("#pointRemove")
    page.click("#locateReport")
    page.click("#locateReport")
    page.wait_for_selector("#pointCanvas.leaflet-container")
    page.fill("#pinLat", "54.7")
    page.click("#pinCancel")
    page.wait_for_selector("#mapPicker", state="detached")
    assert external_reqs and all(u.startswith("https://tile.openstreetmap.org/") for u in external_reqs)
    external_reqs.clear()
    assert "22.57,54.63" in page.get_attribute("#pointMap", "href")
    page.click("#pointRemove")
    assert page.is_hidden("#pointMap")
    page.click("#openReportMap")
    page.wait_for_selector("#pointCanvas.leaflet-container")
    page.fill("#pinLat", "91")
    page.fill("#pinLon", "22,57")
    assert page.is_disabled("#pinApply")
    page.fill("#pinLat", "54,63")
    page.click("#pinApply")
    page.wait_for_selector("#mapPicker", state="detached")
    assert all(u.startswith("https://tile.openstreetmap.org/") for u in external_reqs)
    external_reqs.clear()
    # Потеря связи при первой загрузке видео не должна создать вторую заявку.
    page.route("**/attachments", lambda route: route.abort(), times=1)
    page.click('dialog [data-go="submitDemoReport"]')
    page.wait_for_selector("#crmResult .info")
    partial = page.inner_text("#crmResult")
    assert "Не все вложения" in partial and "sample-demo.webm" in partial, partial
    assert "1/3" in page.inner_text("#mediaQueue")
    page.click('dialog [data-go="submitDemoReport"]')
    page.wait_for_selector("#crmResult .info")
    crm_txt = page.inner_text("#crmResult")
    assert "Открыть в кабинете сотрудника" not in crm_txt
    assert "УЧ-2026-" in crm_txt, (engine, crm_txt)
    assert "УЧ-2026-0001" in crm_txt, (engine, "expected duplicate candidate")
    assert "Прикреплено файлов: 1" in crm_txt, (engine, crm_txt)
    assert re.search(r"УЧ-2026-\d+", crm_txt)[0] == re.search(r"УЧ-2026-\d+", partial)[0]
    assert "Госуслуги (демо-заглушка)" in crm_txt, (engine, crm_txt)
    ticket_id = page.input_value("#trackId")
    track_token = page.input_value("#trackToken")
    assert ticket_id.startswith("УЧ-2026-") and len(track_token) >= 8
    page.keyboard.press("Escape")

    # Separate resident and disposable DB. The preview must not submit anything.
    guest = page.context.browser.new_page(viewport={"width": 390, "height": 844})
    guest.set_default_timeout(6000)
    requests = []
    guest.on("request", lambda req: requests.append(req.url) if req.method == "POST" else None)
    guest.goto(base_url + "/", wait_until="networkidle")
    guest.locator('[data-go="report"]:visible').first.click()
    guest.fill("#draft", "В квартире уже неделю холодные батареи")
    guest.click("#draftRouteHint summary")
    example = guest.evaluate("NesterovRouter.predict(document.querySelector('#draft').value).example")
    assert example in guest.inner_text("#draftRouteHint")
    assert not requests, requests
    with guest.expect_response(base_url + "/api/reports") as created:
        guest.click('[data-go="submitDemoReport"]')
    ticket = created.value.json()
    assert ticket["departmentId"] == 1 and example in ticket["routingReason"]
    guest.click('[data-go="submitDemoReport"]')
    assert "уже принято" in guest.inner_text("#crmResult")
    assert requests == [base_url + "/api/reports"]
    guest.context.close()

    # 2. Open /admin CRM & CMS console, log in, process the resident's ticket
    page.goto(base_url + "/admin", wait_until="networkidle")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.fill("#loginPassword", "nesterov2026")
    page.click("#loginSubmitBtn")
    page.wait_for_selector("#workspaceView:not([hidden])")
    admin_body = page.inner_text("body")
    for jargon in ("SQLite", "(CRM", "(CMS", "python3 backend/server.py", "faster-whisper"):
        assert jargon not in admin_body, (engine, "admin jargon left", jargon)

    # Verify CRM sorting modes & auto-refresh toggle
    page.select_option("#filterSort", "oldest")
    page.wait_for_function(
        "() => (document.querySelector('#ticketList button')?.innerText || '').includes('УЧ-2026-0001')"
    )
    page.select_option("#filterSort", "attachments")
    page.wait_for_function(
        "(tid) => (document.querySelector('#ticketList button')?.innerText || '').includes(tid)",
        arg=ticket_id,
    )
    page.click("#autoRefreshBtn")
    assert page.get_attribute("#autoRefreshBtn", "aria-pressed") == "false"

    # Open newly created ticket, verify attachments + auth stub badge, update status + reply
    ticket_row = page.locator(f'#ticketList button:has-text("{ticket_id}")').first
    row_txt = ticket_row.inner_text()
    assert "Видео" in row_txt and "Аудио" in row_txt and "Геометка" in row_txt, (engine, row_txt)
    ticket_row.click()
    page.wait_for_selector("#detailAttachmentsBox:not([hidden])")
    assert page.locator("#detailAttachments img").count() == 1, engine
    assert page.locator("#detailAttachments audio").count() == 1, engine
    assert page.locator("#detailAttachments .adm-att-card.is-video").count() == 1, engine
    assert "22.57,54.63" in page.get_attribute("#detailPoint", "href")
    video = page.locator("#detailAttachments video")
    assert page.request.get(video.evaluate("v => v.src")).body() == sample.read_bytes()
    assert page.locator('#detailAttachments a[target="_blank"]').count() == 1, engine
    if engine == "chromium":
        page.wait_for_function("document.querySelector('#detailAttachments video').readyState >= 1")
    assert "Госуслуги (демо-заглушка)" in page.inner_text("#detailMeta"), engine
    # Verify 1-click duplicate candidate box and CSV export button
    page.wait_for_selector("#detailDupBox:not([hidden])")
    assert "УЧ-2026-0001" in page.inner_text("#detailDupText"), engine
    assert page.locator("#exportTicketsCsvBtn:visible").count() == 1, engine
    page.select_option("#editTicketStatus", "in_progress")
    reply_text = "Учебный ответ: бригада проверит фонарь 16 декабря."
    page.fill("#editTicketPublicReply", reply_text)
    page.click("#saveTicketBtn")
    page.wait_for_function(
        "() => (document.getElementById('ticketSaveStatus')?.textContent || '').length > 0"
    )

    # The staff member sees the evidence the resident saw.
    page.locator(f'#ticketList button:has-text("{ticket["id"]}")').first.click()
    page.wait_for_function("(e) => document.querySelector('#detailRoutingReason').textContent.includes(e)", arg=example)

    # 3. CMS: add a new publication and verify it appears live on the resident homepage
    page.click("#tab-publications")
    page.click("#newPubBtn")
    cms_title = 'Тестовое объявление <img src=x onerror=window.__xss=1> из CMS'
    page.fill("#pubDate", "15 декабря 2026")
    page.fill("#pubCategory", "Важное")
    page.fill("#pubTitle", cms_title)
    page.fill("#pubSummary", "Проверка живого обновления ленты новостей из SQLite.")
    page.fill("#pubKeywords", "тест cms проверка")
    page.fill("#pubValidUntil", "2027-01-20")
    page.click("#pubSubmitBtn")
    page.wait_for_function(
        "() => (document.getElementById('pubList')?.innerText || '').includes('Тестовое объявление')"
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
        arg="Тестовое объявление",
    )
    # Open full news modal to verify CMS title is safely escaped (no Stored XSS)
    page.locator('[data-go="news"]:visible').first.click()
    assert page.evaluate("window.__xss === undefined"), (engine, "Stored XSS via CMS news modal!")
    page.keyboard.press("Escape")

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

    # 5. Square 1:1 video note ("видеоквадратик") flow: flip, denied fallback, record, submit, admin 1:1 view
    page.set_viewport_size(dict(width=1280, height=900))
    page.locator('[data-go="report"]:visible').first.click()
    page.fill("#draft", "")
    assert "передняя" in page.inner_text("#squareFlipBtn")
    page.click("#squareFlipBtn")
    assert "основная" in page.inner_text("#squareFlipBtn")
    assert page.locator("#squareStage video").count() == 0, engine
    sample_b64 = base64.b64encode(sample.read_bytes()).decode("ascii")
    page.evaluate("""() => {
        Object.defineProperty(navigator, 'mediaDevices', {
            configurable: true,
            value: { getUserMedia: () => Promise.reject(Object.assign(new Error('denied'), { name: 'NotAllowedError' })) }
        });
    }""")
    page.click("#squareBtn")
    page.wait_for_function("() => (document.getElementById('squareStatus')?.textContent || '').includes('Нет доступа к камере')")
    assert page.locator("#squareStage video").count() == 0, engine
    page.evaluate("""(b64) => {
        const bin = atob(b64);
        const bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        const fakeBlob = new Blob([bytes], { type: 'video/webm;codecs=vp8' });
        const c = document.createElement('canvas');
        c.width = 64;
        c.height = 48;
        const ctx = c.getContext('2d');
        if (ctx) { ctx.fillStyle = '#26564c'; ctx.fillRect(0, 0, 64, 48); }
        const fakeStream = typeof c.captureStream === 'function' ? c.captureStream(1) : new MediaStream();
        Object.defineProperty(navigator, 'mediaDevices', {
            configurable: true,
            value: { getUserMedia: () => Promise.resolve(fakeStream) }
        });
        window.MediaRecorder = class FakeMR {
            static isTypeSupported(t) { return t.startsWith('video/webm'); }
            constructor(stream, opts) { this.state = 'inactive'; this.mimeType = (opts && opts.mimeType) || 'video/webm'; }
            start() { this.state = 'recording'; }
            stop() {
                this.state = 'inactive';
                if (this.ondataavailable) this.ondataavailable({ data: fakeBlob });
                if (this.onstop) this.onstop();
            }
        };
    }""", sample_b64)
    page.click("#squareBtn")
    page.wait_for_selector("#squareStage .square-frame")
    page.wait_for_selector('#squareBtn[aria-pressed="true"]')
    page.click("#squareBtn")
    page.wait_for_selector("#preview video.is-square")
    assert page.locator("#squareStage video").count() == 0, engine
    assert "Видео 1:1" in page.inner_text("#mediaQueue"), engine
    assert "1:1 · 1:1" not in page.inner_text("#mediaQueue"), engine
    page.click('dialog [data-go="submitDemoReport"]')
    page.wait_for_selector("#crmResult .info")
    sq_id = page.input_value("#trackId")
    assert sq_id and sq_id != ticket_id, (engine, sq_id)
    assert "Прикреплено файлов: 1" in page.inner_text("#crmResult"), engine

    page.goto(base_url + "/admin", wait_until="networkidle")
    page.wait_for_selector("#workspaceView:not([hidden])")
    sq_row = page.locator(f'#ticketList button:has-text("{sq_id}")').first
    assert "Видео 1:1" in sq_row.inner_text(), (engine, sq_row.inner_text())
    sq_row.click()
    page.wait_for_selector("#detailAttachments .adm-att-card.is-square-video")
    assert "Видео · 1:1" in page.inner_text("#detailAttachments"), engine
    assert "Видеообращение (см. вложение)." in page.inner_text("#detailText"), engine
    sq_vid = page.locator("#detailAttachments .adm-att-card.is-square-video video")
    box = sq_vid.bounding_box()
    assert box and abs(box["width"] - box["height"]) <= 2.5 and 180 <= box["width"] <= 305, (engine, box)
    assert page.request.get(sq_vid.evaluate("v => v.src")).body() == sample.read_bytes()

    # Exercise cancellation and scoped deletion via the in-page confirmation dialog (temporary DB only).
    native_dialogs = []
    page.on("dialog", lambda prompt: (native_dialogs.append(prompt.message), prompt.dismiss()))

    def confirm_modal(accept=True, expect_text=None):
        dlg = page.locator("#confirmDialog[open]")
        dlg.wait_for(state="visible")
        if expect_text:
            assert expect_text in dlg.inner_text(), (engine, expect_text, dlg.inner_text())
        assert page.evaluate("document.activeElement?.id === 'confirmCancelBtn'"), (engine, "cancel should receive initial focus")
        assert page.evaluate("document.getElementById('confirmDialog').scrollWidth <= document.getElementById('confirmDialog').clientWidth + 1"), (engine, "confirmDialog overflow")
        page.click("#confirmOkBtn" if accept else "#confirmCancelBtn")
        page.wait_for_function("!document.getElementById('confirmDialog')?.open")

    original_size = page.viewport_size
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.locator(".adm-detail-head #deleteTicketBtn").is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.click("#deleteTicketBtn")
    confirm_modal(accept=False, expect_text=sq_id)
    assert sq_id in page.inner_text("#detailId")
    page.click("#deleteTicketBtn")
    page.locator("#confirmDialog[open]").wait_for(state="visible")
    page.keyboard.press("Escape")
    page.wait_for_function("!document.getElementById('confirmDialog')?.open")
    assert sq_id in page.inner_text("#detailId")
    page.click("[data-remove-file]")
    confirm_modal(accept=True)
    page.wait_for_selector("#detailAttachments video", state="detached")
    page.click("#deleteTicketBtn")
    confirm_modal(accept=True, expect_text=sq_id)
    sq_row.wait_for(state="detached")
    # The same resident tab still holds both codes. Keep them on network trouble,
    # then check that a real deletion removes only the obsolete row and code.
    resident = page.context.browser.new_page()
    resident.set_default_timeout(7000)
    resident.goto(base_url + "/", wait_until="networkidle")
    saved = page.evaluate("sessionStorage.nestSessionTickets")
    assert sq_id in saved and ticket_id in saved
    resident.evaluate("s => {sessionStorage.nestDemoAuth='gosuslugi_stub';sessionStorage.nestSessionTickets=s}", saved)
    resident.route("**/api/reports/check-history", lambda route: route.abort())
    resident.reload(wait_until="networkidle")
    resident.click('.p-auth-btn[data-go="auth"]')
    resident.wait_for_selector("#sessionTicketsList")
    assert sq_id in resident.inner_text("#sessionTicketsList")
    resident.unroute("**/api/reports/check-history")
    resident.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    resident.wait_for_function("id => !sessionStorage.nestSessionTickets.includes(id)", arg=sq_id, timeout=6000)
    assert sq_id not in resident.inner_text("#sessionTicketsList")
    assert ticket_id in resident.inner_text("#sessionTicketsList")
    resident.click("#sessionTicketsList button")
    assert resident.input_value("#trackId") == ticket_id
    resident.wait_for_selector("#trackResult .info")
    resident.keyboard.press("Escape")
    resident.context.close()
    page.set_viewport_size(original_size)
    page.locator(f'#ticketList button:has-text("{ticket_id}")').first.click()
    page.click('[data-clear-field="publicReply"]')
    confirm_modal(accept=True)
    page.wait_for_function("!document.getElementById('editTicketPublicReply').value")
    page.click('[data-tab="broadcast"]')
    page.wait_for_selector("#recordingArchive:not([hidden])")
    assert "Скрыта" in page.inner_text("#recordingArchive")
    page.click("[data-remove-recording]")
    confirm_modal(accept=True)
    page.wait_for_selector("#recordingArchive", state="hidden")
    assert not native_dialogs, (engine, "unexpected native browser confirm/alert", native_dialogs)

    # Test the public state before, during and after an announcement, on localhost.
    guest = page.context.browser.new_page(viewport={"width": 390, "height": 844})
    guest.goto(base_url + "/", wait_until="networkidle")
    guest.click('.p-pills [data-go="live"]')
    assert not guest.locator("#bqText").count()
    page.select_option("#bcStatus", "scheduled")
    page.fill("#bcTitle", "Видеоконференция по ремонту дорог")
    page.fill("#bcScheduledAt", "2099-10-14T15:30")
    assert page.is_checked("#bcQuestionsOpen")
    with page.expect_response(lambda r: r.url.endswith("/api/admin/broadcast") and r.request.method == "PATCH") as published:
        page.click("#bcSubmitBtn")
    assert published.value.ok, published.value.text()
    guest.evaluate("pollBroadcastStatus()")
    guest.wait_for_selector("#bqText")
    assert "15:30" in guest.inner_text("#eventTime")
    guest.evaluate("Promise.all(document.querySelector('#content').getAnimations().map(a => a.finished))")
    guest.select_option("#bqLocality", "Токаревка")
    guest.fill("#bqAuthor", "Иван")
    for field, note in [("#bqAuthor", "Дороги"), ("#bqText", "Ремонт и освещение улиц")]:
        if field == "#bqText":
            guest.fill(field, "Когда отремонтируют тротуары?")
        guest.evaluate("""selector => {
            const el = document.querySelector(selector);
            el.scrollIntoView({block: 'center'});
            el.focus();
            el.setSelectionRange(2, 2);
        }""", field)
        before = guest.locator(field).bounding_box()["y"]
        page.fill("#bcSummary", note)
        with page.expect_response(lambda r: r.url.endswith("/api/admin/broadcast") and r.request.method == "PATCH") as update:
            page.click("#bcSubmitBtn")
        assert update.value.ok
        guest.evaluate("pollBroadcastStatus()")
        assert note in guest.inner_text(".broadcast-details")
        assert guest.input_value("#bqLocality") == "Токаревка"
        assert guest.input_value("#bqAuthor") == "Иван"
        assert guest.evaluate("s => document.activeElement === document.querySelector(s) && document.activeElement.selectionStart === 2", field)
        after = guest.locator(field).bounding_box()["y"]
        assert abs(after - before) < 3, (engine, field, before, after)
    assert guest.input_value("#bqText") == "Когда отремонтируют тротуары?"
    guest.click("#bqSubmitBtn")
    guest.wait_for_function("document.querySelector('#bqStatus').innerText.includes('Вопрос принят')")

    # Live broadcast comments + moderation + wide desktop live dialog
    page.select_option("#bcStatus", "live")
    page.fill("#bcStreamUrl", "https://example.invalid/live-stream")
    with page.expect_response(lambda r: r.url.endswith("/api/admin/broadcast") and r.request.method == "PATCH") as live_on:
        page.click("#bcSubmitBtn")
    assert live_on.value.ok, live_on.value.text()
    guest.evaluate("pollBroadcastStatus()")
    guest.wait_for_selector("#lcText")
    assert guest.locator("#liveBand").is_visible()
    assert "комментар" in guest.inner_text("#liveActions").lower()
    guest.fill("#lcAuthor", "Ольга")
    guest.fill("#lcText", "Вопрос <b>жирный</b> из эфира")
    with guest.expect_response(lambda r: r.url.endswith("/api/broadcast/comments") and r.request.method == "POST") as c_post:
        guest.click("#lcSubmitBtn")
    assert c_post.value.status == 201, c_post.value.text()
    guest.wait_for_function("document.querySelector('#lcList').innerText.includes('Вопрос <b>жирный</b> из эфира')")
    assert guest.locator("#lcList b").count() == 0, (engine, "XSS in live comments")
    guest.set_viewport_size({"width": 1440, "height": 900})
    live_w = guest.evaluate("Math.round(document.getElementById('panel').getBoundingClientRect().width)")
    assert 1000 <= live_w <= 1200, (engine, "unexpected wide live dialog width", live_w)
    assert guest.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (engine, "wide live dialog overflow")

    # Admin reads, replies as host, hides resident comment, then clears chat via confirm dialog
    page.click("#admLcRefreshBtn")
    page.wait_for_function("document.querySelector('#admLcList').innerText.includes('Вопрос <b>жирный</b> из эфира')")
    page.fill("#admLcText", "Спасибо, ответим в эфире!")
    with page.expect_response(lambda r: r.url.endswith("/api/admin/broadcast/comments") and r.request.method == "POST") as a_post:
        page.click("#admLcSendBtn")
    assert a_post.value.status == 201, a_post.value.text()
    page.wait_for_function("document.querySelector('#admLcList').innerText.includes('Спасибо, ответим в эфире!')")
    page.locator('#admLcList .adm-lc-item:not(.is-staff) [data-lc-action="hidden"]').first.click()
    page.wait_for_function("document.querySelector('#admLcList').innerText.includes('Скрыт')")
    guest.evaluate("fetchLiveComments()")
    guest.wait_for_function("document.querySelector('#lcList').innerText.includes('Спасибо, ответим в эфире!') && !document.querySelector('#lcList').innerText.includes('Вопрос <b>жирный</b>')")
    assert "Ведущий" in guest.inner_text("#lcList")
    page.click("#admLcClearBtn")
    confirm_modal(accept=True, expect_text="Очистить весь чат")
    page.wait_for_function("document.querySelector('#admLcMeta').innerText.includes('Комментариев пока нет')")
    assert not native_dialogs, (engine, "unexpected native browser confirm/alert after live chat", native_dialogs)

    page.select_option("#bcStatus", "hidden")
    with page.expect_response(lambda r: r.url.endswith("/api/admin/broadcast") and r.request.method == "PATCH"):
        page.click("#bcSubmitBtn")
    guest.evaluate("pollBroadcastStatus()")
    assert not guest.locator("#bqText").count()
    assert guest.locator("#announcement").is_hidden()
    guest.context.close()
    assert not external_reqs, f"{engine} external requests: {external_reqs}"
    assert not errors, f"{engine} JS errors: {errors}"
    print(f"  {engine} / fullstack: OK", flush=True)


def run_pagination_check(page, engine: str, base_url: str, db: Database):
    for i in range(22):
        db.create_report(text=f"Учебная заявка для проверки пагинации № {i + 1}", locality="Нестеров")
    with db.connect() as conn:
        for i in range(18):
            conn.execute(
                "INSERT INTO audit_log (actor, entity_type, entity_id, action, details, created_at) "
                "VALUES ('staff', 'ticket', ?, 'update', 'Проверка пагинации аудита', '2026-12-16T12:00:00Z')",
                (f"УЧ-2026-{i + 1:04d}",),
            )
    page.set_viewport_size(dict(width=1280, height=900))
    page.goto(base_url + "/admin", wait_until="networkidle")
    page.wait_for_selector("#workspaceView:not([hidden])")
    # 2 seed + 2 from run_e2e + 22 = 26 tickets -> 3 pages (10, 10, 6)
    page.wait_for_function("() => document.querySelectorAll('#ticketList > li').length === 10")
    assert not page.is_hidden("#ticketPager"), engine
    meta1 = page.inner_text("#ticketListMeta")
    assert "1–10 из 26" in meta1 and "стр. 1/3" in meta1, (engine, meta1)
    page.click('#ticketPager button[data-page="2"]:not(.adm-page-nav)')
    assert "11–20 из 26" in page.inner_text("#ticketListMeta"), engine
    page.click('#ticketPager button[aria-label*="следующая"]')
    assert page.locator("#ticketList > li").count() == 6, engine
    assert "стр. 3/3" in page.inner_text("#ticketListMeta"), engine
    assert page.is_disabled('#ticketPager button[aria-label*="следующая"]'), engine
    # Same-filter refresh keeps page 3
    page.click("#refreshTicketsBtn")
    page.wait_for_function("() => (document.getElementById('globalStatus')?.textContent || '').includes('обновлён')")
    assert "стр. 3/3" in page.inner_text("#ticketListMeta"), engine
    # Changing sort resets to page 1
    page.select_option("#filterSort", "oldest")
    page.wait_for_function("() => (document.getElementById('ticketListMeta')?.textContent || '').includes('стр. 1/3')")
    # Audit log pagination (21 new tickets + prior actions -> > 15 rows)
    page.click("#tab-audit")
    page.wait_for_function("() => document.querySelectorAll('#auditTableBody tr').length === 15")
    assert not page.is_hidden("#auditPager"), engine
    page.click('#auditPager button[data-page="2"]:not(.adm-page-nav)')
    assert "стр. 2/" in page.inner_text("#auditMeta"), engine
    # Mobile 320px overflow check with visible pager
    page.click("#tab-tickets")
    page.set_viewport_size(dict(width=320, height=844))
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), engine
    print(f"  {engine} / pagination: OK", flush=True)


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
                    run_pagination_check(page, engine, f"http://127.0.0.1:{port}", db)
                    ctx.close()
                    browser.close()
                finally:
                    srv.shutdown()
                    srv.server_close()


if __name__ == "__main__":
    main()
