import os,sys,time,base64
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path[:0]=['../deps','..']
from playwright.sync_api import sync_playwright
from route import sample
def make():
 s=Path('../reel18/camera.html').read_text('utf8')
 s=s.replace('smallGPU?2048:4096','smallGPU?2048:8192').replace('eye[1]<5?.065:Math.max(.09,dist*.007)','Math.min(.88,.126+.004*Math.max(0,eye[1]-2))')
 s=s.replace('return canvas.toDataURL("image/jpeg",.975).split(\',\')[1]',"""if(!window.recording)return canvas.toDataURL("image/jpeg",.955).split(',')[1]""")
 s=s.replace('window.ready=true',"""
let enc=null, chunks=[],errors=[];
window.openVideo=async bitrate=>{
 let conf={codec:'avc1.64002a',width:1920,height:1080,bitrate,framerate:60,latencyMode:'quality',avc:{format:'annexb'},hardwareAcceleration:'prefer-hardware'};
 let ok=await VideoEncoder.isConfigSupported(conf);
 if(!ok.supported)conf.hardwareAcceleration='no-preference';
 enc=new VideoEncoder({error:e=>errors.push(String(e)),output:ch=>{
  const d=new Uint8Array(ch.byteLength);ch.copyTo(d);chunks.push([ch.timestamp,d])
 }});
 enc.configure(conf);window.recording=true;return conf;
};
window.batch=async(data,offset)=>{
 for(let n=0;n<data.length;n++){
   const j=n+offset;
   capture(data[n]);
   const f=new VideoFrame(canvas,{timestamp:Math.round(j*1e6/60),duration:16667});
   enc.encode(f,{keyFrame:n===0});f.close();
   if(enc.encodeQueueSize>10)await new Promise(resolve=>{enc.ondequeue=resolve});
   if(errors.length)throw new Error(errors[0]);
 }
 await enc.flush();
 const stamps=chunks.map(x=>x[0]);
 const blob=new Blob(chunks.map(x=>x[1]));
 chunks=[];
 const uri=await new Promise(res=>{const r=new FileReader();r.onload=()=>res(r.result);r.readAsDataURL(blob)});
 return [uri.split(',')[1],stamps];
};
window.ready=true""")
 from horizon import landscape
 Path('wide.html').write_text(landscape(s),encoding='utf8')
if __name__=='__main__':
 mode=sys.argv[1]
 if not Path('wide.html').is_file() or 'make' in sys.argv:make()
 out=Path('dailies');out.mkdir(exist_ok=True)
 width=576 if mode=='test' else 1920
 with sync_playwright() as w:
  b=w.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--enable-gpu','--use-angle=d3d11','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--disable-renderer-backgrounding','--disable-background-timer-throttling'])
  p=b.new_page(viewport={'width':width,'height':width*9//16})
  p.on('pageerror',lambda e:print(str(e)[:200]))
  p.on('console',lambda e:print(e.text[:200]) if e.type=='error' else None)
  p.goto(Path('wide.html').resolve().as_uri(),timeout=110000);p.wait_for_function('window.ready===true',timeout=90000)
  print(p.evaluate("()=>{const gl=document.querySelector('canvas').getContext('webgl2');return gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}"))
  start=time.time()
  if mode=='test':
   begin,stop,step=([int(s) for s in sys.argv[2:] if s.isdigit()] or [0,181,1])
   for j in range(begin,stop,step):
    (out/('%03d.jpg'%j)).write_bytes(base64.b64decode(p.evaluate('v=>capture(v)',sample(j))))
   print('preview seconds',time.time()-start)
  else:
   print(p.evaluate('openVideo(38000000)'))
   dest=Path('segments');dest.mkdir(exist_ok=True)
   for i in (range(0,180,2) if mode=='render' else [0,10,40,82]):
    f=dest/('%03d.264'%i) if mode=='render' else Path('probe%d.264'%i)
    if mode=='render' and f.exists():continue
    data=[sample(i+j/60) for j in range(120)]
    stream,pts=p.evaluate('([d,i])=>batch(d,i)',[data,i*60])
    assert len(pts)==120 and len(set(pts))==120
    raw=base64.b64decode(stream)
    f.with_suffix('.tmp').write_bytes(raw);f.with_suffix('.tmp').replace(f)
    print(i,round(time.time()-start,1),len(raw),pts==sorted(pts),flush=True)
  b.close()

