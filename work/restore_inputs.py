"""Restore derivative build inputs on demand. Never replace work in progress."""
from pathlib import Path
import shutil,zipfile,sys
work=Path(__file__).resolve().parent
root=work.parent
bundle=root/'01_模型与发布'
def write(src,out):
 if out.exists():return
 out.parent.mkdir(exist_ok=True,parents=True)
 with src as f,out.open('xb') as dst:shutil.copyfileobj(f,dst)
 print(out.relative_to(work))
def main():
 write((root/'大悟一中 · 三维校园.html').open('rb'),work/'campus18.html')
 if '--video' in sys.argv:
  import subprocess
  for directory,module in [('reel18','shoot'),('wide18','render'),('short18','render')]:
   subprocess.run([sys.executable,'-X','utf8','-c',f'import {module};{module}.make()'],cwd=work/directory,check=True)
  return
 for orig,new in [('大悟一中-V18.blend','campus18.blend'),('DawuCampus.glb','campus18.glb'),('新旧效果对比.html','compare18.html'),('大悟一中-三维校园.zip','campus18.zip')]:
  write((bundle/orig).open('rb'),work/new)
 with zipfile.ZipFile(root/'03_历史版本'/'V17_校园景观与自由漫游.zip') as z:
  for name in ['大悟一中-V17.blend','DawuCampus.glb','大悟一中 · 三维校园.html','说明.txt']:
   write(z.open(name),work/'v17'/name)
if __name__=='__main__':main()
