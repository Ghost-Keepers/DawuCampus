// Ground coordinates match the outdoor meshes. Zero denotes a blocked cell.
const ground=new Uint8Array(await new Response(new Blob([Uint8Array.from(atob('WALKGRID'),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
const walkMap=$('#campusMap'),pad=$('#pad'),pressed=new Set();
let walk=null,stick=null,drag=null,settle=0;
const locations=[
 // name, on-map marker, outdoor start, look target, vertical angle
 ['校门',-171,103,-147.47,87.655,-121.89,92.31,.161],
 ['广场',-77,110,-111,94.6,-89.76,98.43,.117],
 ['喷泉',-118,46,-95,63,-98.4,43.6,.048],
 ['小亭',-99,3,-70,15,-84,13,.035],
 ['长廊',-51,-32,-61,-10,-58,-32,.036],
 ['教学楼',29,-38,23,18,27,-5,.28],
 ['行政楼',-24,51,-31,87,-26,61,.18],
 ['实验楼',84,-166,106,-119,84,-140,.225],
 ['食堂',49,224,1,207,39,224,.16],
 ['宿舍区',-151,234,-120,241,-107,211,.17],
 ['运动场',180,-10,135,12,197,-9,.035],
 ['篮球场',169,-132,150,-161,153,-174,.085]];
function floorAt(x,z){
 const i=Math.round((x+260)*8),j=Math.round((z+240)*8);
 return i>=0&&i<4608&&j>=0&&j<4416?ground[j*4608+i]:0
}
function freeSpot(x,z,limit){
 if(floorAt(x,z))return [x,z];
 for(let r=.25;r<=limit;r+=.25){
  const n=Math.ceil(r*26);
  for(let i=0;i<n;i++){let a=2*D*i/n,u=x+r*Math.cos(a),v=z+r*Math.sin(a);if(floorAt(u,v))return [u,v]}
 }
}
function onMap(el,x,z){el.style.left=(x+260)/5.76+'%';el.style.top=(z+240)/5.52+'%'}
function compass(){
 const {x,z,t}=walk;
 const m=$('#localMap');
 m.style.backgroundPosition=((x+260)/96-.5)*20+'% '+((z+240)/96-.5)*100/4.75+'%';
 $('#heading').style.setProperty('--bearing',-t+'rad');
 $('#you').style.setProperty('--bearing',-t+'rad');onMap($('#you'),x,z);
 let distance=Infinity,name='';
 for(const [label,u,v,a,b] of locations){const n=Math.min(Math.hypot(u-x,v-z),Math.hypot(a-x,b-z));if(n<distance){distance=n;name=label}}
 if($('#region').textContent!==name)$('#region').textContent=name
}
function clearInput(){
 pressed.clear();stick=drag=null;$('#knob').style.transform='';
 fingers.clear();dirty=true
}
function place(x,z,t,p){
 clearInput();
 Object.assign(walk,{x,z,t,p,h:1.64+(floorAt(x,z)-1)/25});
 shadowInfo=null;dirty=true;
 if(walkMap.open)walkMap.close();
 canvas.focus({preventScroll:true})
}
function landmark(loc){
 const [name,,,u,v,tx,tz,p]=loc;
 const spot=freeSpot(u,v,16);
 if(spot)place(...spot,Math.atan2(spot[0]-tx,spot[1]-tz),p)
}
function enterWalk(){
 if(walk)return;
 walk={fov:cam.fov,auto:rotate,x:0,z:0,t:0,p:0,h:1.76};
 stop();toggleSun(false);
 document.body.classList.add('walking');$('#walkUI').hidden=false;
 $('#localMap').style.backgroundImage='url("'+$('#plan img').src+'")';
 if(idx===0)landmark(locations[0]);
 else{
  const [x,,z]=preset(idx);
  const favorite=[1,2,11,19,7,3,6,12,14,15,4,16].indexOf(idx);
  if(favorite>=0)landmark(locations[favorite]);
  else{
   const eye=cam.position;
   const spot=Math.hypot(eye.x-x,eye.z-z)<35&&freeSpot(eye.x,eye.z,3);
   if(spot)place(...spot,Math.atan2(spot[0]-x,spot[1]-z),.06);
   else landmark(locations.slice().sort((a,b)=>Math.hypot(a[1]-x,a[2]-z)-Math.hypot(b[1]-x,b[2]-z))[0])
  }
 }
 clearTimeout(settle);settle=setTimeout(()=>document.body.classList.add('explored'),9000)
}
function leaveWalk(){
 if(!walk)return;
 clearTimeout(settle);clearInput();toggleSun(false);
 if(walkMap.open)walkMap.close();
 document.body.classList.remove('walking','explored');$('#walkUI').hidden=true;
 cam.fov=walk.fov;rotate=walk.auto;$('#auto').classList.toggle('sel',rotate);
 walk=null;shadowInfo=null;dirty=true;$('#walk').focus({preventScroll:true})
}
function openMap(){
 clearInput();toggleSun(false);compass();
 $('#mapNote').textContent='点击地点或空地，从那里继续漫游';walkMap.showModal();syncMapLabels()
}
function syncMapLabels(){
 if(!walkMap.open)return;
 const a=$('#you').getBoundingClientRect();
 for(const b of document.querySelectorAll('#plan button')){
  const r=b.getBoundingClientRect();
  b.classList.toggle('underArrow',a.x+a.width/2>r.left-5&&a.x+a.width/2<r.right+5&&a.y+a.height/2>r.top-5&&a.y+a.height/2<r.bottom+5)
 }
}
window.addEventListener('resize',syncMapLabels);
$('#plan').onclick=e=>{
 const rect=e.currentTarget.getBoundingClientRect();
 const spot=freeSpot((e.clientX-rect.left)*576/rect.width-260,(e.clientY-rect.top)*552/rect.height-240,3);
 if(spot)place(...spot,walk.t,0);
 else $('#mapNote').textContent='这里无法落脚，请选道路、草地或地点名称'
};
for(const loc of locations){
 const b=document.createElement('button');b.textContent=loc[0];onMap(b,loc[1],loc[2]);
 b.onclick=e=>{e.stopPropagation();landmark(loc)};$('#plan').append(b)
}
$('#walk').onclick=enterWalk;$('#leaveWalk').onclick=leaveWalk;$('#backGate').onclick=()=>landmark(locations[0]);
$('#radar').onclick=openMap;$('#mapClose').onclick=()=>walkMap.close();
walkMap.onclick=e=>{if(e.target===walkMap)walkMap.close()};
canvas.tabIndex=0;
const controls=['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','ShiftLeft','ShiftRight'];
window.addEventListener('keydown',e=>{
 if(!walk||e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.code==='KeyM'){if(!e.repeat)walkMap.open?walkMap.close():openMap();e.preventDefault();return}
 if(walkMap.open)return;
 if(e.code==='Escape'){
  if(!$('#sunMenu').hidden)toggleSun(false);else leaveWalk();
  e.preventDefault();e.stopPropagation();return
 }
 if(controls.includes(e.code)){e.preventDefault();pressed.add(e.code)}
},true);
window.addEventListener('keyup',e=>{if(pressed.delete(e.code))dirty=true});
window.addEventListener('blur',clearInput);
document.addEventListener('visibilitychange',clearInput);
pad.onpointerdown=e=>{
 if(stick)return;
 pad.setPointerCapture(e.pointerId);stick={id:e.pointerId};pad.onpointermove(e)
};
pad.onpointermove=e=>{
 if(stick?.id!==e.pointerId)return;
 const r=pad.getBoundingClientRect(),x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2;
 const scale=Math.max(40,Math.hypot(x,y));stick.x=x/scale;stick.y=-y/scale;
 $('#knob').style.transform='translate('+stick.x*39+'px,'+(-stick.y*39)+'px)'
};
pad.onpointerup=pad.onpointercancel=pad.onlostpointercapture=e=>{
 if(stick?.id===e.pointerId){stick=null;$('#knob').style.transform='';dirty=true}
};
function look(e){
 if(drag?.id!==e.pointerId)return;
 const k=e.pointerType==='touch'?.0051:.0038;
 walk.t-=(e.clientX-drag.x)*k;walk.p=clamp(walk.p-(e.clientY-drag.y)*k,-1.42,1.42);
 drag.x=e.clientX;drag.y=e.clientY;dirty=true
}
function walkStep(dt){
 if(walkMap.open)return;
 const k=id=>+pressed.has(id);
 const turn=k('ArrowLeft')-k('ArrowRight');
 if(turn){walk.t+=turn*dt*1.85;dirty=true}
 let f=k('KeyW')+k('ArrowUp')-k('KeyS')-k('ArrowDown')+(stick?.y||0);
 let r=k('KeyD')-k('KeyA')+(stick?.x||0);
 const len=Math.hypot(f,r);
 if(len>.075){
  const distance=dt*((k('ShiftLeft')||k('ShiftRight'))?6.8:(stick?4.6:2.45))/Math.max(1,len);
  const c=Math.cos(walk.t),s=Math.sin(walk.t);
  const n=Math.max(1,Math.ceil(distance*len/.055)),dx=(r*c-f*s)*distance/n,dz=(-r*s-f*c)*distance/n;
  for(let i=0;i<n;i++){
   if(floorAt(walk.x+dx,walk.z))walk.x+=dx;
   if(floorAt(walk.x,walk.z+dz))walk.z+=dz
  }
  dirty=true
 }
 const delta=1.64+(floorAt(walk.x,walk.z)-1)/25-walk.h;
 if(Math.abs(delta)>.001){walk.h+=delta*(1-Math.exp(-dt*12));dirty=true}
}



