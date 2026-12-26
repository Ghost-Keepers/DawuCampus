"""Rasterize the V17 outdoor walk surface and a matching orientation map in metre coordinates."""
from walkgeo18 import *
from PIL import Image, ImageDraw
import gzip,base64,math
X,Z,S=-260,-240,8
W,H=576*S,552*S
def layer():
 a=Image.new('L',(W,H));return a,ImageDraw.Draw(a)
floor,fd=layer();wall,wd=layer();chart,md=layer()
def paint(draw,p,col):
 pts=np.rint((p[:,:,[0,2]]-[X,Z])*S).astype(np.int32).reshape(-1,6)
 for pt in pts.tolist():draw.polygon(pt,col)
for name,i,p in geos():
 k=name.split()[0]
 if i in (10,24,25,26):continue
 y=p[:,:,1];lo=y.min(1);hi=y.max(1)
 if k=='01' and i==0:
  q=p[(hi<0)&(lo>-.1)]
  paint(fd,q,1);paint(md,q,1)
 if k in ['01.1','02','02.1','14','13','12.1','12.3','06.3','11.3','06.1','06.2','12.4','13.4','13.3','14.10','10.2'] and i in [0,5,13,14,15,18]:
  q=p[(hi-lo<.015)&(lo>.052)&(hi<.43)]
  for h in np.unique(np.rint(q[:,0,1]*25)):
   sub=q[np.rint(q[:,0,1]*25)==h]
   if len(sub)==0:continue
   paint(fd,sub,int(h)+1)
   c=2 if i==15 else 3
   if k=='13':c=5 if h<7 else 6
   if k=='14':c=7
   if k=='12.1':c=8
   paint(md,sub,c)
 if k=='02.2' and i==5:paint(md,p,1)
 if k not in ['01','02','02.1','01.1','15','17','18','19','14.9','12.4','12.1','12.2','12.3','13','13.3','14.10'] and i in [0,1,2,4,13]:
  # Broad elevated slabs give the plan its building footprints and roof outlines.
  paint(md,p[(lo>2.8)&(hi-lo<.04)],4)
 if k=='01' or i==5:continue
 mask=(lo<1.95)&(hi>.43)
 if not mask.any():continue
 # Clip sloping faces at the height of the pedestrian to avoid blocking overhangs.
 q=p[mask];top=q[:,:,1].max(1)
 paint(wd,q[top<=2.25],255)
 for tri in q[top>2.25].tolist():
  points=[]
  for a,c in zip(tri,tri[1:]+tri[:1]):
   if a[1]<=1.95:points.append((round((a[0]-X)*S),round((a[2]-Z)*S)))
   if (a[1]<=1.95)!=(c[1]<=1.95):
    t=(1.95-a[1])/(c[1]-a[1])
    points.append((round((a[0]+(c[0]-a[0])*t-X)*S),round((a[2]+(c[2]-a[2])*t-Z)*S)))
  if len(points)>1:wd.polygon(points,255)
 if k=='01.2':paint(md,p[mask],9)
def circle(x,z,r):
 return (round((x-X-r)*S),round((z-Z-r)*S),round((x-X+r)*S),round((z-Z+r)*S))
wd.ellipse(circle(-98.393,43.624,12.6),255);md.ellipse(circle(-98.393,43.624,12.6),8)
wd.ellipse(circle(-89.76,98.43,5.67),255);md.ellipse(circle(-89.76,98.43,5.67),1)
for rows in json.loads(Path('layout18.json').read_text())['trees'].values():
 for x,z,r,b,h in rows:md.ellipse(circle(x,z,1.93),10)
ground=np.array(floor);block=(np.array(wall)>0)|(ground==0)
# Round clearance, covering thin fences as well as trunks.
for i in range(-2,3):
 for j in range(-2,3):
  if i*i+j*j<=6:ground[np.roll(block,(i,j),axis=(0,1))]=0
def pos(x,z):return round((z-Z)*S),round((x-X)*S)
def reachable(grid,seed):
 a=np.pad(grid>0,1)
 used=np.zeros_like(a)
 stack=[(seed[0]+1,seed[1]+1)]
 while stack:
  y,x=stack.pop()
  if not a[y,x]:continue
  row=a[y];l=x;r=x
  while row[l-1]:l-=1
  while row[r+1]:r+=1
  row[l:r+1]=False;used[y,l:r+1]=True
  for u in [y-1,y+1]:
   arr=a[u,l:r+1]
   if arr[0]:stack.append((u,l))
   if r>l:stack.extend((u,l+1+int(t)) for t in np.flatnonzero(arr[1:]&~arr[:-1]))
 return used[1:-1,1:-1]
for pt in [(-146,88),(-109,95),(160,-10),(154,-157)]:
 a=reachable(ground,pos(*pt));print(pt,round(a.sum()/64),flush=True)
 if pt==(-109,95): inside=a
# A walkable courtyard can have a closed gate. Keep large usable regions available from the map.
openCells=inside.copy()
for pt in [(-146,88),(166,-20),(149,-160),(-82,13),(140,-102)]:
 if not openCells[pos(*pt)]:openCells|=reachable(ground,pos(*pt))
ground[~openCells]=0
np.save('walkfloor18.npy',ground)
Path('walkgrid18.gz').write_bytes(gzip.compress(ground.tobytes(),5))
pal=['eef3ed','c0d8b6','fffef7','eee6d4','94a9a5','db9f84','86bb92','d4b395','69bbbf','486f66','88b389']
palette=np.array([[int(k[i:i+2],16) for i in [0,2,4]] for k in pal],np.uint8)
Image.fromarray(palette[np.asarray(chart)]).resize((1152,1104),Image.Resampling.LANCZOS).save('walkmap18.webp',quality=90)
Image.fromarray(np.where(ground>0,230,46).astype('uint8')).resize((1152,1104)).save('walkcheck18.png')
print('Grid',W,H,'bytes',Path('walkgrid18.gz').stat().st_size)

