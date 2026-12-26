from export import *
import numpy as np
from concurrent.futures import ThreadPoolExecutor
# New frame 59k and original frame 90k have the exact same pose.
def collect(video,period):
 raw=subprocess.check_output([ff,'-v','error','-threads','5','-i',str(video),'-an','-vf',f'select=not(mod(n\\,{period})),crop=1920:720:0:0,scale=240:90:flags=area','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','pipe:1'])
 return np.frombuffer(raw,'uint8').reshape(120,-1).astype('f')
with ThreadPoolExecutor(max_workers=2) as pool:
 x=pool.submit(collect,'../../02_其他成片/大悟一中·一镜漫游校园-V18横屏60帧.mp4',90)
 y=pool.submit(collect,target,59)
 error=abs(x.result()-y.result()).mean(axis=1)
print('120 corresponding frames, upper 720px excludes lettering. Mean absolute luma error on the 0–255 scale',round(float(error.mean()),3),'worst sample',round(float(error.max()),3))
assert np.max(error)<4
