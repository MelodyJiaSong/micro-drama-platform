import bpy,hashlib,json,sys,math
from pathlib import Path
from mathutils import Vector
base=Path(__file__).parent;root=base.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
result=[]
for r in json.loads((base/'asset_index.json').read_text(encoding='utf8')):
 k=r['key']
 if not k.startswith('bg'):continue
 f=root/r['path'];m=f/'planning'/(k+'.blend');jpg=f/(k+'_广角3D.jpg')
 bpy.ops.wm.open_mainfile(filepath=str(m),load_ui=False)
 s=bpy.context.scene;mesh=[o for o in s.objects if o.type=='MESH']
 assert s.name==r['name'] and s.camera and s['source_line']==r['anchor']
 path=Path(bpy.path.abspath(s.render.filepath)).resolve()
 assert path==jpg.resolve() and path.exists(),(k,path,jpg)
 assert all(o.type!='IMAGE' for o in s.objects)and not bpy.data.libraries
 assert all(len(o.data.vertices)>0 and len(o.data.polygons)>0 and len(o.data.materials)>0 for o in mesh)
 assert s.render.resolution_x==3200 and s.render.resolution_y==1800
 cam=s.camera
 bounds=[]
 for o in mesh:
  coords=[o.matrix_world@Vector(v)for v in o.bound_box]
  bounds.append([o.name]+[round(fn(row),4)for fn in (min,max)for row in zip(*coords)])
 result.append(dict(key=k,model=sha(m),image=sha(jpg),output=path.relative_to(root).as_posix(),camera=cam.location[:],rotation=cam.rotation_euler[:],mm=cam.data.lens,cameras=len([o for o in s.objects if o.type=='CAMERA']),objects=len(mesh),vertices=sum(len(o.data.vertices)for o in mesh),materials=len({m.name for o in mesh for m in o.data.materials}),bounds=bounds))
(base/'scene_qc.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('三维重新加载',len(result))
