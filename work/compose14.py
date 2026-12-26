from pathlib import Path
from math import *
import base64,gzip,json
def view(name,x,z,t,offset,eye,target):
 u,v,h=target;du,dv,dy=(a-b for a,b in zip(eye,target))
 return [name,x+(u*cos(t)-v*sin(t))/.51,z+(v*cos(t)+u*sin(t))/.51,h+offset,atan2(du,dv)-t,atan2(dy,hypot(du,dv)),hypot(du,dv,dy)]
def views():
 return [
  view('檐下灯笼',121,954,pi/2+.18,-.084,(6.75,19.45,6.52),(.6,2.36,9.994)),
  view('教室外廊',413,764,.18,0,(-9.94,5.859,9.987),(-5.49,5.453,9.889)),
  view('屋顶圆窗',413,764,.18,0,(26.7,28.45,27.701),(15.2,5.39,22.779))]
def template():
 s=Path('v13/page.html').read_text('utf8')
 a=s.index('关于这座校园 · V13');b=s.index('</p>',a)
 s=s[:a]+'关于这座校园 · V14</h2><p>校门与三栋教学楼在 Blender 中精修。选“檐下灯笼”看重檐和铜饰，选“教室外廊”沿栏杆看门窗与灯具，选“屋顶圆窗”看窗套和退台。门牌编号、消防箱和装饰构件按外观示意。'+s[b:]
 s=s.replace('.081,16]];', '.081,16],'+json.dumps(views(),ensure_ascii=False)[1:]+';').replace('[15,16,24,25]];','[15,16,24,25],[2,0,1],[19,7,6],[19,12,6]];')
 s=s.replace('[0,1,27,31','[0,1,35,27,31').replace('34,3,32,9,12,','34,3,32,36,9,37,12,')
 s=s.replace('flatShading:id!==17','flatShading:id!==17&&id<19')
 s=s.replace('g.computeVertexNormals();',"""if(p.attributes.NORMAL!==undefined)g.setAttribute('normal',get(p.attributes.NORMAL,3,Float32Array));else g.computeVertexNormals();""")
 s=s.replace('if(id===9||id===11)polish+=','if(id===9||id===11||id===20||id===22)polish+=')
 s=s.replace('if(id===5)tone+=',"""if(id===19)tone+=\x60
    vec2 wall=vec2(campusPos.x+campusPos.z,campusPos.y);
    float runs=texture2D(weatherMap,wall*vec2(.13,.009)).g;
    diffuseColor.rgb*=.988+.103*detail.r+.063*detail.g-.088*max(0.,runs-.41);
  \x60;
  if(id===5)tone+=""")
 s=s.replace('cam.near=Math.max(.12,d*.093)','cam.near=d<10?.062:Math.max(.12,d*.093)')
 s=s.replace("d*Math.max(1,(i===0?", "d*(i===36?1:Math.max(1,(i===0?").replace('1.38)/cam.aspect)]}', '1.38)/cam.aspect))]}')
 s=s.replace('state[5]*m,5,4000','state[5]*m,.85,4000').replace('dy*.005,-.065','dy*.005,-.45')
 assert "['" in s and '檐下灯笼' in s and '屋顶圆窗' in s and ',35,27,' in s
 Path('page14.html').write_text(s,'utf8')
 return s
if __name__=='__main__':
 s=template()
 old=next(Path('v13').glob('*三维校园.html')).read_text('utf8')
 media=old.split('const media=',1)[1].split(';\nlet slide=',1)[0]
 assets=old.split('<script>',1)[1].split('</script>',1)[0]
 def url(f):return base64.b64encode(Path(f).read_bytes()).decode()
 atlas='reflections14.webp' if Path('reflections14.webp').exists() else 'reflections13.webp'
 s=s.replace('ATLAS_DATA','data:image/webp;base64,'+url(atlas)).replace('WEATHER_DATA','data:image/png;base64,'+url('weather11.png'))
 s=s.replace('/*THREE*/',assets).replace('DATAHERE',base64.b64encode(gzip.compress(Path('campus14.glb').read_bytes(),5)).decode()).replace('PHOTO_ARRAY',media)
 Path('campus14.html').write_text(s,'utf8')
 Path('before14.html').write_text(old[:old.index('const pix=')]+s[s.index('const pix='):],'utf8')
