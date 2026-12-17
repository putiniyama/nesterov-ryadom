"""Run python3 tests/content.py [page URL] with Playwright installed."""
from pathlib import Path
import os,sys
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]/'public'
page_url=sys.argv[1] if len(sys.argv)>1 else (base/'index.html').as_uri()
with sync_playwright() as pw:
 for eng in ('chromium','webkit'):
  opts={}
  if eng=='webkit' and os.getenv('WEBKIT_BIN'):opts['executable_path']=os.environ['WEBKIT_BIN']
  browser=getattr(pw,eng).launch(**opts)
  ctx=browser.new_context(accept_downloads=True)
  page=ctx.new_page()
  page.set_default_timeout(6000)
  errors=[]
  page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto(page_url)
  page.evaluate('document.fonts.ready')
  for w in [1440,937,861,390,320]:
   page.set_viewport_size(dict(width=w,height=844))
   page.focus('a.p-brand')
   for _ in range(18):
    page.keyboard.press('Tab')
    if page.evaluate('document.activeElement.id==="query"'):break
   assert page.evaluate('document.activeElement.id==="query"'),(eng,w,'tab')
   assert page.evaluate("""() => {
    const input=document.querySelector('#query'), form=input.form, bar=form.closest('.p-nav-bar'),
    box=form.getBoundingClientRect(),nav=bar.getBoundingClientRect(), h=document.querySelector('h1');
    return getComputedStyle(form).boxShadow.includes('inset') && getComputedStyle(input).outlineStyle==='none' &&
      box.top>=nav.top && box.bottom<=nav.bottom && box.bottom<=h.getBoundingClientRect().top &&
      h.scrollWidth<=h.clientWidth+1;
   }"""), (eng,w,'search bounds')
   page.fill('#query','1526')
   page.keyboard.press('Enter')
   page.click('dialog [data-go="doc0"]')
   page.keyboard.press('Escape')
   assert page.evaluate('document.activeElement.id==="query"'),(eng,w,'return')
  page.focus('[data-place-chip="4"]')
  page.keyboard.press('Alt+Tab' if eng=='webkit' else 'Tab')
  assert page.evaluate('document.activeElement.dataset.placeChip')=='5',page.evaluate('document.activeElement.outerHTML.slice(0,120)')
  page.keyboard.press('Space')
  assert page.text_content('#locality')=='Чистые Пруды'
  assert page.locator('[data-place-chip][aria-pressed=true]').count()==1
  assert page.evaluate('document.activeElement.dataset.placeChip==="5"')
  page.focus('[data-place-chip="0"]')
  page.keyboard.press('Enter')
  assert page.text_content('#locality')=='Все населённые пункты'
  for q,k in [('Родин','head'),('хвойные','story1'),('Кадастр','story3'),('Уварово','story0'),('Темп','doc0'),('герб','symbols')]:
   page.fill('#query',q)
   page.keyboard.press('Enter')
   page.click('dialog [data-go="'+k+'"]')
   if k=='head':assert page.locator('dialog a[href="tel:+74014421235"]').count()==1
   assert page.evaluate('panel.scrollWidth<=panel.clientWidth+1'),(eng,k,'overflow')
   page.keyboard.press('Escape')
  page.locator('.bulletin .p-sec-link').click()
  assert page.locator('dialog [data-go^=story]').count()==11
  page.keyboard.press('Escape')
  ctx.set_offline(page_url.startswith('file:'))
  for n,file in enumerate(['1526-1','1495','1441']):
   page.fill('#query',file[:4])
   page.keyboard.press('Enter')
   page.click('dialog [data-go="doc'+str(n)+'"]')
   pdf=base/'files'/(file+'.pdf')
   if page_url== (base/'index.html').as_uri():
    assert page.locator('dialog .doc-download').evaluate('(a)=>a.href') == pdf.as_uri()
    assert pdf.read_bytes().startswith(b'%PDF')
   else:
    with page.expect_download() as save:
     page.click('dialog a[download]')
    assert save.value.path().read_bytes()==pdf.read_bytes()
   page.keyboard.press('Escape')
  for n, (q, fname) in enumerate([('устав', 'charter'), ('бюджет', 'budget'), ('бланк', 'form')]):
   page.fill('#query', q)
   page.keyboard.press('Enter')
   page.click('dialog [data-go="ref'+str(n)+'"]')
   pdf=base/'files'/(fname+'.pdf')
   if page_url== (base/'index.html').as_uri():
    assert page.locator('dialog .doc-download').evaluate('(a)=>a.href') == pdf.as_uri()
    assert pdf.read_bytes().startswith(b'%PDF')
   else:
    with page.expect_download() as save:
     page.click('dialog a.doc-download[download]')
    assert save.value.path().read_bytes()==pdf.read_bytes()
   page.keyboard.press('Escape')
  ctx.set_offline(False)
  page.locator('.p-reception-card').click()
  if eng=='chromium':
   if os.getenv('SAMPLE_VIDEO'):
    page.set_input_files('#file',os.environ['SAMPLE_VIDEO'])
    page.wait_for_function('document.querySelector("video").readyState>=2')
    page.set_input_files('#file',dict(name='test.bin',mimeType='application/octet-stream',buffer=b'bad'))
    assert page.evaluate('document.querySelector("video").readyState>=2')
   page.set_input_files('#file',dict(name='damaged.mp4',mimeType='video/mp4',buffer=b'bad'))
   page.wait_for_selector('[data-go=save]:disabled')
   assert 'Не удалось прочитать' in page.inner_text('#resultFile')
  page.keyboard.press('Escape')
  assert not errors,errors
  print(eng,'OK',flush=True)
  browser.close()
