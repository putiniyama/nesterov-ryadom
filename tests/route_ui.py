"""Compare local inference and CRM suggestions, including the offline portal."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from test_routing import ROOT, fixture, DATASETS
from backend.db import route_report
from backend.routing import predict

draft = "В квартире третий день холодные батареи"
queries = [q for name in DATASETS for _, q in fixture(name)] + [
    draft, "Оформить льготы", "Архивная справка", "ЗАГС", "Согласование перепланировки",
    "Экскурсия по городу", "Как записаться в школу?", "Границы земельного участка",
    "Не горит свет на улице", "Ремонт дороги у школы", "Постановление № 1526",
]
shots = os.getenv("SCREENSHOTS")
with sync_playwright() as pw:
    for engine in ("chromium", "webkit"):
        executable = os.getenv("WEBKIT_BIN") if engine == "webkit" else None
        browser = getattr(pw, engine).launch(executable_path=executable)
        page = browser.new_page()
        page.set_default_timeout(4000)
        requests, errors = [], []
        page.on("request", lambda req: requests.append(req.url) if req.url.startswith("http") else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((ROOT / "public/index.html").as_uri())
        page.evaluate("document.fonts.ready")
        rows = page.evaluate("""qs => qs.map(q => [
          window.NesterovRouter.predict(q), classifyForStaff(q).departmentId
        ])""", queries)
        for q, (prediction, department) in zip(queries, rows):
            assert prediction == predict(q), (q, prediction, predict(q))
            assert department == route_report(q)["department_id"], (q, department, route_report(q))
        for width in (1440, 390, 320):
            page.set_viewport_size({"width": width, "height": 900})
            page.locator('[data-go="report"]:visible').first.click()
            page.fill("#draft", draft)
            hint = page.locator("#draftRouteHint")
            hint.locator("summary").press("Enter")
            assert predict(draft)["example"] in hint.inner_text()
            assert hint.locator("a").get_attribute("href") == "tel:+74014421122"
            assert page.evaluate("document.querySelector('#panel .body').scrollWidth <= document.querySelector('#panel .body').clientWidth + 1")
            if shots and engine == "chromium":
                page.keyboard.press("Tab")
                page.locator("#draft").evaluate("el => el.closest('.body').scrollTop=0")
                page.screenshot(path=str(Path(shots) / f"routing-{width}.png"))
            page.fill("#draft", "Когда придёт автобус?")
            expect(hint.locator("a")).to_have_attribute("href", "tel:+74014422235")
            assert not hint.locator("summary").count()
            page.fill("#draft", "")
            expect(hint).to_be_empty()
            page.keyboard.press("Escape")
        assert not requests and not errors, (requests, errors)
        print(engine, len(queries), "routing checks OK")
        browser.close()
