from pathlib import Path
import bpy,sys,hashlib,numpy as np,json
wd=Path(__file__).resolve().parent
old='--check' not in sys.argv
bpy.ops.wm.open_mainfile(filepath=str(wd/'v17'/'大悟一中-V17.blend' if old else wd/'campus18.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
def state(o):
 a=[list(q) for q in o.matrix_world]
 if o.type!='MESH':return a
 d=o.data;v=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',v)
 i=np.empty(len(d.loops),np.int32);d.loops.foreach_get('vertex_index',i)
 return [a,hashlib.sha256(v.tobytes()+i.tobytes()).hexdigest()]
snap={o.name:state(o) for o in s.objects if not (o.name.startswith('15 ') and o.type=='MESH')}
p=wd/'existing18.json'
if old:
 p.write_text(json.dumps(snap),'utf8')
 for o in s.objects:
  if o.name.startswith('15 '):
   print(o.name,o.type,o.parent and o.parent.name,o.location[:],o.users_collection[0].name)
   if o.type=='MESH':
    print(len(o.data.vertices),o.data.color_attributes.keys(),[(m.name,[(a.type,a.layer_name) for a in m.node_tree.nodes if a.type=='VERTEX_COLOR']) for m in o.data.materials][:6])
else:
 orig=json.loads(p.read_text('utf8'))
 for name,v in orig.items():assert snap[name]==v,name
 print('Preserved all non-tree objects:',len(orig))
 assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
 if '--proof' in sys.argv:
  s.render.resolution_percentage=50;s.cycles.samples=6;s.cycles.max_bounces=3;s.cycles.use_denoising=True
  s.render.filepath=str(wd/'proof18.png');bpy.ops.render.render(write_still=True)
print('objects',len(s.objects))
