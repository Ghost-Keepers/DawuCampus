from pathlib import Path
import sys,math
sys.path.insert(0,'deps')
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1] if len(sys.argv)>1 else 'campus18.html').resolve()
errors=[]
def ready(p):
 p.on('pageerror',lambda e:(print(e),errors.append(str(e))))
 p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
 p.goto(path.as_uri(),timeout=90000)
 p.wait_for_selector('#loading',state='detached',timeout=55000)
 p.evaluate('''()=>{
  const proto=THREE.PerspectiveCamera.prototype,old=proto.updateMatrixWorld;
  proto.updateMatrixWorld=function(...args){const out=old.apply(this,args);if(this.far>1000)window.pose=[...this.position.toArray(),...this.quaternion.toArray(),this.fov];return out}
 }''')
def shot(name,delay=450):
 p.wait_for_timeout(delay)
 p.screenshot(path='roam18_'+name+'.jpg',quality=91)
 print(name,pose())
def pose():return p.evaluate('window.pose')
def click(id):p.locator('#'+id).click(timeout=6000)
with sync_playwright() as w:
 b=w.chromium.launch(channel='msedge',headless=True,args=['--enable-gpu','--use-angle=d3d11','--enable-unsafe-swiftshader','--disable-background-networking'])
 p=b.new_page(viewport=dict(width=1260,height=785))
 ready(p)
 assert p.locator('nav button[data-view]').count()==83
 p.mouse.wheel(0,-100);shot("top")
 orig=pose()
 click('walk');shot("gate",800)
 assert pose()[7]==62
 p.keyboard.down('Shift');p.keyboard.down('w')
 p.wait_for_function('pose[0]>-119',timeout=28000)
 p.keyboard.up('w');p.keyboard.up('Shift');shot('through')
 p.keyboard.down('Shift');p.keyboard.down('w')
 p.wait_for_function('pose[0]>-97.5',timeout=26000)
 p.wait_for_timeout(1400)
 p.keyboard.up('w');p.keyboard.up('Shift');shot('stop')
 assert -98<pose()[0]<-95
 p.keyboard.press('m');shot('map')
 p.locator('#plan button').get_by_text('篮球场',exact=True).click();shot('court')
 assert pose()[0]>110 and pose()[2]<-95
 prev=pose()
 p.mouse.move(560,390);p.mouse.down();p.mouse.move(774,332,steps=5);p.mouse.up()
 p.wait_for_timeout(390);assert pose()[3:7]!=prev[3:7]
 p.keyboard.down('d');p.wait_for_timeout(1000);p.keyboard.up('d');p.wait_for_timeout(280);assert pose()[:3]!=prev[:3]
 click('radar');p.keyboard.press('Escape')
 assert not p.locator('#campusMap').is_visible() and p.locator('#leaveWalk').is_visible()
 click('backGate');p.wait_for_timeout(300);assert pose()[0]<-145
 p.keyboard.press('Escape');shot('exit')
 assert orig==pose(),(orig,pose())
 p.locator('nav button[data-view="4"]').click();p.wait_for_timeout(1300);click('walk');shot('track')
 click('daylight');p.locator('#sunMenu button').nth(2).click();shot('sun')
 click('leaveWalk')
 assert not errors,errors
 print('Desktop passed')
 b.close()
