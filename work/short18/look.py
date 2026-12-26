from export import *
from PIL import Image
import io
w,n=map(int,sys.argv[1:3])
h=round(w*9/16);times=list(map(float,sys.argv[3:]))
film=Image.new("RGB",(w*n,h*((len(times)+n-1)//n)))
for i,t in enumerate(times):
 a=int(t//2)*2
 src=Path('segments')/('%03d.264'%a)
 if not src.exists():print('waiting',a);continue
 q=subprocess.check_output([ff,'-v','error','-r','60','-i',str(src),'-ss',str(t-a),'-frames:v','1','-vf',f'scale={w}:{h}','-c:v','png','-f','image2pipe','pipe:1'])
 film.paste(Image.open(io.BytesIO(q)),(i%n*w,i//n*h))
film.save('review.jpg',quality=95)
