"""Extract intact V17 specimen meshes, instance along planned avenues and batch for the viewer."""
from pathlib import Path
import sys,random,math
exec(Path('qa4.py').read_text('utf-8-sig').replace("(root/'DawuCampus.glb')","Path('v17/DawuCampus.glb')").split('tri=0')[0])
trees=next(m for m in doc['meshes'] if m['name'].startswith('15 '))
prim={p['material']:p for p in trees['primitives']}
attrs={k:{n:array(t) for n,t in p['attributes'].items()} for k,p in prim.items()}
faces={k:array(p['indices']).reshape(-1,3) for k,p in prim.items()}
old=json.loads(Path('layout17.json').read_text())
src=old['trees']['15'];total=len(src)
v=attrs[0]['POSITION']
begin=np.flatnonzero(np.diff(np.r_[0,(v[:,1]<-.005).astype(int)])==1)
sizes=np.diff(np.r_[begin,len(v)])
assert len(sizes)==408
crowns=np.where(sizes<=304,1,np.where(sizes<=456,2,3))
def leafsize(n):
 r=src[n][2]/.093
 return sum(49 if r*base*1.04>2.55 else 40 for base in [1,.68,.60][:crowns[n]])*4
starts={0:begin,6:np.arange(total)*28,10:np.cumsum([0]+[leafsize(i) for i in range(total)])[:-1],24:np.arange(total)*192,25:np.arange(total)*108}
assert sum(map(leafsize,range(total)))==len(attrs[10]['POSITION'])
slices={k:np.searchsorted(q,np.r_[starts[k],len(attrs[k]['POSITION'])]) for k in starts for q in [faces[k].min(1)]}
for k in slices:
 for n in range(total):
  ix=faces[k][slices[k][n]:slices[k][n+1]]
  assert ix.min()==starts[k][n] and ix.max()<(starts[k][n+1] if n<total-1 else len(attrs[k]['POSITION'])),(k,n)
def specimen(n):
 out={}
 x,z,r,bottom,top=src[n]
 for k in prim:
  if k==19:
   # V17 per-tree modules in the original Blender draw order
   chunks=[];j=0
   for count in [224,72,332,14]:
    chunks.append(faces[19][j+n*count:j+(n+1)*count]);j+=count*total
   indices=np.concatenate(chunks)
  else:indices=faces[k][slices[k][n]:slices[k][n+1]]
  ids,inv=np.unique(indices.ravel(),return_inverse=True)
  entry={m:q[ids].copy() for m,q in attrs[k].items()}
  entry['POSITION']-=[x,0,z];entry['ix']=inv.astype(np.uint32).reshape(-1,3)
  p=entry['POSITION']
  assert np.max(np.linalg.norm(p[:,[0,2]],axis=1))<r/.093*1.99,(n,k)
  out[k]=entry
 return out
rng=random.Random(1805)
rows=json.loads(Path('rows18.json').read_text())
# Select full crowns with a high clear stem and a similar profile in each row.
candidates=[i for i,(x,z,r,b0,h) in enumerate(src) if 2.7<r/.093<3.88 and 2.78<(h-.1)/.56/(r/.093)<3.51 and crowns[i]==3]
rng.shuffle(candidates)
protos={i:specimen(i) for i in candidates[:42]}
print('Tree templates',len(protos))
assert len(protos)>10
archive={};dims={}
for i,q in protos.items():
 for k,m in q.items():
  for attr,arr in m.items():archive[f'{i}_{k}_{attr}']=arr
 dims[i]=(src[i][2]/.093,q[10]['POSITION'][:,1].max().item())
np.savez('templates18.npz',**archive)
batch={k:{a:[] for a in [*attrs[k],'ix']} for k in prim}
sizes={k:0 for k in prim}
plants=[];old['trees']['15']=[]
for j,(x,z,r,h,tag) in enumerate(rows):
 i=rng.choice(list(protos));r0,h0=dims[i]
 w=r/r0;up=h/h0;angle=rng.uniform(-math.pi,math.pi)
 c=math.cos(angle);s=math.sin(angle)
 rot=np.array([[c,0,-s],[0,1,0],[s,0,c]],np.float32)
 scale=np.array([w,up,w],np.float32)
 plants.append([i,x,z,angle,w,up,tag])
 old['trees']['15'].append([x,z,src[i][2]*w,.1*up,src[i][4]*up])
 for k,m in protos[i].items():
  for key,values in m.items():
   if key=='ix':values=values+sizes[k]
   if key=='POSITION':values=values*scale@rot.T+np.array([x,0,z],np.float32)
   if key=='NORMAL':
    values=(values/scale)@rot.T
    values/=np.linalg.norm(values,axis=1)[:,None]
   batch[k][key].append(values)
  sizes[k]+=len(m['POSITION'])
Path('plants18.json').write_text(json.dumps(plants,ensure_ascii=False),'utf8')
Path('layout18.json').write_text(json.dumps(old),'utf8')
replacements={}
for k,m in batch.items():
 for attr,rows0 in m.items():
  a=np.concatenate(rows0)
  idx=prim[k]['indices'] if attr=='ix' else prim[k]['attributes'][attr]
  ac=doc['accessors'][idx]
  ac['count']=a.size if attr=='ix' else len(a)
  if attr=='POSITION':ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  replacements[ac['bufferView']]=a.tobytes()
data=bytearray()
for i,view in enumerate(doc['bufferViews']):
 start=view['byteOffset'];nbytes=view['byteLength']
 raw=replacements[i] if i in replacements else b[off+start:off+start+nbytes]
 view.update(byteOffset=len(data),byteLength=len(raw));data.extend(raw);data.extend(bytes(-len(data)%4))
doc['buffers'][0]['byteLength']=len(data)
doc['asset']['generator']='Dawu Campus V18 | V17 tree instances'
meta=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode();meta+=b' '*(-len(meta)%4)
with Path('campus18.glb').open('wb') as f:
 f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(data),len(meta),b'JSON'));f.write(meta);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
print('V18',len(plants),len(data))
