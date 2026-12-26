from pathlib import Path
import numpy as np,json,struct,zipfile
root=Path('..')
b=(root/'DawuCampus.glb').read_bytes()
magic,version,size,jlen,t=struct.unpack_from('<4sIII4s',b)
assert magic==b'glTF' and version==2 and size==len(b)
doc=json.loads(b[20:20+jlen]);off=28+jlen
assert doc['buffers'][0]['byteLength']==len(b)-off
def array(index):
 a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']]
 k={'VEC3':3,'VEC4':4,'SCALAR':1,'VEC2':2}[a['type']]
 dt={5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']]
 assert v['byteLength']==a['count']*k*np.dtype(dt).itemsize and v['byteOffset']%4==0
 return np.frombuffer(b,dtype=dt,offset=off+v['byteOffset'],count=a['count']*k).reshape(-1,k)
tri=0
for m in doc['meshes']:
 for pr in m['primitives']:
  a=pr['attributes'];pos=array(a['POSITION']);co=array(a['COLOR_0']);idx=array(pr['indices'])
  assert np.isfinite(pos).all() and len(pos)==len(co) and idx.max()<len(pos) and len(idx)%3==0
  ac=doc['accessors'][a['POSITION']]
  assert np.allclose(pos.min(0),ac['min']) and np.allclose(pos.max(0),ac['max'])
  if pr['material']:
   uv=array(a['TEXCOORD_0']);assert len(uv)==len(pos) and np.isfinite(uv).all()
   assert 'baseColorTexture' in doc['materials'][pr['material']]['pbrMetallicRoughness']
  tri+=len(idx)//3
for img in doc['images']:
 k=off+doc['bufferViews'][img['bufferView']]['byteOffset']
 assert b[k:k+8]==b'\x89PNG\r\n\x1a\n'
print('GLB verified',len(doc['meshes']),tri,len(doc['images']))

