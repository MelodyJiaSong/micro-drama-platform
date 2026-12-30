"""在只读整楼里复核全部语义锚点。保留原始布局及其摘要，提供可追溯的越界原点校正。"""
from pathlib import Path
import sys,bpy,hashlib,json,math
import numpy as np
args=sys.argv[sys.argv.index('--')+1:]
dr=Path(__file__).resolve().parent/args[0]
def sha(p):
 with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
for k in args[1:]:
 blend=dr/(k+'_689.blend');layout=dr/(k+'_layout.json')
 bpy.ops.wm.open_mainfile(filepath=str(blend))
 fixture=json.loads(layout.read_bytes());results={};overrides={};summary=[]
 dg=bpy.context.evaluated_depsgraph_get()
 for room,info in fixture.items():
  coords=results[room]={}
  for label,(name,x,y,z) in info['anchors'].items():
   a=bpy.data.objects[name]
   ob=a.evaluated_get(dg)
   m=ob.to_mesh()
   arr=np.empty(len(m.vertices)*3,dtype=np.float32)
   m.vertices.foreach_get('co',arr)
   arr=arr.reshape(-1,3).astype(float)
   ob.to_mesh_clear()
   mat=np.array(ob.matrix_world)
   arr=arr@mat[:3,:3].T+mat[:3,3]
   lo=arr.min(axis=0);hi=arr.max(axis=0)
   point=np.array([x,y,z],float)
   centre=(lo+hi)/2
   assert len(arr)>=3 and np.isfinite(arr).all(),(k,room,label)
   offset=float(np.linalg.norm(np.maximum(np.maximum(lo-point,point-hi),0)))
   coord=coords[label]=dict(name=name,origin=point.tolist(),lo=lo.round(6).tolist(),hi=hi.round(6).tolist(),centre=centre.round(6).tolist(),n=len(arr),error=round(offset,6))
   if offset>.05:
    overrides.setdefault(room,{})[label]=[name,*centre.round(5).tolist()]
    print('OVERRIDE',k,room,label,name,point,'-->',centre.round(5),round(offset,4))
  summary.append((room,len(coords)))
 print('ANCHORS',k,summary)
 target=dr/(k+'_anchors.json')
 data=dict(project=sha(blend),layout=sha(layout),anchors=results,overrides=overrides)
 if target.exists():assert data==json.loads(target.read_bytes())
 else:target.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
