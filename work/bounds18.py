from pathlib import Path
code=Path('walkgrid.py').read_text('utf-8-sig').split('for pt in [(-146')[0]
base=Path('walkgeo.py').read_text('utf-8-sig').split("if __name__")[0].replace("read_text('utf-8-sig').split","read_text('utf-8-sig').replace(\"(root/'DawuCampus.glb')\",\"Path('v17/DawuCampus.glb')\").split")
exec(code.replace("from walkgeo import *",base).replace("if i in (10,", "if k=='15':continue\n if i in (10,"))
b=Path('v17/DawuCampus.glb').read_bytes()
from PIL import ImageFilter
from network9 import world
from frontage9 import local
import shapely as sh
keep=reachable(ground,pos(-109,95)) & (ground==1)
turf=Image.new('L',(W,H));td=ImageDraw.Draw(turf)
for n,i,p in geos():
 k=n.split()[0]
 if k=='01' and i==5:paint(td,p,255)
# leave extra clearance along the actual building facades
for n,i,p in geos():
 k=n.split()[0].split('.')[0]
 if k in ('05','07','08','09','10','11','03') and i in (0,1,2,3,4,7,9,16):
  q=p[(p[:,:,1].max(1)>2.3)&(p[:,:,1].min(1)<14)]
  paint(td,q,0)
keep&=np.array(turf)>0
# Erode at half resolution for a margin beside curbs, walls and corners.
mask=Image.fromarray((keep*255).astype('uint8')).resize((W//2,H//2),Image.Resampling.BOX).point(lambda k:255 if k==255 else 0)
lo=np.array(mask.filter(ImageFilter.MinFilter(9)))>0
hi=np.array(mask.filter(ImageFilter.MinFilter(21)))>0
np.save('clear18.npy',lo.astype('uint8')+hi.astype('uint8'))
def value(x,z):return lo[int((z-Z)*4),int((x-X)*4)]
for d in range(0,37,2):
 print(d,*[''.join('+' if value(*local(s*x,d)) else '.' for x in range(21,52)) for s in [-1,1]])
img=Image.fromarray(np.where(hi,135,np.where(lo,200,247)).astype('uint8')).convert('RGB').resize((1152,1104))
dd=ImageDraw.Draw(img)
for u in range(100,1000,50):
 for v in range(350,1150,50):
  x,z=world(u,v);a,b=round((x+260)*2),round((z+240)*2);dd.point((a,b),'blue')
  if v%100==0 and u%100==0:dd.text((a-16,b-6),'%d.%d'%(u//100,v//100),'#bb5555')
img.save('clear18.png')

