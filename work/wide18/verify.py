from export import *
import numpy as np,struct
with target.open('rb') as src:
 data=src.read(1500000)
 i=data.index(b'stts')
 n,frames,ticks=struct.unpack_from('>III',data,i+8)
 print('time table',n,frames,ticks)
 assert (n,frames,ticks)==(1,10800,1000)
proc=subprocess.Popen([ff,'-hide_banner','-nostats','-xerror','-threads','8','-i',str(target),'-map','0:v','-vf','scale=160:90:flags=fast_bilinear','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','pipe:1','-map','0:a','-af','volumedetect','-f','null','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
diffs=[];prev=None;frames=0;board=[]
from PIL import Image
while True:
 raw=proc.stdout.read(14400)
 if not raw:break
 frame=np.frombuffer(raw,dtype='uint8').astype('f')
 if prev is not None:diffs.append(abs(frame-prev).mean())
 assert 16<frame.mean()<235
 if frames%240==0:board.append(frame.astype('uint8').reshape(90,160))
 frames+=1;prev=frame
log=proc.stderr.read().decode('utf8','replace')
print(''.join(q+'\n' for q in log.splitlines() if any(k in q for k in ['Duration:', 'Stream #0:0','Stream #0:1','volume:', 'frame=']))[:900])
assert proc.wait()==0 and frames==10800 and all(k in log for k in ('00:03:00.00','1920x1080','60 fps','aac','48000 Hz'))
print('decoded frames',frames)
d=np.array(diffs)
print('Largest deltas',[(round(float(i)/60,3),round(float(d[i]),1)) for i in d.argsort()[-10:]])
print('Frozen frames',len(np.where(d[120:-120]<.001)[0]),np.where(d[120:-120]<.001)[0][:12])
print('peak boundary vs local',max((d[i-1]/d[i-8:i+7].mean(),i/60) for i in range(120,10800,120)))
Image.fromarray(np.vstack([np.hstack(board[k:k+5]) for k in range(0,45,5)])).save('continuity.png')
