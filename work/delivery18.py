from pathlib import Path
import hashlib,zipfile
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=Path('../01_模型与发布')
def output(f):return (p.parent if f=='大悟一中 · 三维校园.html' else p)/f
for f,g in [('大悟一中-V18.blend','campus18.blend'),('大悟一中 · 三维校园.html','campus18.html'),('DawuCampus.glb','campus18.glb'),('新旧效果对比.html','compare18.html'),('大悟一中-三维校园.zip','campus18.zip')]:
 assert h(output(f))==h(Path(g))
 print(f,output(f).stat().st_size)
with zipfile.ZipFile(p/'大悟一中-三维校园.zip') as z:
 assert len(z.namelist())==14
 for name in z.namelist():assert h(output(name))==hashlib.sha256(z.read(name)).hexdigest()
print('All published files verified')
