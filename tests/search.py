"""Regression tests for Stage 1 resident problem search and non-destructive draft transfer.

Run from the repository with:
    python3 tests/search.py [page URL]
Set RUN_WEBKIT=1 (or WEBKIT_BIN=/path/to/pw_run.sh) to include WebKit.
"""
from pathlib import Path
import os
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
public = root / "public"
page_url = sys.argv[1] if len(sys.argv) > 1 else (public / "index.html").resolve().as_uri()


def submit_query(page, text):
    page.fill("#query", text)
    page.press("#query", "Enter")
    page.wait_for_selector("dialog[open]")


def check_engine(page, engine):
    errors, requests = [], []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on(
        "request",
        lambda req: requests.append(req.url) if req.url.startswith("http") else None,
    )

    page.goto(page_url)
    page.evaluate("document.fonts.ready")

    for width in (1440, 390, 320):
        page.set_viewport_size(dict(width=width, height=844))

        # Clear draft between viewport passes
        page.evaluate("localStorage.clear()")
        page.locator('[data-go="report"]:visible').first.click()
        page.click('[data-go="clear"]')
        page.keyboard.press("Escape")

        # 1. ЖКХ / управляющая компания (natural language)
        uk_query = (
            "У нас в доме не выбрали управляющую компанию. "
            "Где посмотреть список организаций?"
        )
        submit_query(page, uk_query)
        assert page.locator('dialog [data-go="doc0"]').count() == 1, (engine, width, "doc0 missing")
        assert page.locator('dialog [data-go="doc1"]').count() == 0, (engine, width, "false doc1")
        assert page.locator('dialog [data-go="doc2"]').count() == 0, (engine, width, "false doc2")
        assert page.locator('dialog [data-go^="story"]').count() == 0, (engine, width, "false story")
        assert page.locator('dialog [data-go="visit"]').count() == 0, (engine, width, "false visit")
        assert (
            page.locator('dialog a[href*="admnesterov.ru"]').count() == 0
        ), (engine, width, "unexpected external admnesterov link")
        assert "PDF" in page.inner_text("dialog .search-doc"), (engine, width, "missing PDF meta")
        assert (
            page.locator('dialog a[href="tel:+74014421122"]').count() == 1
        ), (engine, width, "missing gkh phone")
        assert page.locator('dialog a[href^="tel:"]').count() == 1, (engine, width, "extra false tel")
        dialog_text = page.inner_text("#content")
        assert (
            "Если в черновике уже есть текст, запрос добавится в конец."
        ) in dialog_text, (engine, width, "missing plain appeal copy")
        assert "не отправляется" in dialog_text, (engine, width, "missing no-send note")
        assert "до обновления страницы" in dialog_text, (engine, width, "missing reload persistence note")
        assert "без затирания" not in dialog_text, (engine, width, "old jargon still present")
        assert "PDF" in dialog_text and "сверено по" not in dialog_text, (engine, width, "unexpected doc meta")
        details = page.locator("dialog details.source-check")
        assert details.count() == 1 and not details.evaluate("el => el.open")
        page.click("dialog details.source-check summary")
        assert details.evaluate("el => el.open")
        assert "1526" in details.inner_text()
        assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (engine, width, "uk overflow")
        assert page.evaluate("""() => {
            const items = [...document.querySelectorAll('dialog button, dialog a, dialog summary')];
            return items.length > 0 && items.every(el => el.getBoundingClientRect().height >= 48);
        }"""), (engine, width, "touch target height < 48px")

        # Keyboard-activate appeal button and verify transfer into empty draft
        page.press('dialog [data-go="reportFromSearch"]', "Enter")
        assert page.inner_text("#title") == "Подать обращение"
        assert not page.locator('dialog .official-reception, dialog [data-go="staff"]').count()
        assert page.input_value("#draft") == uk_query, (engine, width, "empty draft transfer")
        assert not page.locator("#draft").is_disabled()
        assert "перенесён в черновик" in page.inner_text("#transferNotice")

        # User edits draft manually; this text must NEVER be overwritten later
        existing_text = "Уже введённый текст жителя: г. Нестеров, ул. Советская, д. 10."
        page.fill("#draft", existing_text)
        page.keyboard.press("Escape")
        assert page.evaluate('document.activeElement.id === "query"'), (engine, width, "focus return")

        # 2. Дорожная яма возле дома — NO false document, ONLY Отдел ЖКХ, non-destructive append
        pothole_query = "Большая яма на дороге возле дома"
        submit_query(page, pothole_query)
        assert page.locator("dialog .search-doc").count() == 0, (engine, width, "false doc on pothole")
        assert page.locator('dialog [data-go="doc0"]').count() == 0, (engine, width, "false doc0 on pothole")
        assert page.locator('dialog [data-go="doc1"]').count() == 0, (engine, width, "false doc1 on pothole")
        assert page.locator('dialog [data-go="doc2"]').count() == 0, (engine, width, "false doc2 on pothole")
        assert page.locator('dialog [data-go^="story"]').count() == 0, (engine, width, "false story on pothole")
        assert page.locator('dialog [data-go="visit"]').count() == 0, (engine, width, "false visit on pothole")
        assert "Подходящих постановлений нет" in page.inner_text("#content")
        assert (
            page.locator('dialog a[href="tel:+74014421122"]').count() == 1
        ), (engine, width, "missing gkh phone on pothole")
        assert page.locator('dialog a[href^="tel:"]').count() == 1, (engine, width, "extra false tel on pothole")
        assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (engine, width, "pothole overflow")

        page.click('dialog [data-go="reportFromSearch"]')
        draft_after_append = page.input_value("#draft")
        assert existing_text in draft_after_append, (engine, width, "existing draft overwritten")
        assert pothole_query in draft_after_append, (engine, width, "pothole query not appended")
        assert "сохранён" in page.inner_text("#transferNotice")
        page.keyboard.press("Escape")

        # Repeat same search -> must NOT duplicate query in draft
        submit_query(page, pothole_query)
        page.click('dialog [data-go="reportFromSearch"]')
        draft_after_repeat = page.input_value("#draft")
        assert draft_after_repeat == draft_after_append, (engine, width, "duplicate append")
        assert "уже есть в черновике" in page.inner_text("#transferNotice")
        page.keyboard.press("Escape")

        # Edge-case false-positive checks (topic vs landmark + word forms)
        for tricky_q, expected_tels in (
            ("Яма на дороге возле многоквартирного дома", ["tel:+74014421122"]),
            ("Ремонт дороги у школы", ["tel:+74014421122"]),
            ("Ремонт дороги к школе № 1", ["tel:+74014421122"]),
            ("Яма на дороге возле детского сада", ["tel:+74014421122"]),
            ("Не горит фонарь напротив музея", ["tel:+74014421122"]),
            ("Образование ям на дороге", ["tel:+74014421122"]),
            ("В Краснолесье большая яма на дороге возле дома", ["tel:+74014421122"]),
            ("Дорожная яма", ["tel:+74014421122"]),
            ("Яма на участке дороги", ["tel:+74014421122"]),
            ("ЖКХ, течёт крыша в подъезде", ["tel:+74014421122"]),
            ("Прямая линия с главой", []),
            ("Записать ребёнка в школу", ["tel:+74014422856"]),
        ):
            submit_query(page, tricky_q)
            assert page.locator("dialog .search-doc").count() == 0, (engine, width, tricky_q, "false doc")
            assert page.locator('dialog [data-go="doc0"]').count() == 0, (engine, width, tricky_q, "false doc0")
            assert page.locator('dialog [data-go^="story"]').count() == 0, (engine, width, tricky_q, "false story")
            assert page.locator('dialog [data-go="visit"]').count() == 0, (engine, width, tricky_q, "false visit")
            actual_tels = page.locator('dialog a[href^="tel:"]').evaluate_all(
                "els => els.map(a => a.getAttribute('href'))"
            )
            assert actual_tels == expected_tels, (engine, width, tricky_q, actual_tels)
            assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (engine, width, tricky_q, "overflow")
            page.keyboard.press("Escape")

        # 3. Неизвестный / не относящийся к дорожному хозяйству запрос
        for unknown_q in (
            "неизвестно1234",
            "Где оформить загранпаспорт?",
            "Мне дорого ездить на автобусе",
            "Дорогой проезд в автобусе",
        ):
            submit_query(page, unknown_q)
            assert "ничего не найдено" in page.inner_text("#content"), (engine, width, unknown_q)
            assert page.locator("dialog .search-doc").count() == 0, (engine, width, unknown_q, "false doc")
            assert page.locator('dialog [data-go="doc0"]').count() == 0, (engine, width, unknown_q)
            assert page.locator('dialog a[href^="tel:"]').count() == 0, (engine, width, unknown_q, "false tel")
            assert page.locator('dialog [data-go^="story"]').count() == 0, (engine, width, unknown_q, "false story")
            assert page.locator('dialog [data-go="reportFromSearch"]').count() == 1, (engine, width, unknown_q)
            assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (engine, width, unknown_q, "overflow")
            page.keyboard.press("Escape")

        # Explicit UK / многоквартирный дом management queries still match № 1526 + Отдел ЖКХ
        for uk_pos_q in (
            "управляющая компания",
            "У нас в многоквартирном доме не выбрали управляющую компанию",
        ):
            submit_query(page, uk_pos_q)
            assert page.locator('dialog [data-go="doc0"]').count() == 1, (engine, width, uk_pos_q)
            assert page.locator('dialog a[href*="admnesterov.ru"]').count() == 0, (engine, width, uk_pos_q)
            assert page.locator('dialog a[href="tel:+74014421122"]').count() == 1, (engine, width, uk_pos_q)
            page.keyboard.press("Escape")

        # Confirm appeal transfer from unknown query still preserves existing draft
        submit_query(page, "Где оформить загранпаспорт?")
        page.click('dialog [data-go="reportFromSearch"]')
        draft_unknown = page.input_value("#draft")
        assert existing_text in draft_unknown, (engine, width, "unknown transfer overwrote draft")
        assert "Где оформить загранпаспорт?" in draft_unknown
        page.keyboard.press("Escape")

        # 4. Точный номер 1526 (и № 1526 / №1526) — doc0 with source + Отдел ЖКХ + appeal button
        for num_q in ("1526", "№ 1526", "№1526"):
            submit_query(page, num_q)
            assert page.locator('dialog [data-go="doc0"]').count() == 1, (engine, num_q)
            assert page.locator('dialog [data-go="doc1"]').count() == 0, (engine, num_q)
            assert page.locator('dialog [data-go="doc2"]').count() == 0, (engine, num_q)
            assert (
                page.locator('dialog a[href*="admnesterov.ru"]').count() == 0
            ), (engine, num_q, "unexpected external admnesterov link")
            assert (
                page.locator('dialog a[href="tel:+74014421122"]').count() == 1
            ), (engine, num_q, "linked gkh dept missing")
            assert page.locator('dialog [data-go="reportFromSearch"]').count() == 1, (engine, num_q)
            page.press('dialog [data-go="doc0"]', "Enter")
            assert "1526" in page.inner_text("#title")
            page.keyboard.press("Escape")

        # Empty search offers verified demo queries (data-qfill)
        submit_query(page, "")
        assert page.locator("dialog [data-qfill]").count() == 4, (engine, width, "demo queries missing")
        page.locator("dialog [data-qfill]").first.click()
        assert page.locator('dialog [data-go="doc0"]').count() == 1, (engine, width, "demo qfill failed")
        assert page.locator('dialog a[href="tel:+74014421122"]').count() == 1
        page.keyboard.press("Escape")

        # Legacy museum name still finds guide cleanly
        submit_query(page, "Донелайтис")
        assert page.locator('dialog [data-go="visit"]').count() == 1, (engine, width, "donelaitis guide")
        assert page.locator("dialog .search-doc").count() == 0
        page.keyboard.press("Escape")

        # Exact 1495 / 1441 must show document metadata and NOT invent a department phone
        for doc_num, doc_go in (
            ("1495", "doc1"),
            ("1441", "doc2"),
        ):
            submit_query(page, doc_num)
            assert page.locator(f'dialog [data-go="{doc_go}"]').count() == 1, (engine, doc_num)
            assert (
                page.locator('dialog a[href*="admnesterov.ru"]').count() == 0
            ), (engine, doc_num, "unexpected external admnesterov link")
            assert page.locator('dialog a[href^="tel:"]').count() == 0, (engine, doc_num, "invented dept")
            page.keyboard.press("Escape")

    # 5. 320px + big + contrast + 32px root font size overflow check & XSS safety
    page.set_viewport_size(dict(width=320, height=844))
    page.evaluate(
        "document.documentElement.classList.add('big','contrast');"
        "document.documentElement.style.fontSize='32px';"
    )
    for check_q in (
        "У нас в доме не выбрали управляющую компанию. Где посмотреть список организаций?",
        "Большая яма на дороге возле дома",
        "неизвестно1234",
        "1526",
        "<img src=x onerror=alert(1)>",
    ):
        submit_query(page, check_q)
        if page.locator("dialog details.source-check summary").count():
            page.click("dialog details.source-check summary")
        assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (
            engine,
            "320px/32px overflow",
            check_q,
        )
        page.keyboard.press("Escape")

    page.evaluate(
        "document.documentElement.style.fontSize='';"
        "document.documentElement.classList.remove('big','contrast');"
    )

    # 6. Live landmark trace, contextual PDF draft, about dialog, verified dept addresses & A11Y fixes
    page.set_viewport_size(dict(width=1440, height=900))
    submit_query(page, "Ремонт дороги у школы")
    page.click("dialog details.source-check summary")
    trace_text = page.inner_text("dialog details.source-check")
    assert "у школы" in trace_text, (engine, "missing separated landmark in trace")
    assert "0 сетевых запросов" not in trace_text, (engine, "jargon left in trace")
    # Clicking backdrop to the left of dialog must close it on desktop
    page.mouse.click(20, 300)
    assert page.locator("dialog[open]").count() == 0, (engine, "backdrop left click did not close")

    # Contextual non-destructive draft from Decree 1526 card
    page.locator('[data-go="doc0"]:visible').first.click()
    page.click('dialog [data-go="reportFromDoc0"]')
    doc_draft = page.input_value("#draft")
    assert "1526" in doc_draft, (engine, "doc0 template missing")
    assert "Уже введённый текст жителя" in doc_draft, (engine, "doc0 overwrote existing draft")
    page.keyboard.press("Escape")

    # About / verification dialog in footer with 4 demo queries
    page.click('footer [data-go="about"]')
    assert "Прототип" in page.inner_text("dialog")
    assert page.locator('dialog a[href*="admnesterov.ru"]').count() == 0
    assert "SQLite" not in page.inner_text("dialog")
    assert page.locator("dialog [data-qfill]").count() == 4
    page.locator("dialog [data-qfill]").nth(1).click()
    assert page.locator("dialog .search-doc").count() == 0
    assert page.locator('dialog a[href="tel:+74014421122"]').count() == 1
    page.keyboard.press("Escape")

    # Verified department addresses & hours in directory
    page.locator('[data-go="people"]:visible').first.click()
    dept_text = page.inner_text("#phones")
    for expected_addr in (
        "ул. Октябрьская, 7",
        "ул. Черняховского, 11",
        "ул. Черняховского, 14",
        "каб. 3",
    ):
        assert expected_addr in dept_text, (engine, expected_addr)
    page.keyboard.press("Escape")

    # No phone clipping in .p-hot-grid at 880px & 937px
    for mid_w in (880, 937):
        page.set_viewport_size(dict(width=mid_w, height=900))
        assert page.evaluate("""() => {
            return [...document.querySelectorAll('.p-hot-card')].every(card => {
                const strong = card.querySelector('strong');
                return strong && strong.getBoundingClientRect().right <= card.getBoundingClientRect().right + 1;
            });
        }"""), (engine, mid_w, "hot-grid phone overflow")

    # High-contrast hover on .p-rec-cta must keep white bg & black text (21:1)
    page.set_viewport_size(dict(width=1440, height=900))
    page.evaluate("document.documentElement.classList.add('contrast')")
    page.hover(".p-reception-card")
    cta_colors = page.evaluate("""() => {
        const s = getComputedStyle(document.querySelector('.p-rec-cta'));
        return [s.backgroundColor, s.color];
    }""")
    assert cta_colors == ["rgb(255, 255, 255)", "rgb(0, 0, 0)"], (engine, "contrast hover bug", cta_colors)
    page.evaluate("document.documentElement.classList.remove('contrast')")

    # 7. Expanded A11Y panel (xl + dark + noimg + reset) at 320px
    page.set_viewport_size(dict(width=320, height=844))
    page.locator('[data-go="access"]:visible').first.click()
    page.click('[data-go="xl"]')
    page.click('[data-go="dark"]')
    page.click('[data-go="noimg"]')
    assert page.evaluate(
        "document.documentElement.classList.contains('xl') && "
        "document.documentElement.classList.contains('dark') && "
        "!document.documentElement.classList.contains('contrast') && "
        "document.documentElement.classList.contains('noimg')"
    ), (engine, "expanded a11y flags")
    assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (engine, "a11y panel 320px overflow")
    page.keyboard.press("Escape")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), (engine, "xl+dark 320px overflow")
    assert not page.locator("#placeGuidePhoto").is_visible(), (engine, "noimg did not hide decorative photo")
    assert page.evaluate("getComputedStyle(document.body).backgroundColor === 'rgb(0, 0, 0)'"), (engine, "dark mode bg")
    page.locator('[data-go="access"]:visible').first.click()
    page.click('[data-go="resetAccess"]')
    assert page.evaluate(
        "!document.documentElement.classList.contains('big') && "
        "!document.documentElement.classList.contains('xl') && "
        "!document.documentElement.classList.contains('dark') && "
        "!document.documentElement.classList.contains('noimg')"
    ), (engine, "resetAccess failed")
    page.keyboard.press("Escape")

    # 8. Interactive textbook Staff Demo (Scenario #2) at 320px
    page.locator('[data-go="report"]:visible').first.click()
    page.click('[data-go="clear"]')
    assert not page.locator('dialog [data-go="staff"]').count()
    page.keyboard.press("Escape")
    page.click('footer [data-go="about"]')
    page.click('dialog [data-go="staff"]')
    assert "Краснолесье" in page.inner_text("dialog")
    assert "автоматически не анализируется" in page.inner_text("dialog")
    assert page.locator('dialog a[href="tel:+74014421122"]').count() == 1
    assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (engine, "staff 320px overflow")
    page.select_option("#staffTopic", "land")
    assert page.locator('dialog a[href="tel:+74014422898"]').count() == 1
    page.click('dialog [data-go="staffLink"]')
    assert page.locator('dialog [data-go="staffLink"]').get_attribute("aria-pressed") == "true"
    assert page.locator("dialog .staff-log li").count() >= 3
    page.click('dialog [data-go="staffSplit"]')
    assert page.locator('dialog [data-go="staffSplit"]').get_attribute("aria-pressed") == "true"
    assert page.locator("dialog .staff-log li").count() >= 4
    page.keyboard.press("Escape")

    # 9. Expanded 53-settlement picker (Уварово), validity deadline on story0, Nesterov text walk & HTML5 button phrasing
    assert page.evaluate("""() => {
        return ![...document.querySelectorAll('button')].some(
            b => b.querySelector('div, h1, h2, h3, h4, p')
        );
    }"""), (engine, "block element inside <button>")
    page.locator('[data-go="place"]:visible').first.click()
    page.fill("#placeFilter", "Уварово")
    assert "Найдено населённых пунктов: 1" in page.inner_text("#placeStatus")
    page.locator('#placeList button[data-go^="xloc"]').first.click()
    assert page.text_content("#locality") == "Уварово"
    assert page.locator("[data-locality]:visible").first.inner_text() == "Уварово"
    assert "Чистопрудненский" in page.inner_text("#heroPlaceTitle")
    assert page.locator("#placeGuidePhoto").is_visible()
    assert "Нестерова" in page.inner_text("#guideCaption")
    page.click(".p-vert-card")
    assert "Чистопрудненский" in page.inner_text("dialog")
    assert page.locator('dialog [data-go="story0"]').count() == 1
    page.click('dialog [data-go="story0"]')
    assert "12 января 2027" in page.inner_text("dialog")
    page.keyboard.press("Escape")

    # Reset back to Весь округ & verify Nesterov text walk (bonus from PLAN.md)
    page.click('[data-place-chip="1"]')
    page.click(".p-vert-card")
    page.click('dialog [data-go="walk"]')
    walk_txt = page.inner_text("dialog")
    assert "Железнодорожная станция Нестеров" in walk_txt
    assert "не проверялись" in walk_txt
    assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (engine, "walk 320px overflow")
    page.keyboard.press("Escape")
    page.click('[data-place-chip="0"]')

    # 10. Reference documents group ("Устав, бюджет и бланки"), 5 new publications, display-date order & clean copy
    assert page.locator('footer a[href*="variants"]').count() == 0, (engine, "variants link left in footer")
    assert "Прототип" in page.inner_text("footer")
    page.locator('[data-go="docs"]:visible').first.click()
    docs_txt = page.inner_text("#content")
    assert "Постановления" in docs_txt and "Устав, бюджет и бланки" in docs_txt
    assert page.locator('dialog [data-go^="doc"]').count() == 9
    assert page.locator('dialog [data-go^="ref"]').count() == 3
    for fq, expected_go in (("устав", "ref0"), ("бюджет", "ref1"), ("бланк", "ref2"), ("1526", "doc0"),
                             ("финансы", "doc3"), ("капремонт", "doc4"), ("волонтёры", "doc5"),
                             ("отопление", "doc6"), ("питание", "doc7"), ("ОВЗ", "doc8")):
        page.fill("#filter", fq)
        assert page.locator(f'dialog [data-go="{expected_go}"]').count() == 1, (engine, "docs filter", fq)
    page.fill("#filter", "")
    assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (engine, "docs 320px overflow")
    page.keyboard.press("Escape")

    for sq, expected_go, forbidden in (
        ("устав", "ref0", "последняя редакция"),
        ("бюджет", "ref1", "приём предложений открыт"),
        ("бланк аукциона", "ref2", ""),
        ("Вознесенское", "story6", ""),
        ("39:08:010003:247", "story7", ""),
        ("55947", "story8", ""),
        ("Эффективные финансы", "story9", ""),
        ("публичные слушания", "story10", "приём предложений открыт"),
    ):
        submit_query(page, sq)
        assert page.locator(f'dialog [data-go="{expected_go}"]').count() == 1, (engine, "main search", sq)
        page.click(f'dialog [data-go="{expected_go}"]')
        txt = page.inner_text("dialog").lower()
        if forbidden:
            assert forbidden not in txt, (engine, sq, forbidden)
        if expected_go == "story6":
            assert page.locator('dialog [data-go="ref2"]').count() == 1, (engine, "56157 missing form link")
        if expected_go == "story8":
            assert page.locator('dialog [data-go="doc1"]').count() == 1, (engine, "55947 missing doc1 link")
        if expected_go == "ref2":
            assert page.locator('dialog [data-go="story6"]').count() == 1, (engine, "form missing 56157 link")
            assert page.locator('dialog a[href="tel:+74014422898"]').count() == 1, (engine, "form missing land dept")
        assert page.evaluate("panel.scrollWidth <= panel.clientWidth + 1"), (engine, expected_go, "overflow")
        page.keyboard.press("Escape")

    # News modal sorted by display date descending while preserving canonical story0..story10 indices
    page.locator('[data-go="news"]:visible').first.click()
    story_order = page.locator('dialog [data-go^="story"]').evaluate_all(
        "els => els.map(b => b.dataset.go)"
    )
    assert story_order == [
        "story0", "story1", "story2", "story6", "story7",
        "story3", "story4", "story5", "story9", "story8", "story10",
    ], (engine, "news display order", story_order)
    page.keyboard.press("Escape")

    # 11. Parity between main search (#query) and catalog (#filter) + order invariance
    # Bindings must depend on decree number, never on array index (even after docs.reverse()).
    parity_cases = (
        ("капремонт", "1408", "files/1408.pdf", "tel:+74014421122"),
        ("отопление", "1224", "files/1224.pdf", "tel:+74014421122"),
        ("питание", "1003", "files/1003.pdf", "tel:+74014422856"),
        ("ОВЗ", "170", "files/170.pdf", "tel:+74014422856"),
        ("№ 1526", "1526", "files/1526-1.pdf", "tel:+74014421122"),
    )
    all_doc_nums = ("1526", "1495", "1441", "1493", "1408", "1407", "1224", "1003", "170")

    def check_parity_and_links(order_label):
        for q_text, expected_num, expected_pdf, expected_tel in parity_cases:
            # Main search (#query)
            submit_query(page, q_text)
            main_nums = page.locator("dialog .search-doc [data-doc-num]").evaluate_all(
                "els => els.map(el => el.dataset.docNum)"
            )
            assert main_nums == [expected_num], (engine, order_label, "main search", q_text, main_nums)
            assert page.locator(f'dialog a[href="{expected_tel}"]').count() == 1, (
                engine, order_label, "main search tel", q_text
            )
            if expected_num == "1526":
                assert page.locator('dialog [data-go^="story"]').count() == 0, (
                    engine, order_label, "1526 leaked duplicate story"
                )
            page.keyboard.press("Escape")

            # Documents catalog (#filter) must return the exact same decree
            page.locator('[data-go="docs"]:visible').first.click()
            page.fill("#filter", q_text)
            cat_nums = page.locator("#docsList [data-doc-num]").evaluate_all(
                "els => els.map(el => el.dataset.docNum)"
            )
            assert cat_nums == [expected_num], (engine, order_label, "catalog filter", q_text, cat_nums)

            # Open decree card, check title, PDF href, department tel, and draft decree number
            page.click(f'#docsList [data-doc-num="{expected_num}"]')
            assert page.inner_text("#title") == f"Постановление № {expected_num}", (
                engine, order_label, "doc title", q_text
            )
            assert page.locator(".doc-download").get_attribute("href") == expected_pdf, (
                engine, order_label, "doc pdf", q_text
            )
            assert page.locator(f'dialog a[href="{expected_tel}"]').count() == 1, (
                engine, order_label, "doc card tel", q_text
            )

            # Reset draft cleanly and verify reportFromDoc transfers only the exact decree number
            page.evaluate("draft = ''; lastSubmitSig = ''; lastSubmitKey = '';")
            page.click(f'dialog [data-go^="reportFromDoc"][data-doc-num="{expected_num}"]')
            draft_val = page.input_value("#draft")
            assert f"№ {expected_num}" in draft_val, (
                engine, order_label, "draft decree number", q_text
            )
            for other_num in all_doc_nums:
                if other_num != expected_num:
                    assert f"№ {other_num}" not in draft_val, (
                        engine, order_label, "unexpected other decree in draft", q_text, other_num
                    )
            page.keyboard.press("Escape")

        # Direct lookup by number stays intact for remaining linked & unlinked decrees
        for num, expected_tel in (
            ("1493", "tel:+74014422235"),
            ("1407", "tel:+74014422686"),
            ("1495", None),
            ("1441", None),
        ):
            page.evaluate(f"go('doc:{num}')")
            assert page.inner_text("#title") == f"Постановление № {num}", (engine, order_label, f"doc:{num}")
            if expected_tel:
                assert page.locator(f'dialog a[href="{expected_tel}"]').count() == 1, (
                    engine, order_label, f"doc:{num} tel"
                )
            else:
                assert page.locator('dialog a[href^="tel:"]').count() == 0, (
                    engine, order_label, f"doc:{num} unexpectedly got dept tel"
                )
            page.keyboard.press("Escape")

        # Story 55947 still opens № 1495 regardless of docs array order
        page.evaluate("go('story8')")
        page.click('dialog [data-doc-num="1495"]')
        assert page.inner_text("#title") == "Постановление № 1495", (engine, order_label, "story8 -> 1495")
        page.keyboard.press("Escape")

    check_parity_and_links("default")

    # Reverse docs array and verify parity, department tel, catalog, and story link stay accurate
    page.evaluate("docs.reverse()")
    check_parity_and_links("reversed")

    # Even if docs is reversed while a decree card is already open, reportFromDoc keeps the card's decree number
    page.evaluate("go('doc:1224'); docs.reverse(); draft = '';")
    page.click('dialog [data-go^="reportFromDoc"][data-doc-num="1224"]')
    assert "№ 1224" in page.input_value("#draft"), (engine, "mid-dialog reorder draft mismatch")
    page.keyboard.press("Escape")

    # Verify deep-link parsing (?document=1224) when docs order is reversed
    page.evaluate("docs.reverse()")
    page.evaluate("""() => {
        try {
            const u = new URL(location.href);
            u.searchParams.set('document', '1224');
            history.replaceState(history.state, '', u.href);
            openPublicSection();
            window.__deepLinkOk = (document.getElementById('title').textContent === 'Постановление № 1224');
        } catch (err) {
            window.__deepLinkOk = 'skip:' + err.name;
        }
    }""")
    deep_ok = page.evaluate("window.__deepLinkOk")
    assert deep_ok is True, (engine, "reversed deep link", deep_ok)
    assert page.locator('dialog a[href="tel:+74014421122"]').count() == 1, (engine, "deep link tel")
    page.keyboard.press("Escape")
    # Restore original docs order
    page.evaluate("docs.reverse()")

    assert not requests, f"{engine} external requests: {requests}"
    assert not errors, f"{engine} JS errors: {errors}"
    print(f"  {engine} / search: OK", flush=True)


engines = ["chromium"]
if os.getenv("WEBKIT_BIN") or os.getenv("RUN_WEBKIT") == "1":
    engines.append("webkit")

with sync_playwright() as pw:
    for engine in engines:
        opts = {}
        if engine == "webkit" and os.getenv("WEBKIT_BIN"):
            opts["executable_path"] = os.environ["WEBKIT_BIN"]
        browser = getattr(pw, engine).launch(**opts)
        ctx = browser.new_context()
        page = ctx.new_page()
        page.set_default_timeout(6000)
        check_engine(page, engine)
        ctx.close()
        browser.close()
