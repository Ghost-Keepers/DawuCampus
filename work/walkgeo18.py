from pathlib import Path
import sys
sys.path.insert(0,'deps')
exec(Path('qa4.py').read_text('utf-8-sig').replace("(root/'DawuCampus.glb')","Path('campus18.glb')").split('tri=0')[0])
def geos():
 for m in doc['meshes']:
  for pr in m['primitives']:
   yield m['name'],pr['material'],array(pr['attributes']['POSITION'])[array(pr['indices']).reshape(-1,3)]
