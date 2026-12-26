from pathlib import Path
import shutil,base64,json,zipfile
root=Path('..')
from views18 import pairs
def src(folder,name):
 data=Path(folder,name+'.jpg').read_bytes()
 assert len(data)>50000
 return 'data:image/jpeg;base64,'+base64.b64encode(data).decode()
items=[[name,tip,src('v18before',key),src('v18shots',key)] for key,name,tip in pairs]
assert all(i[2]!=i[3] for i in items)
page=Path('compare12.py').read_text('utf-8-sig').split('page="""',1)[1].split('"""',1)[0]
page=page.replace('第 12 版','第 18 版').replace('第 11 版','第 17 版').replace('2000/1150','1800/1080').replace('建筑细节对比','Blender 精修对比').replace('ITEMS',json.dumps(items,ensure_ascii=False))
page=page.replace('188px','215px').replace('1.74','1.66')
Path('compare18.html').write_text(page,'utf8')
s=Path('v17/说明.txt').read_text('utf-8-sig')
s=s.replace('第 17 版 · 绿化、道路与广场','第 18 版 · 校门与校园行道树').replace('保留 V17 的模型与原布局','已同步更新，校舍和道路沿用 V17 的位置').replace('共 75 个预设','共 83 个预设')
s=s[:s.index('第 17 版浏览指南')]+"""第 18 版浏览指南
• 选择“校门内树列”查看正门内两侧各五棵的树列。两个方向的树位一一对应，株距约 6.4 米。选“入校林荫”“礼堂旁树列”近看，选“校门回望”看正门、雕塑、树列与门前空地。
• 选择“教学楼间树列”“运动场林带”“宿舍林荫道”“广场东林带”查看沿绿地整理的树列。第一人称漫游的小地图与树干碰撞已同步更新。
• 原行道树组 408 棵调整为 585 棵，其他区域保留 120 棵。全校共 705 棵。树位参考学校全景和卫星图安排，具体树数、树种、间距与高度为效果估算，未现场清点。
• 打开“新旧效果对比.html”，切换场景并拖动分隔线，对照 9 组 V17 与 V18 同机位画面。V18预览文件夹内为新版截图。

花坛与铺装
"""+s[s.index('• 在底部横向滚动视角栏'):s.index('在 Blender 中编辑')]+"""在 Blender 中编辑
• 打开“大悟一中-V18.blend”，制作版本为 Blender 5.3.1。按 Z 选择材质预览，按 F12 渲染当前相机。默认机位可看到校门内两侧的树列。
• 集合 11 有 65 个路段分组，可逐棵移动、旋转和缩放行道树。42 种树形共用网格，单独改某棵树的枝叶时请先设为单用户。集合 12 为 8 个新增相机。
• V18 从 V17 工程继续建模，仅替换第 15 组的行道树网格，其余 48 个 GLB 分组保留。Blender 与网页的光照和材质渲染有差异。手动修改 Blender 工程不会自动同步到已导出的离线网页。

"""+s[s.index('运动场、篮球场、喷泉、长廊与小亭\n'):]
s=s[:s.index('V17 预览图')]+'V18 预览图\n'+'\n'.join(k+'.jpg　'+n for k,n,_ in pairs)+'\n\n'+s[s.index('资料与精度\n'):]
Path('说明18.txt').write_text(s,'utf-8-sig')
files={'campus18.blend':'大悟一中-V18.blend','campus18.glb':'DawuCampus.glb','campus18.html':'大悟一中 · 三维校园.html','compare18.html':'新旧效果对比.html','说明18.txt':'说明.txt'}
for k,n,t in pairs:files[f'v18shots/{k}.jpg']=f'V18预览/{k}.jpg'
with zipfile.ZipFile('campus18.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for src,dest in files.items():
  z.write(src,dest,compress_type=zipfile.ZIP_STORED if src.endswith(('.blend','.jpg')) else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile('campus18.zip') as z:
 assert z.testzip() is None and len(z.namelist())==14
files['campus18.zip']='大悟一中-三维校园.zip'
for src,dest in files.items():
 out=(root if dest=='大悟一中 · 三维校园.html' else root/'01_模型与发布')/dest
 out.parent.mkdir(exist_ok=True)
 tmp=out.with_suffix(out.suffix+'.v18tmp')
 shutil.copyfile(src,tmp)
 tmp.replace(out)
 assert out.stat().st_size==Path(src).stat().st_size
shutil.copyfile('page18walk.html','page.html')
print('V18 ready',Path('campus18.zip').stat().st_size)

