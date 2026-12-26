from pathlib import Path
import base64
def text(f):return Path(f).read_text('utf-8-sig')
def url(f):return base64.b64encode(Path(f).read_bytes()).decode()
s=text('page18.html')
def sub(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
sub('</style>',text('walk.css')+'</style>')
sub('<button id="labels"', '''<button id="walk" title="第一人称自由漫游" aria-label="第一人称漫游"><svg width="15" height="16" viewBox="0 0 20 22" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="3" r="1.5" fill="currentColor"/><path d="M3 11l2-4 5-1 4 5h3M10 6l-2 7 4 2 2 5M8 13l-2 4-4 2"/></svg>漫游</button><button class="inWalk" id="backGate">回校门</button><button class="inWalk" id="leaveWalk">退出漫游</button><button id="labels"''')
sub('<script>/*THREE*/',text('walk.html')+'<script>/*THREE*/')
sub('关于这座校园 · V18</h2>','关于这座校园 · V18</h2><p>选择“漫游”从校门或当前区域出发。用 WASD 行走，按住 Shift 加速，拖动画面环顾。手机可用左下摇杆同时滑动视野。点小地图或按 M 切换地点。按 Esc 或点“退出漫游”回到原视角。漫游范围为校园室外，碰撞和地面高度按模型近似。</p>')
sub('const active=!!anim||rotate||fingers.size>0;', 'const moving=walk&&(pressed.size||stick||drag);\n const active=!!anim||rotate||fingers.size>0||!!moving;')
sub('(smallGPU?1650000:4100000)','(moving?(smallGPU?470000:1050000):smallGPU?1650000:4100000)')
sub('function resize(){',text('walk.js')+'\nfunction resize(){')
sub('renderer.setSize(innerWidth,innerHeight);go','renderer.setSize(innerWidth,innerHeight);if(walk){dirty=true;return}go')
sub(' cam.near=d<10?', ''' if(walk){
  x=walk.x;y=walk.h;z=walk.z;t=walk.t;p=walk.p;d=8;
  cam.near=.055;cam.far=1450;cam.fov=cam.aspect<1?74:62;
  cam.position.set(x,y,z);
  cam.lookAt(x-Math.sin(t)*Math.cos(p),y+Math.sin(p),z-Math.cos(t)*Math.cos(p));
  cam.updateProjectionMatrix();cam.updateMatrixWorld();compass()
 }else{
 cam.near=d<10?''')
sub(' document.body.classList.toggle(\'near\'', ' }\n document.body.classList.toggle(\'near\'')
sub('stamp=t;\n if(anim)', 'const elapsed=Math.min(.145,Math.max(0,(t-stamp)/1000));stamp=t;\n if(walk)walkStep(elapsed);\n if(anim)')
sub('e.preventDefault();zoom(Math.exp','e.preventDefault();if(walk)return;zoom(Math.exp')
sub('canvas.onpointerdown=e=>{stop();', '''canvas.onpointerdown=e=>{
 if(walk){if(!drag){canvas.setPointerCapture(e.pointerId);drag={id:e.pointerId,x:e.clientX,y:e.clientY}}return}
 stop();''')
sub('e=>{fingers.delete(e.pointerId);','e=>{if(drag?.id===e.pointerId)drag=null;fingers.delete(e.pointerId);')
sub('canvas.onpointermove=e=>{let','canvas.onpointermove=e=>{if(walk)return look(e);let')
sub('canvas.ondblclick=e=>{let','canvas.ondblclick=e=>{if(walk)return;let')
sub('WALKGRID',url('walkgrid18.gz'));sub('WALKMAP',url('walkmap18.webp'))
Path('page18walk.html').write_text(s,'utf8')
old=text('v17/大悟一中 · 三维校园.html')
def fromold(prefix,suffix):
 return old.split(prefix,1)[1].split(suffix,1)[0]
sub('/*THREE*/',fromold('<script>','</script>'))
import gzip
sub('DATAHERE',base64.b64encode(gzip.compress(Path('campus18.glb').read_bytes(),5)).decode())
sub('PHOTO_ARRAY',fromold('const media=',';\nlet slide='))
sub('WEATHER_DATA','data:image/png;base64,'+url('weather11.png'))
sub('ATLAS_DATA','data:image/webp;base64,'+url('reflections18.webp'))
Path('campus18.html').write_text(s,'utf8')
print('Walk edition',len(s))

