from pathlib import Path
import json,sys,base64
sys.path.insert(0,'deps')
from playwright.sync_api import sync_playwright
def px(x,z):return ((x-491.2)*.51/.82,(z-659.86)*.51/.82)
def g(x,z):return ((x-360)*.51,(z-773)*.51)
sites=[('05.1',*g(413,764),8.4),('05.2',*g(431,695),8.4),('05.3',*g(445,626),8.4),('07.',*g(316,865),6.4),('10.1',*px(639,409),9.5),('11.2',*px(565,1027),7),('12.1',*px(333,730),1.1),('08 ',*g(387,1025),8),('11.1',*px(311,1019),9),('03.2',*g(121,954),3.8)]
Path('probes18.json').write_text(json.dumps(sites),'utf8')
src=next(Path('v17').glob('*三维校园.html')).read_text('utf8')
import gzip
old=src.split("const data='",1)[1].split("';",1)[0]
src=src.replace(old,base64.b64encode(gzip.compress(Path('campus18.glb').read_bytes(),6)).decode())
src=src[:src.index('const pix=(u,v)=>')]+"""
plane.visible=false;
renderer.setClearColor(0x000000,0);renderer.setPixelRatio(1);renderer.setSize(512,512);
light.position.set(-495,660,365);light.target.position.set(0,0,0);
light.shadow.mapSize.set(2048,2048);
Object.assign(light.shadow.camera,{left:-390,right:390,top:390,bottom:-390});
light.shadow.camera.updateProjectionMatrix();renderer.shadowMap.needsUpdate=true;
cam.aspect=1;cam.fov=90;cam.near=.36;cam.far=1100;cam.updateProjectionMatrix();
const outputAtlas=document.createElement('canvas');outputAtlas.width=4096;outputAtlas.height=2560;
const ctx18=outputAtlas.getContext('2d');
window.captureAt=([prefix,x,z,h],i)=>{
 for(const group of root.children)group.visible=!group.name.startsWith(prefix);
 cam.position.set(x,h,z);
 for(let j=0;j<4;j++){
  const theta=j*Math.PI/2;
  cam.lookAt(x+Math.sin(theta),h,z+Math.cos(theta));
  renderer.render(scene,cam);ctx18.drawImage(canvas,(i%2*4+j)*512,Math.floor(i/2)*512);
 }
};
window.saveAtlas=()=>outputAtlas.toDataURL('image/webp',.91).split(',')[1];
}
init().catch(e=>console.error(e));
</script></body></html>"""
Path('probes18.html').write_text(src,'utf8')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True,args=['--enable-gpu','--use-angle=d3d11','--enable-unsafe-swiftshader','--disable-background-networking'])
 page=b.new_page()
 page.on('console',lambda msg:print(msg.text[:280]))
 page.on('pageerror',lambda msg:print(msg))
 page.goto(Path('probes18.html').resolve().as_uri(),timeout=90000)
 page.wait_for_function('!!window.captureAt',timeout=60000)
 for i,s in enumerate(sites):
  page.evaluate('([s,i])=>captureAt(s,i)',[s,i])
  print(i,s[0],flush=True)
 Path('reflections18.webp').write_bytes(base64.b64decode(page.evaluate('saveAtlas()')))
 b.close()

