import sys,json
sys.path.insert(0,'deps')
from pathlib import Path
import shapely as sh
from PIL import ImageDraw,Image
from network9 import world,M
import numpy as np
src=json.loads(Path('layout17.json').read_text())['trees']
def mask(k):return sh.from_wkb(Path('mask17_'+k+'.wkb').read_bytes())
def plan(additions=[]):
 im=Image.new('RGB',(1152,1104),'#dedad7')
 draw=ImageDraw.Draw(im)
 def px(x,z):return round((x+260)*2),round((z+240)*2)
 def paint(k,c):
  for p in sh.get_parts(mask(k)):
   draw.polygon([px(x,z) for x,z in p.exterior.coords],c)
   for b in p.interiors:draw.polygon([px(x,z) for x,z in b.coords],'#dedad7')
 paint('lawn','#dfeecd');paint('street','#6e787c');paint('foot','#ac9567');paint('plaza','#fffef1')
 for u in range(100,1000,50):
  for v in range(350,1150,50):
   x,y=px(*world(u,v));draw.point((x,y),'#333333')
   if v%100==0 and u%100==0:draw.text((x-16,y-6),'%d.%d'%(u//100,v//100),'#9c6f6f')
 for key,trees in src.items():
  for x,z,r,b,h in trees:
   a,c=px(x,z);d=round(r*19)
   draw.ellipse((a-d,c-d,a+d,c+d),'#437849' if key=='15' else '#6a794b')
 for row in additions:
  x,z,r=row[:3];a,c=px(x,z);d=round(r*2)
  draw.ellipse((a-d,c-d,a+d,c+d),'#0a76bf')
 im.save('plan18.png')
if __name__=='__main__':plan()
