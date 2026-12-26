const plates=__LAYERS__;
const film=document.createElement("canvas");
film.width=1920; film.height=1080;
const compositor=film.getContext('2d',{alpha:false,desynchronized:false});
window.ready=false;
Promise.all(plates.map(async item=>{
 const img=new Image();img.src="data:image/png;base64,"+item[5];await img.decode();item[5]=img;
})).then(()=>window.ready=true);
function captioned(j){
 const sec=j/60;
 compositor.globalAlpha=1;
 compositor.drawImage(canvas,0,0);
 for(const [inTime,outTime,mode,x,y,pic] of plates){
  if(sec<inTime || sec>=outTime)continue;
  const f=Math.min(1,(sec-inTime)/.4,(outTime-sec)/.4);
  compositor.globalAlpha=f*f*(3-2*f);
  compositor.drawImage(pic,x,y);
 }
 return film;
}
