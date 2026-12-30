"""生成几何校核图所用的实际求值网格截线。只读整楼，米制，保留坐标和截面高度。"""
import sys,bpy,hashlib,json,time
import numpy as np
from pathlib import Path
from mathutils import Vector as V
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from body691 import mannequin
v=sys.argv[sys.argv.index('--')+1]
m=B/v
out=m/'sections741'
out.mkdir(exist_ok=True)
def digest(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def extract(k):
 project=m/(k+'_689.blend')
 sign=digest(project); stamp=digest(Path(__file__))
 data=out/(k+'.npz')
 summary=out/(k+'.json')
 if summary.exists():
  d=json.loads(summary.read_bytes())
  assert sign==d['project'] and digest(data)==d['file'] and stamp==d['code']
  return
 assert json.loads((m/(k+'_daylight.json')).read_bytes())['project']==sign
 bpy.ops.wm.open_mainfile(filepath=str(project),use_scripts=False)
 scene=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
 assert k==scene.name
 heights=np.array([.185,.411,.763,1.055,1.353,1.747,2.083],np.float64)
 planes=np.concatenate([heights,heights+3.6])
 sections=[[]for _ in planes];objs=0;total=0;active=0
 # 包围只用于剔除绘图范围以外的物体。对实际三角形逐边插值，避免按外接框绘制门洞及树冠。
 for ob in scene.objects:
  if ob.type not in ('MESH','CURVE','SURFACE')or ob.hide_render or ob.hide_viewport:continue
  objs+=1;o=ob.evaluated_get(dg);mx=o.matrix_world
  points=[mx@V(p)for p in o.bound_box]
  if any(min(p[i]for p in points)>hi or max(p[i]for p in points)<lo for i,(lo,hi) in enumerate([(-18,21),(-65,8),(.18,5.70)])):continue
  low=min(p.z for p in points);high=max(p.z for p in points)
  ids=np.where((planes>=low-1e-5)&(planes<=high+1e-5))[0]
  if not len(ids):continue
  geo=o.to_mesh()
  try:
   if not len(geo.loop_triangles):continue
   active+=1; total+=len(geo.loop_triangles)
   xyz=np.empty((len(geo.vertices),3),np.float32)
   geo.vertices.foreach_get('co',xyz.ravel())
   mat=np.asarray(mx,dtype=np.float64)
   world=xyz@mat[:3,:3].T+mat[:3,3]
   tris=np.empty((len(geo.loop_triangles),3),np.int32)
   geo.loop_triangles.foreach_get('vertices',tris.ravel())
   ranges=world[tris,2]
   top=ranges.max(axis=1);bot=ranges.min(axis=1)
   for idx in ids:
    z=planes[idx]
    relevant=tris[(bot<=z)&(top>z)]
    if not len(relevant):continue
    a=world[relevant];b=a[:,[1,2,0]]
    crossed=(a[:,:,2]>z)!=(b[:,:,2]>z)
    pa=a[crossed];pb=b[crossed];u=((z-pa[:,2])/(pb[:,2]-pa[:,2]))[:,None]
    seg=(pa[:,:2]+u*(pb[:,:2]-pa[:,:2])).reshape(-1,2,2)
    seg=seg[(np.abs(seg[:,0]-seg[:,1]).max(axis=1)>.00002)]
    if len(seg):sections[idx].append(seg.astype(np.float32))
  finally:o.to_mesh_clear()
  if active%4000==0:print('section',k,active,total,flush=True)
 arrays={f'cut{i}':np.concatenate(g)for i,g in enumerate(sections)}
 assert all(np.isfinite(a).all() and len(a)>500 for a in arrays.values())
 counts={key:len(rows)for key,rows in arrays.items()}
 verts,faces,_,_=mannequin(0,0,0,0,0,0)
 vtx=np.asarray([list(p)for p in verts],np.float32)
 assert 1.75<vtx[:,2].max()-vtx[:,2].min()<1.79
 faces=np.asarray([(tri[0],tri[j],tri[j+1])for tri in faces for j in range(1,len(tri)-1)],np.int32)
 arrays.update(vertices=vtx,triangles=faces,z=planes)
 np.savez_compressed(data,**arrays)
 assert digest(project)==sign
 doc=dict(site=k,code=stamp,actor=digest(B/'body691.py'),project=sign,layout=digest(m/(k+'_layout.json')),file=digest(data),objects=objs,sliced=active,triangles=total,heights=list(planes),segments=counts,scope='合并显示两个楼层各 7 个水平截面。线条用于定位，通行性另以同版静态测量为准。')
 summary.write_text(json.dumps(doc,indent=2,ensure_ascii=False),'utf8')
 print('saved',k,counts,flush=True)
for key in ('yuhang','yuhang_after'):extract(key)

