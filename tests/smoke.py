"""Run from the repository with python3 tests/smoke.py after installing Playwright."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
public = root / "public"
shots = os.getenv("SCREENSHOTS")
sample = os.getenv("SAMPLE_VIDEO")

variants = [
    ("index", public / "index.html"),
    ("variant-a", public / "variant-a.html"),
    ("variant-b", public / "variant-b.html"),
    ("variant-c", public / "variant-c.html"),
]

if shots:
    Path(shots).mkdir(parents=True, exist_ok=True)


def check_variant(page, engine, name, html_path):
    url = html_path.resolve().as_uri()
    errors, requests = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on(
        "request",
        lambda req: requests.append(req.url) if req.url.startswith("http") else None,
    )

    page.goto(url)
    # Force below-the-fold images to load before validating every source.
    page.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading='eager')")
    page.wait_for_function("Array.from(document.images).every(i => i.complete)")
    assert page.evaluate(
        "Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)"
    ), f"{name}: broken image"
    assert page.locator('img[src*="flag.svg"]').count() >= 1, f"{name}: missing flag"
    assert page.locator('img.crest[src*="municipality.png"], img.crest[src*="crest.jpg"]').count() >= 1, f"{name}: missing crest"

    for width, height in ((1440, 900), (1280, 870), (1024, 870), (820, 870), (390, 844), (320, 844)):
        page.set_viewport_size(dict(width=width, height=height))
        overflow = page.evaluate(
            "document.documentElement.scrollWidth - window.innerWidth"
        )
        assert overflow <= 0, f"{name} ({engine}) overflow {overflow}px at {width}px"
        if shots and engine == "chromium" and (width in (1440, 390) or (name == "index" and width == 1024)):
            page.screenshot(path=f"{shots}/{name}-{width}.png", full_page=True)

    # Test main portal (kzn + mos) department pre-filter & settlement switcher
    if name == "index":
        page.set_viewport_size(dict(width=1440, height=900))
        page.click('[data-place-chip="5"]')
        assert "Чистые Пруды" in page.inner_text("#heroPlaceTitle")
        page.click('[data-place-chip="0"]')
        page.click('[data-dept="земел"]')
        assert "земельных отношений" in page.inner_text("#phones")
        page.keyboard.press("Escape")

    # Test Atlanta-style interactive settlement hero panel on Variant A
    if name == "variant-a":
        page.set_viewport_size(dict(width=1440, height=900))
        page.click('[data-place-chip="5"]')
        assert "Чистые Пруды" in page.inner_text("#heroPlaceTitle")
        page.click('[data-place-chip="0"]')

    # Test interactive Reykjavík-style real-photo banner on Variant B
    if name == "variant-b":
        page.set_viewport_size(dict(width=1440, height=900))
        page.click('[data-city-slide="1"]')
        assert "Пожарное депо" in page.inner_text("#citySlideTitle")
        page.click('[data-city-slide="0"]')
        assert "Школа креативных индустрий" in page.inner_text("#citySlideTitle")

    # Test 390px mobile flows
    page.set_viewport_size(dict(width=390, height=844))

    for keyword in ("1526", "№ 1526", "управляющая компания", "неизвестно1234"):
        page.fill("#query", keyword)
        page.press("#query", "Enter")
        if keyword == "неизвестно1234":
            assert "ничего не найдено" in page.inner_text("#content")
        else:
            page.press("dialog [data-go=doc0]", "Enter")
            assert "1526" in page.inner_text("#title")
            assert page.locator('dialog a[href="tel:+74014421122"]').count() == 1
        page.keyboard.press("Escape")

    page.locator('.act[data-go="people"]').first.click()
    page.fill("#dept", "дороги")
    assert "ЖКХ" in page.inner_text("#phones")
    page.press("#dept", "Tab")
    page.keyboard.press("Escape")

    # Select locality
    if page.locator('[data-place-chip="2"]:visible').count():
        page.locator('[data-place-chip="2"]:visible').first.click()
    else:
        page.locator('.place:visible').first.click()
        page.click('[data-go="loc2"]')
    assert page.inner_text("#locality") == "Краснолесье"

    # Accessibility: big text + high contrast + 32px root at 320px
    page.set_viewport_size(dict(width=320, height=844))
    page.locator('header [data-go="access"]').first.click()
    page.click('[data-go="big"]')
    page.click('[data-go="contrast"]')
    page.keyboard.press("Escape")
    page.evaluate("document.documentElement.style.fontSize='32px'")
    overflow320 = page.evaluate(
        "document.documentElement.scrollWidth - window.innerWidth"
    )
    assert overflow320 <= 0, f"{name} ({engine}) big/32px overflow {overflow320}px at 320px"

    for key in ("people", "visit", "docs", "live", "menu", "report"):
        loc_btn = page.locator(f'button[data-go="{key}"]:visible')
        if loc_btn.count():
            loc_btn.first.click()
            assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), f"{name}:{key}"
            page.keyboard.press("Escape")

    # Reset accessibility before offline & report draft check
    page.evaluate("document.documentElement.style.fontSize=''")
    page.evaluate("document.documentElement.classList.remove('big','contrast')")
    page.evaluate("localStorage.clear()")
    page.set_viewport_size(dict(width=390, height=844))

    page.locator('.act[data-go="report"]').first.click()
    page.click('[data-go="sample"]')
    page.context.set_offline(True)
    page.wait_for_selector("dialog .net:visible")
    assert "Краснолесье" in page.input_value("#draft")
    if sample and engine == "chromium":
        page.set_input_files("#file", sample)
        page.wait_for_function("document.querySelector('video').readyState>=2")
        with page.expect_download() as save:
            page.click('[data-go="save"]')
        assert save.value.path().read_bytes()[:2] == b"\xff\xd8"
        page.click('[data-go="del"]')
        assert not page.locator("video").count()
    page.click('[data-go="clear"]')
    assert not page.input_value("#draft")
    page.context.set_offline(False)
    page.keyboard.press("Escape")

    assert not requests, f"{name} external requests: {requests}"
    assert not errors, f"{name} JS errors: {errors}"
    print(f"  {engine} / {name}: OK", flush=True)


engines = ["chromium"]
if os.getenv("WEBKIT_BIN") or os.getenv("RUN_WEBKIT") == "1":
    engines.append("webkit")

with sync_playwright() as pw:
    for engine in engines:
        options = {}
        if engine == "webkit" and os.getenv("WEBKIT_BIN"):
            options["executable_path"] = os.environ["WEBKIT_BIN"]
        browser = getattr(pw, engine).launch(**options)

        # Check archive hub variants.html
        hub_ctx = browser.new_context(viewport=dict(width=1440, height=900))
        hub_page = hub_ctx.new_page()
        hub_page.set_default_timeout(5000)
        hub_errs, hub_reqs = [], []
        hub_page.on("pageerror", lambda exc: hub_errs.append(str(exc)))
        hub_page.on(
            "request",
            lambda req: hub_reqs.append(req.url) if req.url.startswith("http") else None,
        )
        hub_page.goto((public / "variants.html").resolve().as_uri(), wait_until="networkidle")
        hub_page.frame_locator("#stageFrame").locator("h1").wait_for()
        for w, h in ((1440, 900), (390, 844), (320, 844)):
            hub_page.set_viewport_size(dict(width=w, height=h))
            assert hub_page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            ), f"variants.html overflow at {w}"
        assert not hub_reqs, hub_reqs
        assert not hub_errs, hub_errs
        hub_ctx.close()
        print(f"  {engine} / variants-hub: OK", flush=True)

        for name, html_path in variants:
            ctx = browser.new_context(accept_downloads=True)
            page = ctx.new_page()
            page.set_default_timeout(5000)
            check_variant(page, engine, name, html_path)
            ctx.close()

        browser.close()
