from pathlib import Path
import sys,time
sys.path.insert(0,'deps')
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(channel='msedge',headless=True,args=['--enable-gpu','--use-angle=d3d11','--enable-unsafe-swiftshader','--disable-background-networking'])
 page=b.new_page(viewport=dict(width=900,height=540))
 errors=[]
 def report(e):
  if e.type in ('error','warning'):
   print(e.type,e.text[:1450],flush=True)
   if e.type=='error':errors.append(e.text)
 page.on('console',report)
 page.on('pageerror',lambda e:print('ERROR',e,flush=True))
 page.goto(Path('campus18.html').resolve().as_uri(),timeout=85000)
 page.wait_for_selector('#loading',state='detached',timeout=65000)
 page.add_style_tag(content='header,nav,aside,#tools,footer,#pins{visibility:hidden!important}')
 for k in sys.argv[1:]:
  start=time.time()
  if k=='ui':page.add_style_tag(content='header,nav,aside,#tools,footer,#pins{visibility:visible!important}')
  elif k.startswith('sun'):page.locator('#sunMenu button').nth(int(k[-1])).evaluate('e=>e.click()')
  else:
   page.locator('nav button[data-view="'+k.rstrip('d')+'"]').evaluate('e=>e.click()')
   if k.endswith('d'):page.locator('#detail').evaluate('e=>e.click()')
  page.wait_for_timeout(1450)
  page.screenshot(path='check18_'+k+'.jpg',quality=93,timeout=65000)
  print('view',k,round(time.time()-start,2),flush=True)
  if errors:break
 b.close()

