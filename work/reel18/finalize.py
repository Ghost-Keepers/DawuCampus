from edit import *
import re,shutil
from pathlib import Path
# Keep the rendered h264 untouched for final audio layback.
if 'mux' in sys.argv:
 subprocess.run([ff,'-v','error','-y','-i','picture.mp4','-i','soundtrack.wav','-map','0:v','-map','1:a','-c:v','copy','-af','volume=3.7dB,alimiter=limit=0.87:level=false:latency=true,afade=t=out:st=78.2:d=1.7','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','film.mp4'],check=True)
if 'check' in sys.argv:
 info=subprocess.run([ff,'-hide_banner','-xerror','-i','film.mp4','-map','0:v','-vf','scale=90:160','-pix_fmt','gray','-f','rawvideo','pipe:1','-map','0:a','-af','volumedetect','-f','null','-'],capture_output=True)
 out=info.stderr.decode('utf8','replace')
 print(out[-950:])
 if info.returncode:print(out[:1300]);raise RuntimeError('decode')
 assert all(k in out for k in ('00:01:20.00','1080x1920','30 fps','h264','aac','48000 Hz'))
 pts=np.frombuffer(info.stdout,'uint8').reshape(-1,160,90).astype('f')
 print(pts.shape)
 assert len(pts)==2400 and pts[:-20].mean((1,2)).min()>24
 change=np.abs(np.diff(pts,axis=0)).mean((1,2))
 print('Cuts',sorted(int(i)+1 for i in np.argsort(change)[-23:]))
 print('Static',np.where(change<.035)[0][:25])
 subprocess.run([ff,'-loglevel','error','-y','-i','film.mp4','-vf','fps=1/2:start_time=0,scale=171:304,tile=8x5','-frames:v','1','-q:v','2','timeline.jpg'],check=True)
if 'deliver' in sys.argv:
 for a,b in [('film.mp4','大悟一中·树荫下的校园漫游-V18.mp4'),('cover.jpg','大悟一中·树荫下的校园漫游-V18封面.jpg')]:
  src=Path(a);dest=Path('../../02_其他成片')/b
  if not dest.is_file():shutil.copyfile(src,dest)
  assert dest.read_bytes()==src.read_bytes()
  print(b,dest.stat().st_size)


