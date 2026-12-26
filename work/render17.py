from pathlib import Path
import sys,time
sys.path.insert(0,'deps')
from playwright.sync_api import sync_playwright
views={'63': 'Parterre', '64': 'Flowers', '65': 'Garden', '66': 'Lamp', '67': 'Island', '68': 'Paving', '69': 'Lawn', '70': 'Trees', '71': 'Canopy', '72': 'Path', '73': 'Gutter', '74': 'Avenue'}
with sync_playwright() as w:
 b=w.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader','--disable-background-networking'])
 errors=[]
 for f,d in [('campus17.html','v17shots'),('before17.html','v17before')]:
  Path(d).mkdir(exist_ok=True)
  page=b.new_page(viewport=dict(width=1800,height=1080))
  page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(Path(f).resolve().as_uri(),timeout=95000)
  page.wait_for_selector('#loading',state='detached',timeout=75000)
  page.add_style_tag(content='header,nav,aside,#tools,footer,#pins{visibility:hidden!important}')
  assert page.locator('nav button[data-view]').count()==75
  for k,title in views.items():
   page.locator('nav button[data-view="'+k.rstrip('d')+'"]').evaluate('e=>e.click()')
   if k.endswith('d'):page.locator('#detail').evaluate('e=>e.click()')
   page.wait_for_timeout(1700)
   page.screenshot(path=f'{d}/{title}.jpg',quality=96,timeout=65000)
   print(d,title,flush=True)
   assert not errors,errors
  page.close()
 b.close()
