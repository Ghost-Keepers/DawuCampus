import os,sys,time,base64
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path[:0]=['../deps','..']
from playwright.sync_api import sync_playwright
from route import sample
def make():
 source=Path('../wide18/wide.html').read_text('utf8')
 burn=Path('burn.js').read_text('utf-8-sig').replace('__LAYERS__',Path('layers.json').read_text())
 assert source.count('new VideoFrame(canvas,')==1 and source.count('window.ready=true')==1
 source=source.replace('new VideoFrame(canvas,','new VideoFrame(captioned(j),').replace('window.ready=true',burn)
 Path('short.html').write_text(source,encoding='utf8')
if __name__=='__main__':
 mode=sys.argv[1]
 if not Path('short.html').is_file() or 'make' in sys.argv:make()
 out=Path('dailies');out.mkdir(exist_ok=True)
 width=576 if mode=='test' else 1920
 with sync_playwright() as w:
  b=w.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--enable-gpu','--use-angle=d3d11','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--disable-renderer-backgrounding','--disable-background-timer-throttling'])
  p=b.new_page(viewport={'width':width,'height':width*9//16})
  p.on('pageerror',lambda e:print(str(e)[:200]))
  p.on('console',lambda e:print(e.text[:200]) if e.type=='error' else None)
  p.goto(Path('short.html').resolve().as_uri(),timeout=110000);p.wait_for_function('window.ready===true',timeout=90000)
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
   for i in (range(0,118,2) if mode=='render' else [0,10,40,82]):
    f=dest/('%03d.264'%i) if mode=='render' else Path('probe%d.264'%i)
    if mode=='render' and f.exists():continue
    data=[sample(i+j/60) for j in range(120)]
    stream,pts=p.evaluate('([d,i])=>batch(d,i)',[data,i*60])
    assert pts==sorted(pts) and len(pts)==120 and len(set(pts))==120
    raw=base64.b64decode(stream)
    f.with_suffix('.tmp').write_bytes(raw);f.with_suffix('.tmp').replace(f)
    print(i,round(time.time()-start,1),len(raw),pts==sorted(pts),flush=True)
  b.close()

