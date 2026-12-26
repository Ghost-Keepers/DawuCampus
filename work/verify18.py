from pathlib import Path
import base64,gzip,json,numpy as np,struct
exec(Path('qa4.py').read_text('utf-8-sig').replace("(root/'DawuCampus.glb')","Path('campus18.glb')").replace("if pr['material']:","if 0<pr['material']<19 or pr['material']>=24:"))
orig=Path('v17/DawuCampus.glb').read_bytes()
len0=struct.unpack_from('<I',orig,12)[0];old=json.loads(orig[20:20+len0])
for attr in ['nodes','materials','images','textures','scenes','meshes','samplers']:assert doc[attr]==old[attr]
changed=set()
for i,(v0,v1) in enumerate(zip(old['bufferViews'],doc['bufferViews'])):
 o=28+len0+v0['byteOffset'];p=off+v1['byteOffset']
 if orig[o:o+v0['byteLength']]!=b[p:p+v1['byteLength']]:changed.add(i)
avenue=next(m for m in doc['meshes'] if m['name'].startswith('15 '))
permitted={doc['accessors'][a]['bufferView'] for p in avenue['primitives'] for a in [p['indices'],*p['attributes'].values()]}
assert changed==permitted
print('Other 48 GLB groups, nodes, textures and original materials unchanged.')
trees=json.loads(Path('layout18.json').read_text())['trees']
trees0=json.loads(Path('layout17.json').read_text())['trees']
assert all(trees[k]==trees0[k] for k in trees if k!='15')
plants=json.loads(Path('plants18.json').read_text('utf8'))
clear=np.load('clear18.npy')
grid=np.load('walkfloor18.npy')
assert sum(map(len,trees.values()))==705
for n,(i,x,z,t,w,h,tag) in enumerate(plants):
 assert clear[int((z+240)*4),int((x+260)*4)]
 assert not grid[round((z+240)*8),round((x+260)*8)],n
 assert all(np.hypot(x-u,z-v)>4.45 for j,u,v,*_ in plants[:n])
for s in range(2):
 for i in range(4):
  x,z=plants[5*s+i][1:3];a,d=plants[5*s+i+1][1:3];assert abs(np.hypot(a-x,d-z)-6.4)<.0001
print('All new trees on grass and in collision grid, spacing verified')
data=Path('campus18.html').read_bytes()
assert gzip.decompress(base64.b64decode(data.split(b"const data='",1)[1].split(b"';",1)[0]))==b
for k in ['reflections18.webp','walkmap18.webp','walkgrid18.gz']:assert base64.b64encode(Path(k).read_bytes()) in data
print('Model, reflections, map and walk grid verified')
