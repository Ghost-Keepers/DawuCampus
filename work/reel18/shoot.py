import sys,os,time,base64,math
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path[:0]=['../deps','..']
from playwright.sync_api import sync_playwright
from math import sin,cos,pi
import numpy as np
from sites16 import sites
from sites17 import sites as sites17
sites.update({'bed':sites17['02.2'],'main':(121,954,.18),'square':(184,966,.18),'teach':(413,764,.18),'flag':(631.07,704.45,.535)})
def tr(k,xyz):
 if k is None:return xyz
 u,v,t,_=sites[k] if len(sites[k])==4 else (*sites[k],0)
 x,y,z=xyz
 return [(u-360)*.51+x*cos(t)-z*sin(t),y,(v-773)*.51+x*sin(t)+z*cos(t)]
from sites15 import sites as buildings
sites.update(buildings)
# end second, local basis, light, camera pair, gaze pair, vertical FOV, walking
cuts=[
(5,'main',0,[-71,11,0],[-34,2.1,0],[0,6.6,0],[0,7.1,0],54,69,0),
(9,'main',0,[-5,1.77,0],[4.5,1.77,0],[32,4.1,0],[32,4.3,0],70,70,1),
(14,'main',0,[4,1.76,33],[14.5,1.76,33],[24,3.85,33],[34,4.35,30],79,79,1),
(16,'square',0,[-24,3,-8],[-17,8,4],[0,5,0],[0,5,0],59,65,0),
(18,None,0,[-82,38,102],[-69,29,98],[7,3,121],[6,5,121],55,53,0),
(20,None,1,[-31,5,100],[-14,10,101],[-23,7,57],[-13,6,64],64,65,0),
(23,'12.2',1,[-8,1.4,12],[2,1.86,11],[0,2.6,-7],[0,2.9,-7],49,45,0),
(28,None,1,[-70.9,1.76,40.5],[-67.65,1.76,30],[-65,3.4,20],[-62,3.35,10],74,74,1),
(30,'12.3',1,[-5,1.87,14.8],[1,2.15,14],[0,2.1,0],[0,2.4,0],51,49,0),
(33,'06.2',1,[-.24,2.08,-1],[-.24,2.08,-7.4],[-.22,2,-18],[-.28,2.04,-28],70,70,1),
(36,None,1,[117,76,46],[111,73,23],[37,6,-38],[34,8,-43],66,64,0),
(41,None,1,[12,1.65,-25.7],[22.5,1.65,-23.65],[32,3.95,-21.79],[42.5,4.5,-19.75],78,78,1),
(43,'teach',0,[-12,9.95,5.82],[-7,9.95,5.82],[-6,9.85,5.25],[-1,9.86,5.34],71,70,1),
(46,None,1,[111,26,-95],[99,15,-112],[85,8,-152],[85,10,-152],68,62,0),
(49,'14.7',0,[25,53,72],[21,32,42],[21,0,47],[21,0,26],65,61,0),
(54,None,1,[221,1.65,-133],[230.3,1.65,-127.67],[240,4,-122.1],[249.3,4.4,-116.8],78,78,1),
(57,'13',1,[39,114,-155],[17,132,-130],[0,1,2],[0,1,0],68,71,0),
(59,'13',2,[41,1.87,54],[41,1.95,35],[40,1.7,30],[40,2.6,10],66,63,0),
(62,None,2,[-193,63,104],[-161,72,100],[-126,5,164],[-110,5,169],68,67,0),
(65,'11.2',2,[-4,17,51],[4,10,43],[-1,8,1],[0,8,0],67,68,0),
(70,None,2,[-139,1.76,230.2],[-128,1.76,232.91],[-115,4,235.5],[-104,3.6,237],78,78,1),
(73,None,2,[-98,61,291],[-130,42,283],[-154,5,237],[-161,7,232],68,69,0),
(76,None,2,[-109.4,1.76,63.5],[-102.9,1.76,63.5],[-90,3.8,64],[-83,3.7,64],77,77,1),
(80,None,1,[-207,150,213],[-373,451,590],[-31,4,71],[-62,10,140],55,57,0)]
def shot(i,t):
 end,k,l,a,b,c,d,f,g,walk=cuts[i]
 h=t if walk else .72*t+.28*t*t*(3-2*t)
 if i==0:h=.49*t+.51*t*t
 if i==23:h=1-(1-t)**2.6
 mix=lambda a,b:[x+(y-x)*h for x,y in zip(a,b)]
 eye=tr(k,mix(a,b));aim=tr(k,mix(c,d))
 if i==0:eye[1]=2.1+12.9*(1-h)**2
 if walk:
  phase=(end-cuts[i-1][0])*t*1.93*pi
  drift=.031*sin(phase)
  dx,dz=aim[0]-eye[0],aim[2]-eye[2]
  eye[0]+=drift*dz/math.hypot(dx,dz);eye[2]-=drift*dx/math.hypot(dx,dz)
  eye[1]+=.021*sin(phase*2)
  aim[1]+=.035*sin(phase*2-.48)
 return [99 if i==23 else i,l,eye,aim,f+(g-f)*h,tr(k,c),370 if i==23 else 170 if i in [10,16,18,21] else 90]


def make():
 s=Path('../campus18.html').read_text('utf8')
 s=s[:s.index('const pix=(u,v)=>')].replace('Math.min(devicePixelRatio,innerWidth<800?1.35:1.75)','1').replace('const smallGPU=innerWidth<800||','const smallGPU=').replace('canvas,antialias:true','canvas,powerPreference:"high-performance",antialias:true')
 s=s.replace('uniform mat3 eyeAxes;', 'uniform float planMode;uniform mat3 eyeAxes;').replace('const shared={','const shared={planMode:{value:0},').replace('c+=bg*(1.-sampleCol.a);','''if(planMode>.5){
   vec2 uv=(coord-.5)*vec2(.7,1.);
   bg=mix(vec3(.009,.034,.06),vec3(.137,.257,.3),.86*exp(-11.*dot(uv,uv)));
   bg+=vec3(.023,.039,.051)*smoothstep(.14,.87,coord.y);
  }
  c+=bg*(1.-sampleCol.a);''').replace('float haze=1.-exp','float haze=1.-exp')
 s+="""
const walk=null,fingers=new Map();let anim=null,rotate=false,last=-1;
renderer.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight;
window.capture=([id,day,eye,aim,fov,focus,r])=>{
 if(last!==id){
  setDay(day);shared.planMode.value=+(id===99);plane.visible=id!==99;
  let pt=new V(...focus);pt.y=0;
  light.position.copy(pt).addScaledVector(daylight.sunDir.value,1010);light.target.position.copy(pt);
  let c=light.shadow.camera;Object.assign(c,{left:-r,right:r,top:r,bottom:-r});light.shadow.normalBias=Math.max(.012,r*.55/shadowSize);light.shadow.bias=-Math.max(.000066,r*2.35/shadowSize/1550)*(1+daylight.warm.value*.65);light.shadow.radius=r<125?2.35:1.48;c.updateProjectionMatrix();renderer.shadowMap.needsUpdate=true;last=id;
 }
 cam.position.set(...eye);cam.lookAt(...aim);cam.fov=fov;cam.far=1560;
 const dist=cam.position.distanceTo(new V(...aim));
 cam.near=eye[1]<5?.065:Math.max(.09,dist*.007);cam.updateProjectionMatrix();cam.updateMatrixWorld();
 display(dist);
 return canvas.toDataURL("image/jpeg",.975).split(',')[1]
};
window.ready=true
}
init().catch(console.error)</script></body></html>"""
 Path('camera.html').write_text(s,'utf8')
if __name__=='__main__':
 demo=sys.argv[1]=='test'
 if not Path('camera.html').exists() or 'make' in sys.argv:make()
 width=432 if demo else 1080
 frames=Path('frames');frames.mkdir(exist_ok=True)
 with sync_playwright() as w:
  b=w.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--enable-gpu','--use-angle=d3d11','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
  p=b.new_page(viewport={'width':width,'height':width*16//9})
  p.on('pageerror',lambda e:print(str(e)[:220]))
  p.on('console',lambda e:print(e.text[:280]) if e.type=='error' else None)
  p.goto(Path('camera.html').resolve().as_uri(),timeout=100000);p.wait_for_function('window.ready===true',timeout=65000)
  print(p.evaluate("()=>{const gl=document.querySelector('canvas').getContext('webgl2');return gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}"))
  now=time.time()
  for i,cut in enumerate(cuts):
   if any(a.isdigit() for a in sys.argv[2:]) and str(i) not in sys.argv[2:]:continue
   start=cuts[i-1][0] if i else 0
   count=round((cut[0]-start)*30)
   for j in ([0,count//2,count-1] if demo else range(count)):
    dest=Path('take%d_%d.jpg'%(i,round(2*j/(count-1)))) if demo else frames/('%04d.jpg'%(round(start*30)+j))
    if not demo and dest.is_file() and 'force' not in sys.argv:continue
    dest.write_bytes(base64.b64decode(p.evaluate('v=>capture(v)',shot(i,j/(count-1)))))
   print(i,round(time.time()-now,2),flush=True)
  b.close()

