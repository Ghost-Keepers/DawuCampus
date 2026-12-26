"""Continue V17 in Blender. Only replace the seven existing avenue tree batches."""
from pathlib import Path
import bpy,numpy as np,json,sys
from mathutils import Vector
wd=Path(__file__).resolve().parent
sys.path.insert(0,str(wd))
from sites18 import views
bpy.ops.wm.open_mainfile(filepath=str(wd/'v17'/'大悟一中-V17.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
assert len(s.objects)==383
def collection(name,parent):
 c=bpy.data.collections.new(name);parent.children.link(c);return c
grove=collection('11  V18 · 行道树与校门树列',s.collection)
cameras=collection('12  V18 · 树列机位',s.collection)
old=[ob for ob in s.objects if ob.type=='MESH' and ob.name.startswith('15 ')]
assert len(old)==7
mats=list(next(o for o in old if o.name=='15 · 林荫道与绿化').data.materials)
neutral=mats[0].copy();neutral.name='V18 · 树皮与根部'
mats.extend([neutral,bpy.data.materials['V17 · 混生草叶'],bpy.data.materials['V17 · 透光枝梢']])
for o in old:
 d=o.data
 bpy.data.objects.remove(o,do_unlink=True)
 if d.users==0:bpy.data.meshes.remove(d)
plants=json.loads((wd/'plants18.json').read_text('utf8'))
lib=np.load(wd/'templates18.npz')
types={};sections={}
def mesh(i):
 if i in types:return types[i]
 me=bpy.data.meshes.new('V18 · 乔木 %03d'%i)
 vs=[];fs=[];colors=[];uv=[];slots=[];idx=0
 for j,k in enumerate([0,6,10,19,25,24]):
  prefix=str(i)+'_'+str(k)+'_'
  p=lib[prefix+'POSITION'];v=p[:,[0,2,1]].copy();v[:,1]*=-1
  vs.append(v)
  triangles=lib[prefix+'ix'];fs.append(triangles+idx)
  idx+=len(v)
  slots.extend([j]*len(triangles))
  colors.append(lib[prefix+'COLOR_0'].astype('f')/255)
  if prefix+'TEXCOORD_0' in lib:
   u=lib[prefix+'TEXCOORD_0'];u[:,1]=1-u[:,1];uv.append(u)
  else:uv.append(np.zeros((len(v),2),np.float32))
  me.materials.append(mats[j])
 faces=np.vstack(fs)
 me.from_pydata(np.vstack(vs).tolist(),[],faces.tolist());me.update()
 me.polygons.foreach_set('material_index',np.array(slots,'i'))
 me.polygons.foreach_set('use_smooth',np.array([j in (1,3,4,5) for j in slots],bool))
 layer=me.uv_layers.new(name='UVMap')
 layer.data.foreach_set('uv',np.vstack(uv)[faces.ravel()].ravel())
 col=me.color_attributes.new('Color','FLOAT_COLOR','POINT')
 col.data.foreach_set('color',np.vstack(colors).ravel());me.update()
 types[i]=me;return me
for n,(i,x,z,angle,w,h,name) in enumerate(plants,1):
 if name not in sections:sections[name]=collection(name,grove)
 ob=bpy.data.objects.new('15 · %s %03d'%(name,n),mesh(i))
 ob.location=(x,-z,0);ob.rotation_euler.z=-angle;ob.scale=(w,w,h)
 ob['版本']=18;ob['树列']=name;sections[name].objects.link(ob)
for j,(label,eye,look,_) in enumerate(views):
 def conv(v):return Vector((v[0],-v[1],v[2]))
 cam=bpy.data.cameras.new(label);cam.lens=30;cam.clip_end=2000
 o=bpy.data.objects.new(f'{62+j} · {label}',cam);cameras.objects.link(o)
 o.location=conv(eye);o.rotation_euler=(conv(look)-conv(eye)).to_track_quat('-Z','Y').to_euler()
 if j==0:s.camera=o
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.camera=s.camera;a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.data.texts.new('V18 · 编辑说明').write('V17 续建。集合 11 以路段划分树列，每棵行道树均可独立移动、旋转和缩放。相同树型共享网格。单独改枝叶前，先将网格设为单用户。集合 12 为新增相机。')
print('Trees',len(plants),'sections',len(sections),'templates',len(types))
bpy.ops.wm.save_as_mainfile(filepath=str(wd/'campus18.blend'),compress=True)
