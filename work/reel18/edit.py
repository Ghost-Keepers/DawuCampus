"""Portrait 1080p30 master from time-sampled campus cameras."""
import os,sys,subprocess,math,functools,time
from pathlib import Path
os.chdir(Path(__file__).resolve().parent);sys.path.insert(0,'../deps')
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import numpy as np
import imageio_ffmpeg
ff=imageio_ffmpeg.get_ffmpeg_exe()
W,H=1080,1920
F=30
brush='STXINGKA.TTF';serif='STZHONGS.TTF';sans='msyhbd.ttc';eng='DINNextLTPro-Medium.ttf'
cream='#fffdf3';gold='#ffe1a0'
def ramp(x):
 x=min(max(0,x),1);return x*x*(3-2*x)
def alpha(t,a,b,r=.23):return ramp((t-a)/r)*ramp((b-t)/r)
def grad(v):return Image.fromarray(np.uint8(np.clip(v*255,0,255)))
y,x=np.mgrid[0:1:192j,0:1:108j].astype('f')
vignette=grad(.08*((x-.5)**2*3.2+(y-.5)**2*2.9)**1.7).resize((W,H))
bottom=grad(.55*np.exp(-((y-.799)/.215)**2)).resize((W,H))
leak=grad(np.exp(-((x+.09)**2*2.6+(y-.42)**2*1.92))).resize((W,H))
def lut(a):
 return [int(min(255,max(0,v))) for v in np.interp(np.arange(256),[0,38,95,165,217,255],a)]
grade=lut([5,29,93,173,229,255])+lut([12,40,98,172,225,255])+lut([19,46,99,160,208,244])
@functools.lru_cache(None)
def art(words,family,size,tracking,color,stroke=0):
 f=ImageFont.truetype('C:/Windows/Fonts/'+family,size)
 lengths=[f.getlength(u) for u in words]
 a=Image.new('L',(int(sum(lengths)+len(words)*tracking+180),size*2+100))
 d=ImageDraw.Draw(a)
 start=80
 for k,advance in zip(words,lengths):
  d.text((round(start),size+37),k,anchor='ls',font=f,fill=255,stroke_width=stroke)
  start+=advance+tracking
 box=a.getbbox()
 a=a.crop((box[0]-44,box[1]-44,box[2]+44,box[3]+44))
 shadow=a.filter(ImageFilter.GaussianBlur(11))
 shadow=ImageChops.offset(shadow,0,6)
 glyph=Image.new('RGBA',a.size,(6,23,35,0));glyph.putalpha(shadow.point(lambda q:q*.86))
 sharp=ImageChops.offset(a.filter(ImageFilter.GaussianBlur(3)),0,2)
 glyph.putalpha(ImageChops.lighter(glyph.getchannel(3),sharp.point(lambda q:q*.62)))
 fg=Image.new('RGBA',a.size,color);fg.putalpha(a);glyph.alpha_composite(fg)
 return glyph
def label(im,t,a,b,txt,y,size,font=serif,space=4,color=cream,x=540,stroke=0,slide=24,duration=.23):
 op=alpha(t,a,b,duration)
 if op<.001:return
 l=art(txt,font,size,space,color,stroke)
 top=round(y-l.height*.5+slide*((1-ramp((t-a)/.38))**2-ramp((t-(b-.26))/.26)*.47))
 mask=l.getchannel(3)
 if op<.999:mask=mask.point(lambda k:k*op)
 im.paste(l,(round(x-l.width/2),top),mask)
def swoop(im,t,a,b,y,width):
 k=alpha(t,a,b,.15)
 if k<.001:return
 end=int(100*ramp((t-a)/.37))
 if end<2:return
 points=[]
 for j in range(end):
  u=j/100
  points.append((.5*W+width*(u-.5),y+10*u-13*math.sin(math.pi*u)))
 d=ImageDraw.Draw(im,'RGBA')
 d.polygon(points+[(x,y+6*math.sin(i*.0314)+1) for i,(x,y) in reversed(list(enumerate(points)))],fill=(255,204,104,int(230*k)))
def mix(im,color,mask,amount):
 if amount>.005:im.paste(color,(0,0,W,H),mask if amount==1 else mask.point(lambda v:v*amount))
# Let the images carry the walk. Place names only appear on establishing shots.
places=[
 (14.14,17.84,'校门广场'),(18.08,19.96,'行政楼'),(20.21,22.83,'喷泉'),
 (28.12,29.94,'小亭'),(30.14,32.75,'红瓦长廊'),(33.16,35.96,'教学楼'),
 (43.12,45.96,'实验楼'),(46.12,48.78,'篮球场'),
 (54.19,56.87,'田径场'),(59.14,61.9,'礼堂'),(62.11,64.81,'食堂'),(70.08,72.88,'宿舍区')]
shade=grad(.6*np.exp(-((y-.752)/.135)**2-((x-.09)/.45)**2)).resize((W,H))
def image(n,cover=False):
 t=n/30
 im=Image.open('frames/%04d.jpg'%n).convert('RGB').point(grade)
 mix(im,(5,22,32),vignette,1)
 for beat,amp in [(5,.36),(14,.28),(23,.32),(33,.35),(41,.29),(46,.32),(54,.48),(59,.44),(70,.24),(76,.45)]:
  dist=t-beat
  if -.28<dist<.49:
   heat=math.exp(-(dist/(.114 if dist<0 else .185))**2)*amp
   mix(im,(255,194,117),leak,heat)
   if abs(dist)<.13:im=Image.blend(im,Image.new('RGB',im.size,(255,251,232)),heat*.25)
 if cover or t<5:
  if cover:t=2
  mix(im,(9,26,36),bottom,alpha(t,-1,4.85,.5))
  label(im,t,-.24,4.65,'大悟一中',1310,194,brush,5,cream,stroke=2,duration=.41)
  swoop(im,t,.32,4.53,1421,643)
  label(im,t,.53,4.74,'沿着树荫，再走一遍',1512,58,serif,6,cream,duration=.48)
  label(im,t,.1,4.45,'三 维 校 园 漫 游',284,38,sans,6,cream,duration=.43)
  return im
 for a,b,txt in places:
  if not a<t<b: continue
  v=alpha(t,a,b,.25)
  mix(im,(4,21,30),shade,v*.96)
  length=round(62*ramp((t-a)/.44))
  draw=ImageDraw.Draw(im,'RGBA')
  draw.line((88,1383,88+length,1383),fill=(255,207,122,round(255*v)),width=5)
  label(im,t,a,b,txt,1450,61,serif,6,cream,x=87+len(txt)*33,stroke=1,slide=14,duration=.26)
 for a,b,txt in [(9.34,13.26,'进门的两排树，又长高了'),(36.44,40.59,'穿过树荫，就是教室'),(49.54,53.57,'下课了，去操场吧'),(65.63,69.56,'回宿舍的路，总嫌太短')]:
  if a<t<b:
   mix(im,(8,24,36),bottom,alpha(t,a,b,.53)*.76)
   label(im,t,a,b,txt,1420,59,serif,5,cream,stroke=1,slide=20,duration=.48)
 if t>=76:
  label(im,t,76.53,80.33,'大悟一中',269,150,brush,4,cream,stroke=2,slide=39,duration=.52)
  label(im,t,77.21,80.33,'湖北  ·  孝感',398,37,sans,9,gold,duration=.52)
  label(im,t,77.94,80.33,'下次，一起走吧',1605,63,serif,6,cream,duration=.51)
 if n>2378:im=Image.blend(im,Image.new('RGB',im.size,(7,18,26)),ramp((n-2378)/21))
 return im
if __name__=='__main__':
 if sys.argv[1]=='proof':
  for n in [36,119,341,506,567,746,921,1026,1146,1343,1550,1643,1840,1901,2015,2140,2235,2343]:
   if Path('frames/%04d.jpg'%n).exists():image(n).save('sample%d.jpg'%n,quality=93)
  image(18,True).save('cover.jpg',quality=96,subsampling=0)
 else:

  src=Path('soundtrack.wav')
  cmd=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-video_size','1080x1920','-framerate','30','-i','pipe:0','-i',str(src),'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','7','-preset','fast','-crf','16','-maxrate','24M','-bufsize','48M','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-af','volume=3.7dB,alimiter=limit=0.87:level=false:latency=true,afade=t=out:st=78.2:d=1.7','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata','title=大悟一中｜树荫下的校园漫游 · V18','master.mp4']
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  since=time.time()
  for n in range(2400):
   proc.stdin.write(image(n).tobytes())
   if n%120==119:print(n+1,round(time.time()-since,1),flush=True)
  proc.stdin.close()
  assert proc.wait()==0



