"""Regression checks for the selected layout and its place-dependent material."""
import os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
site = Path(__file__).resolve().parents[1] / "public/index.html"
url = sys.argv[1] if len(sys.argv)>1 else site.as_uri()
with sync_playwright() as pw:
 for name in ['chromium','webkit']:
  cfg={}
  if name=='webkit' and os.getenv('WEBKIT_BIN'): cfg['executable_path']=os.environ['WEBKIT_BIN']
  browser=getattr(pw,name).launch(**cfg)
  page=browser.new_page()
  page.set_default_timeout(4000)
  errors=[]
  page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto(url)
  page.evaluate('document.fonts.ready')
  for width in [320,360,375,390,430,640,641,768,820,860,861,880,937,941,980,1024,1100,1101,1280,1440,1920]:
   page.set_viewport_size(dict(width=width,height=920))
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width,name)
   assert page.evaluate("Array.from(document.querySelectorAll('.p-pills button')).every(b=>b.scrollWidth<=b.clientWidth+1)"), (width,name)
   assert page.evaluate("document.querySelector('.p-nav').scrollWidth<=document.querySelector('.p-nav').clientWidth+1"), (width,name,'navigation')
   rows=page.evaluate("new Set([...document.querySelectorAll('.p-pills button')].map(b=>b.offsetTop)).size")
   assert rows == (1 if width>1100 else 2 if width>640 else 5), (width,rows)
  for width in [937,390]:
   page.set_viewport_size(dict(width=width,height=844))
   expected_photos={
    0:('assets/tokarevka.jpg',768),
    1:('assets/photo-heritage.jpg',1200),
    2:('assets/krasnolesye.jpg',1200),
    3:('assets/yasnaya-polyana.jpg',1200),
    4:('assets/tokarevka.jpg',768),
    5:('assets/chistye-prudy.jpg',1200),
   }
   seen_srcs={}
   for n in [2,3,4,5,1,0]:
    page.locator(f'[data-place-chip="{n}"]').click()
    assert page.locator('#placeGuidePhoto').is_visible()
    assert not page.locator('#guideCaption').is_visible(), (width,name,n)
    exp_src,exp_w=expected_photos[n]
    assert page.locator('#placeGuidePhoto').get_attribute('src')==exp_src, (width,name,n)
    page.wait_for_function('w => document.querySelector("#placeGuidePhoto").naturalWidth === w', arg=exp_w)
    seen_srcs[n]=exp_src
    if n in [0,4]:
     assert 'Токаревк' in page.inner_text('#placeGuideTitle')
     assert '106 метров' not in page.inner_text('#placeGuideText')
   assert len(set(seen_srcs.values()))==5, seen_srcs
   page.click('.p-vert-card')
   page.click('[data-go="guidePlace"]')
   page.click('[data-go="guideLoc4"]')
   assert 'Токаревк' in page.inner_text('dialog')
   assert page.locator('dialog a[href="tel:+74014422686"]').count()==1
   assert page.locator('dialog a[href="https://visit-kaliningrad.ru/entertainment/sights/bridges/zheleznodorozhnyy-most-cherez-reku-krasnuyu/"]').count()==1
   page.click('[data-go="guidePlace"]')
   page.click('[data-go="guideLoc5"]')
   assert 'Литературный музей' in page.inner_text('dialog')
   assert 'запад округа' not in page.inner_text('dialog')
   assert page.locator('dialog a[href="tel:+74014493227"]').count()==1
   assert page.locator('dialog a[href="https://koihm.ru/museums/literary"]').count()==1
   assert page.evaluate('panel.scrollWidth <= panel.clientWidth + 1'), (width, name, 'chistye prudy overflow')
   page.keyboard.press('Escape')
   page.locator('[data-go="live"]:visible').first.click()
   assert '7 августа 2026' not in page.inner_text('dialog')
   assert 'Что проверено' not in page.inner_text('dialog')
   assert 'таймкоды ответов' not in page.inner_text('dialog')
   assert 'Одноклассник' not in page.inner_text('dialog')
   assert page.locator('dialog a[href*="ok.ru"]').count()==0
   assert page.evaluate('panel.scrollWidth <= panel.clientWidth + 1'), (width, name, 'live overflow')
   page.keyboard.press('Escape')
   for k in range(4):
    page.click(f'[data-photo="{k}"]')
    page.wait_for_function('document.querySelector("dialog img").naturalWidth>0')
    page.keyboard.press('Escape')
  assert not errors,errors
  print(name,'OK',flush=True)
  browser.close()
