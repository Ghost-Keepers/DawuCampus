from pathlib import Path
import json
from sites18 import views
keys=['GateRows','Left','Right','GateBack','Class','Field','Dorm','Admin','Plaza']
pairs=[(k,name,tip) for k,(name,*_),tip in zip(keys,views+[['广场路口']],['校门内侧双排树列，前方仍为开阔的白色广场。','沿喷水池侧的树列看向行政楼。','礼堂侧的行道树与对面五棵树相对。','从雕塑方向看校门内外。','教学楼间沿绿地排植，避开楼梯。','运动场北侧的成排乔木。','宿舍区道路和楼前绿化。','行政楼一侧新整理的林带。','树干均在铺装和路缘之外。'])]
def old_view():
 new=Path('campus18.html').read_text('utf8');old=Path('v17/大悟一中 · 三维校园.html').read_text('utf8')
 Path('before18.html').write_text(old[:old.index('const pix=')]+new[new.index('const pix='):],'utf8')
if __name__=='__main__':
 old_view()
 s=Path('render17.py').read_text('utf-8-sig')
 s=s[:s.index('views=')]+'views='+repr(dict(zip([str(i) for i in range(75,83)]+['31'],keys)))+'\n'+s[s.index('with sync_playwright'):]
 s=s.replace('campus17','campus18').replace('before17','before18').replace('v17shots','v18shots').replace('v17before','v18before').replace('count()==75','count()==83').replace("['--enable-unsafe-swiftshader'","['--enable-gpu','--use-angle=d3d11','--enable-unsafe-swiftshader'")
 exec(s)
