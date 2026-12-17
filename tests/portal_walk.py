"""Walk all visible homepage routes, search and locality changes without submitting data."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright


def walk(p, width, engine):
    p.set_default_timeout(4500)
    failures = []
    p.on("pageerror", lambda err: failures.append(str(err)))
    p.goto((Path(__file__).resolve().parents[1] / "public/index.html").as_uri())
    p.evaluate("document.fonts.ready")
    out = os.environ.get("QA_SCREENSHOTS")

    def capture(key):
        if out and width == 390:
            p.wait_for_timeout(200)
            p.screenshot(path=f"{out}/{engine}-{key}.png")

    def check(name):
        assert p.evaluate("""() => [document.documentElement, panel, content].every(
            e => e.scrollWidth <= e.clientWidth + 1)"""), (name, width, engine, "overflow")
        assert not failures, (engine, failures)

    def close():
        p.click("#panel .dh button")
        p.wait_for_function("!panel.open && !document.documentElement.classList.contains('panel-open')")

    capture("home")
    # Contacts use tel: anchors, which we inspect without dialing.
    assert p.locator('.p-hot-card[href^="tel:"]').count() == 4
    links = p.locator("header [data-go]:visible, main [data-go]:visible, main [data-dept]:visible, footer [data-go]:visible")
    count = links.count()
    for idx in range(count):
        item = links.nth(idx)
        label = item.get_attribute("data-go") or item.get_attribute("data-dept")
        item.scroll_into_view_if_needed()
        y = p.evaluate("window.scrollY")
        p.evaluate("""() => {
            window.openJumps = [];
            const rect = document.querySelector('main').getBoundingClientRect();
            const before = scrollY;
            document.addEventListener("click", () => {
                function sample() {
                    if (!panel.open) return;
                    const current = document.querySelector('main').getBoundingClientRect();
                    openJumps.push(Math.max(Math.abs(scrollY-before), Math.abs(current.x-rect.x),
                      Math.abs(current.y-rect.y), Math.abs(current.width-rect.width)));
                    if (openJumps.length < 6) requestAnimationFrame(sample);
                }
                requestAnimationFrame(sample);
            }, {capture:true, once:true});
        }""")
        item.click()
        p.wait_for_selector("dialog[open]")
        assert p.inner_text("#title").strip(), label
        if label == "report":
            offset = p.locator("main").bounding_box()["y"]
            if engine == "webkit" and width < 500:
                p.locator("#content").evaluate("el => el.scrollBy(0,470)")
            else:
                p.mouse.move(100, 240)
                p.mouse.wheel(0, 470)
            p.wait_for_timeout(120)
            assert abs(offset - p.locator("main").bounding_box()["y"]) < 1, "background scrolled"
        p.wait_for_function("openJumps.length >= 2")
        assert p.evaluate("Math.max(...openJumps)") < 2, (engine, width, label, p.evaluate("openJumps"))
        check(label)
        if item.get_attribute("href"):
            assert p.locator('#phones a[href^="tel:"]').count()
            assert not p.locator("#dept").count()
        if label in ("report", "live", "people", "story0"):
            capture(label)
        close()
        assert abs(y - p.evaluate("scrollY")) < 3, (engine, width, label, y, p.evaluate("scrollY"))
    for index in (2, 3, 1, 4, 5):
        chip = p.locator(f'[data-place-chip="{index}"]')
        chip.scroll_into_view_if_needed()
        before = chip.bounding_box()["y"]
        chip.click()
        p.wait_for_timeout(120)
        assert abs(chip.bounding_box()["y"] - before) < 3, (width, index, "jump")
        assert p.locator("#placeGuidePhoto").is_visible()
        assert p.locator("#placeGuidePhoto").evaluate("img=>img.naturalWidth>0")
        check("place")
    p.click("#localActions button")
    assert p.input_value("#reportLocality") == "Чистые Пруды"
    close()
    p.click('.p-pills [data-go="docs"]')
    top = p.locator("#filter").bounding_box()["y"]
    for q in ("1", "15", "152", "1526", "воздуха на территории", "устав"):
        p.fill("#filter", q)
        assert abs(p.locator("#filter").bounding_box()["y"] - top) < 2, (width, q, "filter moved", top, p.locator("#filter").bounding_box()["y"])
        if q.startswith("воздуха"):
            assert p.locator('#docsList a[href="files/1224.pdf#page=1"]').count()
            capture("pdf")
        check(q)
    close()
    for q, filename in [("температуры наружного воздуха", "1224"), ("местного самоуправления", "charter")]:
        p.fill("#query", q)
        p.press("#query", "Enter")
        assert p.locator(f'dialog a[href^="files/{filename}.pdf#page="]').count(), q
        check(q)
        close()
    p.fill("#query", "капремонт")
    capture("quick")
    p.locator('#quickResults [data-doc-num="1408"]').click()
    assert "1408" in p.inner_text("#title")
    close()
    for action in ("news", "docs"):
        p.evaluate("a=>go(a)", action)
        sel = '#docsList button' if action == "docs" else '#content [data-go^="story"]'
        total = p.locator(sel).count()
        assert total >= 11, (action, total)
        for n in range(total):
            p.locator(sel).nth(n).click()
            check((action, n))
            if action == "docs":
                pdf = p.locator('dialog a[href$=".pdf"]').first.get_attribute("href")
                assert (Path(__file__).resolve().parents[1] / "public" / pdf).is_file()
            p.evaluate("a=>go(a)", action)
        close()
    if width == 320:
        p.wait_for_function("!!window.portalPages")
        for query, file, number in [
            ("ул. Колхозная, д. 8", "1408", 2), ("Лесная, д.1", "1408", 2),
            ("Лесная, д. 6", "1408", 2), ("ул. Школьная, д.9", "1408", 2),
            ("ул. Южная, д.2", "1408", 2), ("Ясная Поляна, ул. Школьная, д.4", "1408", 2),
            ("9 248 504,20", "1408", 2), ("4235808,89", "1408", 2),
            ("Благоустройство территории парка", "1495", 3),
            ("Благоустройство сквера с детской", "1495", 4),
            ("Черняховского, д. 8", "1495", 4), ("1 714 270,02", "1495", 4),
            ("при", "charter", 7), ("иным", "charter", 17),
        ]:
            result = p.evaluate("([q,f]) => pageMatches(q).get('files/'+f+'.pdf')?.page", [query,file])
            assert result == number, (engine, query, result)
        p.evaluate("go('docs')")
        p.fill("#filter", "Школьная, д. 9")
        assert p.locator('a[href="files/1408-reading.pdf#page=2"]').count()
        p.press("#filter", "Escape")
        p.wait_for_function("!panel.open")
        p.set_viewport_size(dict(width=320, height=667))
        for mode in ["big xl", "big xl maxText"]:
            p.evaluate("mode=>{document.documentElement.className=mode; sync(); scrollTo(0,0)}", mode)
            p.evaluate("document.fonts.ready")
            split = p.evaluate("""() => {
                const broken = [];
                for (const el of document.querySelectorAll('.p-brand-copy strong, .p-title-row h1')) {
                    const node = el.firstChild;
                    for (const word of node.textContent.matchAll(/[А-ЯЁа-яё]+/g)) {
                        const r = document.createRange();
                        r.setStart(node,word.index);
                        r.setEnd(node,word.index+word[0].length);
                        if (r.getClientRects().length>1) broken.push(word[0]);
                    }
                }
                return broken;
            }""")
            assert not split, (engine, mode, split)
            p.fill("#query", "капремонт")
            p.evaluate("document.querySelector('#query').scrollIntoView({block:'start'})")
            btn = p.locator("#quickResults .all-results").bounding_box()
            area = p.locator("#quickResults").bounding_box()
            assert btn["y"] + btn["height"] <= min(667,area["y"] + area["height"] + 1), (engine, btn, area)
            p.click("#quickResults .all-results")
            check(mode)
            close()
    print(engine, width, count, "homepage links, all PDFs, news, localities and search OK", flush=True)


if __name__ == "__main__":
    with sync_playwright() as pw:
        for engine in ["webkit", "chromium"]:
            opts = {}
            if engine == "webkit" and os.getenv("WEBKIT_BIN"):
                opts["executable_path"] = os.environ["WEBKIT_BIN"]
            browser = getattr(pw, engine).launch(**opts)
            for width in (390, 1440, 320):
                page = browser.new_page(viewport=dict(width=width, height=844), is_mobile=width < 500, has_touch=width < 500)
                walk(page, width, engine)
                page.context.close()
            browser.close()
