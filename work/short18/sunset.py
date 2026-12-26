"""Re-render the approved 118-second edit using V18's 夕照 light preset only."""
import sys, os, tempfile, shutil, subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
WORK=HERE.parent
ROOT=WORK.parent
sys.path.insert(0,str(WORK/'deps'))
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
base='大悟一中·一镜漫游校园-V18横屏字幕版'
folder=ROOT/'02_其他成片'
original=folder/(base+'.mp4')
out=folder/(base+'（夕照）.mp4')
cover=folder/(base+'（夕照）封面.jpg')
def render():
 assert original.is_file() and not out.exists() and not cover.exists()
 env=os.environ.copy()
 env['PYTHONPATH']=os.pathsep.join([str(WORK/'deps'),str(WORK)])
 env['PYTHONDONTWRITEBYTECODE']='1'
 with tempfile.TemporaryDirectory(prefix='sunset-',dir=WORK) as tmp:
  stage=Path(tmp)
  shutil.copyfile(ROOT/'大悟一中 · 三维校园.html',stage/'campus18.html')
  for sub,files in [('reel18',['shoot.py']),('wide18',['render.py','route.py','horizon.py']),('short18',['render.py','burn.js','layers.json'])]:
   wd=stage/sub
   wd.mkdir()
   for name in files:shutil.copyfile(WORK/sub/name,wd/name)
  # Reuse the published route directly. Change the solar preset field alone.
  (wd/'route.py').write_text("""from source_route import sample as original
def sample(t):
 frame=original(t)
 assert frame[1]==0
 frame[1]=2
 return frame
""",'utf8')
  shutil.copyfile(HERE/'route.py',wd/'source_route.py')
  for sub,module in [('reel18','shoot'),('wide18','render')]:
   subprocess.run([sys.executable,'-X','utf8','-c',f'import {module};{module}.make()'],cwd=stage/sub,env=env,check=True)
  html=(stage/'wide18'/'wide.html').read_text('utf8')[-30000:]
  modes=html.split('const lightModes=[',1)[1].split('];',1)[0]
  assert modes.index('晴日')<modes.index('晨光')<modes.index('夕照') and 'setDay(day)' in html
  print('V18 sunlight preset 2 confirmed',flush=True)
  subprocess.run([sys.executable,'-X','utf8','-u','render.py','render'],cwd=wd,env=env,check=True)
  dest=stage/'sunset.mp4'
  cmd=[ff,'-v','error','-n','-r','60','-f','h264','-i','pipe:0','-i',str(original),'-map','0:v:0','-map','1:a:0','-c','copy','-map_metadata','1','-video_track_timescale','60000','-movflags','+faststart',str(dest)]
  with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
   for i in range(0,118,2):
    with (wd/'segments'/('%03d.264'%i)).open('rb') as seg:shutil.copyfileobj(seg,proc.stdin)
   proc.stdin.close()
   assert proc.wait()==0
  def audio_hash(src):
   return subprocess.check_output([ff,'-v','error','-i',str(src),'-map','0:a','-c:a','copy','-f','hash','-hash','sha256','-'])
  assert audio_hash(dest)==audio_hash(original)
  subprocess.run([ff,'-v','error','-n','-ss','1.85','-i',str(dest),'-frames:v','1','-q:v','1',str(cover)],check=True)
  dest.rename(out)
  print('Audio identical. Export:',out.name,out.stat().st_size)
if __name__=='__main__':render()
