from route import *
from pathlib import Path
import sys,json
sys.path.insert(0,'.')
g=np.load('walkfloor18.npy')
x,y,z,h,p,f=path.T
ix=np.where((g[np.rint((z+240)*8).astype(int),np.rint((x+260)*8).astype(int)]==0)&(y<2.4))[0]
def groups(ix):return [a for a in np.split(ix,np.flatnonzero(np.diff(ix)>1)+1) if len(a)]
for a in groups(ix):print('BLOCKED',round(a[0]/60,2),round(a[-1]/60,2),path[a[0],:3].round(2))
for name,values in [('speed',np.linalg.norm(np.diff(path[:,:3],axis=0)*60,axis=1)),('yaw',abs(np.diff(h)*60)),('pitch',abs(np.diff(p)*60))]:
 print(name,'max',round(values.max(),1),round(np.argmax(values)/60,1))
for idx,q in enumerate(json.loads(Path('layout18.json').read_text())['trees']['15']):
 a,b,r,_,m=q
 d=np.hypot(x-a,z-b)
 near=np.where((d<np.where(y<2.6,1.55,3.42))&(y<m+4.3))[0]
 if len(near):print('tree',idx,round(a,1),round(b,1),round(near[0]/60,2),round(near[-1]/60,2),round(d[near].min(),2))
if 'mesh' in sys.argv:
 from walkgeo18 import geos
 for name,i,P in geos():
  lo,hi=P.min(1),P.max(1)
  mask=(lo[:,1]<90)&(hi[:,1]>1.05)
  lo,hi=lo[mask],hi[mask]
  if not len(lo):continue
  hits=[]
  for t in range(0,len(path),60):
   sub=path[t:t+60:5,:3]
   m=np.all((sub.max(0)+.75>=lo)&(sub.min(0)-.75<=hi),axis=-1)
   if not m.any():continue
   a,b=lo[m],hi[m]
   r=np.max(np.maximum(sub[:,None,:]-b,a-sub[:,None,:]),axis=2)
   if r.min()<.7:hits.append((t//60,round(float(r.min()),2)))
  if hits:print(name[:20],i,hits[:15])
