"""Read-only deployment smoke test. Never sends a report or authenticates."""
import hashlib
from pathlib import Path
import os
import sys
import time
from playwright.sync_api import sync_playwright

base = sys.argv[1].rstrip('/')
secure = base.startswith('https://')
local_files = Path(__file__).resolve().parents[1] / 'public' / 'files'


def fetch_retry(page, url, attempts=3, timeout_ms=20000):
    last_err = None
    for i in range(attempts):
        try:
            return page.request.get(url, timeout=timeout_ms)
        except Exception as exc:
            last_err = exc
            if i + 1 < attempts:
                time.sleep(2)
    raise last_err

with sync_playwright() as pw:
    for engine, width in [('chromium', 1440), ('webkit', 390)]:
        options = {}
        if engine == 'webkit' and os.getenv('WEBKIT_BIN'):
            options['executable_path'] = os.environ['WEBKIT_BIN']
        browser = getattr(pw, engine).launch(**options)
        page = browser.new_page(viewport={'width': width, 'height': 850})
        page.set_default_timeout(12000)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        res = page.goto(base + '/', wait_until="load")
        assert res.status == 200 and 'Нестеров' in page.title()
        if secure:
            page.wait_for_function('apiReady === true')
            health = fetch_retry(page, base + '/api/health').json()
            assert health['ok'] and not health['defaultAdminPass']
            catalog = fetch_retry(page, base + '/api/catalog').json()
            assert len(catalog['departments']) == 9
            assert len(catalog['publications']) >= 11
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('.bulletin .p-sec-link').click()
        total = page.locator('dialog [data-go^=story]').count()
        assert total >= 11, total
        page.keyboard.press('Escape')
        for query, action, pdf in (('1526','doc0','1526-1'),('Устав','ref0','charter'),
                                   ('Бюджет','ref1','budget'),('Бланк заявления','ref2','form')):
            page.fill('#query', query)
            page.press('#query','Enter')
            page.locator(f'dialog [data-go="{action}"]').first.click()
            assert page.locator(f'dialog a[href="files/{pdf}.pdf"]').count()
            page.keyboard.press('Escape')
        page.locator('.p-access-btn').click()
        page.get_by_role('radio', name='165%').check()
        page.get_by_role('radio', name='Белый на чёрном').check()
        page.keyboard.press('Escape')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if engine == 'chromium':
            for file in local_files.glob('*.pdf'):
                resp = fetch_retry(page, base + '/files/' + file.name)
                assert resp.ok and hashlib.sha256(resp.body()).digest() == hashlib.sha256(file.read_bytes()).digest(), file
            print('PDF checksums OK')
        if secure:
            assert page.goto(base + '/admin').ok
            page.locator('#loginPassword').wait_for()
            assert not page.locator('#demoPwHint').is_visible()
        assert not errors, errors
        print(engine, width, total, 'stories, search, documents, reading settings OK')
        browser.close()
