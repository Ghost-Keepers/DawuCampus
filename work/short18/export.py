import os,sys,shutil,time,subprocess,hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parent);sys.path.insert(0,'../deps')
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
target=Path('one-take.mp4')
def run(*args):
 subprocess.run([ff,'-v','error','-y',*args],check=True)
if 'mux' in sys.argv:
 files=[Path('segments')/('%03d.264'%i) for i in range(0,118,2)]
 assert all(p.exists() and p.stat().st_size>10000 for p in files)
 # Encoder returns ordered H.264 access units. Use one 60 Hz timeline throughout.
 proc=subprocess.Popen([ff,'-v','error','-y','-r','60','-f','h264','-i','pipe:0','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-video_track_timescale','60000','-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart','-metadata','title=大悟一中 · 一镜漫游校园｜V18 横屏字幕版','-metadata','comment=三维校园漫游  1920 × 1080  60 fps',str(target)],stdin=subprocess.PIPE)
 for f in files:
  with f.open('rb') as src:shutil.copyfileobj(src,proc.stdin)
 proc.stdin.close()
 assert proc.wait()==0
 print('export MB',target.stat().st_size/1e6)
if 'thumb' in sys.argv:
 run('-ss','1.85','-i',str(target),'-frames:v','1','-q:v','1','gate.jpg')
 run('-ss','46','-i',str(target),'-frames:v','1','-q:v','1','trees.jpg')
 run('-ss','117.1','-i',str(target),'-frames:v','1','-q:v','1','end.jpg')
if 'deliver' in sys.argv:
 for p,title in [(target,'大悟一中·一镜漫游校园-V18横屏字幕版.mp4'),(Path('gate.jpg'),'大悟一中·一镜漫游校园-V18横屏字幕版封面.jpg')]:
  to=Path('../../02_其他成片')/title
  to.parent.mkdir(exist_ok=True)
  if not to.exists():shutil.copyfile(p,to)
  def digest(q):
   with q.open('rb') as fl:return hashlib.file_digest(fl,'sha256').digest()
  assert digest(p)==digest(to)
  print(title,p.stat().st_size)
