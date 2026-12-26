from pathlib import Path
import sys
sys.path.insert(0,'deps')
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(channel='msedge',headless=True,args=['--enable-gpu','--use-angle=d3d11','--enable-unsafe-swiftshader','--disable-background-networking'])
 p=b.new_page(viewport=dict(width=1320,height=870))
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
 p.goto(Path('../01_模型与发布/新旧效果对比.html').resolve().as_uri())
 buttons=p.locator('nav button')
 assert buttons.count()==9
 for i in range(9):
  buttons.nth(i).click()
  p.locator('input').fill(str(4+i*7))
  p.evaluate("Promise.all(Array.from(document.images,im=>im.decode()))")
  assert p.evaluate('Array.from(document.images).every(im=>im.naturalWidth==1800 && im.naturalHeight==1080)')
  if i==2:p.screenshot(path='comparison18.jpg',quality=95)
 print('9 comparison pairs OK',flush=True)
 p.set_viewport_size(dict(width=390,height=844))
 p.goto(next(Path('..').resolve().glob('*三维校园.html')).as_uri(),timeout=80000)
 p.wait_for_selector('#loading',state='detached',timeout=55000)
 p.locator('nav button[data-view="8"]').click();p.wait_for_timeout(1700)
 h=p.locator('header').bounding_box()
 assert h['height']+h['y']<p.locator('aside').bounding_box()['y']
 p.locator('#daylight').click()
 p.locator('#sunMenu button').nth(2).click()
 p.locator('#detail').click()
 p.wait_for_timeout(1600)
 p.screenshot(path='phone18.jpg',quality=93)
 for i in [75,76,77,79,82]:
  p.locator('nav button[data-view="'+str(i)+'"]').click()
  p.wait_for_timeout(1150)
  p.locator('#compare').click()
  p.locator('#comparison img').first.evaluate('el=>el.decode()')
  p.locator('#compare').click()
 print('phone test passed',flush=True)
 assert not errors,errors
 b.close()
