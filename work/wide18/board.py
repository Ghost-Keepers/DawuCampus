import os,sys
from pathlib import Path
from PIL import Image,ImageDraw
os.chdir(Path(__file__).resolve().parent)
w,cols,*ts=map(int,sys.argv[1:])
h=round(w*9/16)
out=Image.new('RGB',(w*cols,h*((len(ts)+cols-1)//cols)))
for i,t in enumerate(ts):
 im=Image.open('dailies/%03d.jpg'%t).resize((w,h))
 ImageDraw.Draw(im).text((4,3),str(t),fill='white',stroke_width=2,stroke_fill='black')
 out.paste(im,(i%cols*w,i//cols*h))
out.save('board.jpg',quality=94)
