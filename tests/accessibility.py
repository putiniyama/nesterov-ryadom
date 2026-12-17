"""Keyboard, accessible names and reflow in the resident portal. No submissions."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

site = Path(__file__).resolve().parents[1] / "public/index.html"
expect.set_options(timeout=3000)


def fits(page):
    assert page.evaluate("""() => [document.documentElement, ...document.querySelectorAll(
        'dialog[open], .body, .dh, .p-nav-in, .reading-settings, .reading-choice'
    )].every(e => e.scrollWidth <= e.clientWidth + 1)"""), page.viewport_size


def check(page, engine):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.set_default_timeout(3000)
    page.goto(site.as_uri())
    page.evaluate("document.fonts.ready")
    press = page.keyboard.press
    at = page.locator
    tab = "Alt+Tab" if engine == "webkit" else "Tab"
    expect(at("body")).not_to_contain_text("Учебный режим (SQLite)")
    base = page.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
    press(tab)
    expect(at(".jump[href]")).to_be_focused()
    press(tab)
    access = page.get_by_role("button", name="Настроить чтение")
    expect(access).to_be_focused()
    press("Enter")
    expect(page.get_by_role("dialog", name="Доступность")).to_be_visible()
    expect(at("#title")).to_be_focused()
    press(tab)
    press(tab)
    expect(page.get_by_role("radio", name="100%")).to_be_focused()
    for size in (135, 165, 200):
        press("ArrowRight")
        selected = page.get_by_role("radio", name=f"{size}%")
        expect(selected).to_be_focused()
        expect(selected).to_be_checked()
        assert at('[name=scale]:checked').count() == 1
        actual = page.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
        assert abs(actual / base * 100 - size) < 0.1, actual
        fits(page)
    press(tab)
    press("ArrowRight")
    expect(page.get_by_role("radio", name="Чёрный на белом")).to_be_checked()
    press("ArrowRight")
    expect(page.get_by_role("radio", name="Белый на чёрном")).to_be_checked()
    for label in ("Увеличить интервалы", "Скрыть фотографии"):
        press(tab)
        press("Space")
        expect(page.get_by_role("checkbox", name=label)).to_be_checked()
    press("Escape")
    expect(access).to_be_focused()
    fits(page)
    for action in ("docs", "people", "report"):
        press(tab)
        jump = at(f'[data-jump="{action}"]')
        expect(jump).to_be_focused()
        press("Enter")
        expect(at("#title")).to_be_focused()
        if action == "docs":
            page.get_by_label("Номер или тема").fill("1526")
            page.press('dialog [data-go=doc0]', "Enter")
            expect(at('dialog a[href="files/1526-1.pdf"]')).to_be_visible()
        elif action == "people":
            page.get_by_label("Отдел или тема").fill("ЖКХ")
            expect(at("#deptStatus")).to_contain_text("Найдено отделов: 1")
            tel = at('dialog a[href="tel:+74014421122"]')
            expect(tel).to_be_visible()
            press(tab)
            expect(tel).to_be_focused()
            assert "Позвонить" in tel.aria_snapshot()
        else:
            page.get_by_role("textbox", name="Что произошло и где?").fill("У школы.")
        fits(page)
        press("Escape")
        expect(jump).to_be_focused()
    query = page.get_by_role("searchbox", name="Поиск по сайту муниципального округа")
    for text in ("неизвестно999", "Яма на дороге"):
        query.fill(text)
        page.evaluate("scrollBy(0, document.querySelector('#query').getBoundingClientRect().top + 8)")
        press("Enter")
        expect(at("#title")).to_have_attribute("aria-describedby", "term")
        expect(at("#term")).to_contain_text("ничего не найдено" if "999" in text else "найдено 1 совпадение")
        if "999" not in text:
            page.press('[data-go="reportFromSearch"]', "Enter")
            expect(at("#title")).to_have_attribute("aria-describedby", "transferNotice")
            expect(at("#transferNotice")).to_be_in_viewport()
            assert at("#draft").input_value() == "У школы.\n\n" + text
        press("Escape")
        expect(query).to_be_focused()
        expect(query).to_be_in_viewport(ratio=0.99)
    page.reload()
    assert page.evaluate("document.documentElement.matches('.maxText.spaced.noimg.dark')")
    page.evaluate("go('symbols')")
    expect(at("#content")).to_have_attribute("tabindex", "0")
    at("#content").focus()
    press("PageDown")
    page.wait_for_function("panel.scrollTop > 0 || content.scrollTop > 0")
    press("Escape")
    page.evaluate("go('staff')")
    page.select_option("#staffTopic", "arch")
    expect(at("#staffTopic")).to_be_focused()
    expect(at(".staff-picker span")).to_have_text("Архитектура, строительство и газификация")
    fits(page)
    press("Escape")
    page.context.set_offline(True)
    for width, height in ((390, 844), (568, 320), (320, 568)):
        page.set_viewport_size(dict(width=width, height=height))
        at(".p-access-btn").click()
        expect(page.get_by_role("radio", name="200%")).to_be_checked()
        fits(page)
        page.get_by_role("button", name="Готово").click()
        expect(at(".p-access-btn")).to_be_focused()
    page.context.set_offline(False)
    at(".p-access-btn").click()
    page.get_by_role("button", name="Сбросить настройки").click()
    expect(page.get_by_role("radio", name="100%")).to_be_focused()
    expect(at("#readingStatus")).to_contain_text("Настройки сброшены")
    page.reload()
    assert not page.evaluate("document.documentElement.matches('.big,.xl,.maxText,.dark,.contrast,.noimg,.spaced')")
    assert not errors, errors


with sync_playwright() as pw:
    for engine in ("chromium", "webkit"):
        opts = {}
        if engine == "webkit" and os.getenv("WEBKIT_BIN"):
            opts["executable_path"] = os.environ["WEBKIT_BIN"]
        browser = getattr(pw, engine).launch(**opts)
        check(browser.new_page(viewport={"width": 320, "height": 568}), engine)
        browser.close()
        print(engine, "accessibility OK", flush=True)
