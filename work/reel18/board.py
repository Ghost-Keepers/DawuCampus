from PIL import Image
from pathlib import Path
import os,sys
os.chdir(Path(__file__).resolve().parent)
cols=int(sys.argv[1]);w=int(sys.argv[2]);h=round(w*16/9)
names=sys.argv[3:]
board=Image.new('RGB',(w*cols,(len(names)+cols-1)//cols*h))
for i,q in enumerate(names):
 im=Image.open(q+'.jpg');board.paste(im.resize((w,h)),(i%cols*w,i//cols*h))
board.save('review.jpg',quality=93)
