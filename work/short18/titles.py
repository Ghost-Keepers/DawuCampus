"""On-screen captions in seconds of the original, unchanged V18 path."""
from pathlib import Path
import os, json,base64,io
os.chdir(Path(__file__).resolve().parent)
from PIL import Image,ImageDraw
import functools
# Preserve the original lettering, edge softness and shadow of the vertical film.
base=Path('../reel18/edit.py').read_text('utf-8-sig')
exec('from PIL import ImageFont,ImageFilter,ImageChops\n'+base[base.index("brush='"):base.index('def ramp')]+base[base.index('@functools'):base.index('def label')])
cues=[
 (0,6.75,'title','大悟一中'),
 (14.6,21.8,'place','校门广场'),
 (26.2,30.6,'place','行政楼'),
 (33.25,37.95,'place','喷泉'),
 (47,52.1,'place','红瓦长廊'),
 (58.9,65.1,'place','教学楼'),
 (72.4,79.65,'line','穿过树荫，就是教室'),
 (92.1,98.95,'place','实验楼'),
 (101.75,106.15,'place','篮球场'),
 (111,118.75,'place','田径场'),
 (136.8,143.7,'place','食堂'),
 (150.5,156.3,'place','宿舍区'),
 (158.25,164.45,'line','回宿舍的路，总嫌太短'),
 (173.1,180,'line','下次，一起走吧')]
def layer(mode,text):
 plate=Image.new('RGBA',(1920,1080))
 def stamp(txt,font,size,space,x,y,stroke=1,left=False,color=cream):
  g=art(txt,font,size,space,color,stroke)
  plate.alpha_composite(g,(round(x-(44 if left else g.width/2)),round(y-g.height/2)))
 d=ImageDraw.Draw(plate)
 if mode=='title':
  stamp(text,brush,130,8,960,810,2)
  d.polygon([(733,888),(864,880),(1022,881),(1185,892),(1020,886),(865,887)],fill=(255,206,120,242))
  stamp('沿着树荫，再走一遍',serif,43,5,960,944)
 elif mode=='place':
  d.rounded_rectangle((120,854,189,859),radius=2,fill=(255,208,124,255))
  stamp(text,serif,57,7,120,922,left=True)
 else:stamp(text,serif,49,5,960,922)
 x,y,r,b=plate.getbbox()
 buf=io.BytesIO()
 plate.crop((x,y,r,b)).save(buf,'PNG')
 return [x,y,base64.b64encode(buf.getvalue()).decode('ascii')]
def stamp(t):
 tot=round(t*1000)
 return '%02d:%02d:%02d,%03d'%(tot//3600000,(tot//60000)%60,(tot//1000)%60,tot%1000)
layers=[];srt=[]
for i,(a,b,mode,txt) in enumerate(cues):
 start=a*118/180;end=b*118/180
 layers.append([start,end,mode,*layer(mode,txt)])
 srt.append('%d\n%s --> %s\n%s\n'%(i+1,stamp(start),stamp(end),txt+('\n沿着树荫，再走一遍' if mode=='title' else '')))
Path('layers.json').write_text(json.dumps(layers))
Path('captions.srt').write_text('\n'.join(srt),'utf-8-sig')
