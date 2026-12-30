import bpy,json,base64,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
base=here.parents[3]/'_internal'
root=base.parents[1]
def vec(v):return [round(x,5)for x in v]
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:]for p in o.data.polygons])
for row in json.loads((here/'身段.json').read_text('utf8')):
 k=row['id'];path=root/row['model'];bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 s=bpy.context.scene;rig=bpy.data.objects['动作骨架'];ob=bpy.data.objects
 active=sorted([o for o in s.objects if o.type=='MESH' and o.parent],key=lambda x:x.name)
 a=rig.animation_data.action
 assert a.asset_data and a['role']=='c2' and s.frame_end==row['frames']
 parts=[];bank={};data=[];pts=[];checks=[];ground=[];olds=[];vs=[]
 for o in active:
  m=o.data;m.calc_loop_triangles()
  bank[m.name]=[[vec(v.co)for v in m.vertices],[tuple(t.vertices)for t in m.loop_triangles]]
  parts.append([o.name,m.name,vec(o.active_material.diffuse_color[:3])])
 for f in range(1,s.frame_end+1):
  s.frame_set(f);B=rig.pose.bones
  data.append([o.matrix_world.copy() for o in active])
  pts.append([vec(B[n].head)for n in ['head','pelvis','foot.L','foot.R','grip.L','grip.R','fore.L','fore.R','shin.L','shin.R']])
  gs=[(round(min((o.matrix_world@v.co).z for v in o.data.vertices),5),o.name,f) for o in active]
  ground.append(min(gs))
  r={'frame':f,'ankles':pts[-1][2:4]}
  if k=='k152':
   r['tips']=[vec(ob['短戟'+su].matrix_world@V((0,.56,0)))for su in ('.L','.R')]
   r['gap']=[];r['shaft']=[];r['overlaps']=[]
   for z in ('.L','.R'):
    W=ob['缠柄'+z];M=W.matrix_world.inverted();t=tree(W)
    for j in range(5):
     o=ob['握指'+str(j)+z];r['gap'].append(round(min(t.find_nearest(o.matrix_world@v.co)[3] for v in o.data.vertices)*1000,4))
    r['shaft'].append(round((M@B['grip'+z].head).length*1000,5))
    for o in [ob['短戟'+z],ob['铜鐏'+z]]+[u for u in active if u.name.startswith('戟耳'+z)]:
     e=tree(o)
     for u in [ob[t]for t in ['head','chest','pelvis','thigh.L','thigh.R','arm.L','arm.R','fore.L','fore.R','短戟'+('.L' if z=='.R' else '.R')]]:
      if e.overlap(tree(u)):r['overlaps'].append([o.name,u.name])
  else:r['wrists']=round((B['palm.L'].head-B['palm.R'].head).length,6)
  checks.append(r)
 h=hashlib.sha256(path.read_bytes()).hexdigest()
 arr=np.array(data,dtype='<f4')[:,:,:3,:]
 assert np.isfinite(arr).all()
 unique=len({v.tobytes() for v in arr});print('unique',unique,flush=True);assert unique>=len(data)-2
 delta=np.linalg.norm(np.diff(np.array(pts),axis=0),axis=2)
 out=dict(hash=h,parts=parts,bank=bank,frames=s.frame_end,poses=base64.b64encode(arr.tobytes()).decode(),id=k)
 (base/'接触复排/读回'/(k+'.js')).write_text('loadPose('+json.dumps(out,ensure_ascii=False,separators=(',',':'))+')',encoding='utf8')
 marks=[(t.name,t.frame)for t in s.timeline_markers]
 name=a.name
 template=rig;rig=template.copy();rig.data=template.data.copy();s.collection.objects.link(rig)
 rig.animation_data_clear()
 for obj in active:
  obj.parent=rig
 template.animation_data_clear();bpy.data.actions.remove(a)
 import tempfile,shutil
 tmp=tempfile.TemporaryDirectory();cp=Path(tmp.name)/path.name;shutil.copy2(path,cp)
 with bpy.data.libraries.load(str(cp),link=False)as (source,target):
  target.actions=[name]
 tmp.cleanup()
 act=target.actions[0]
 rig.animation_data_create();rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
 err=0
 for i in range(s.frame_end):
  s.frame_set(i+1)
  err=max(err,np.max(np.abs(np.array([o.matrix_world.copy()for o in active])[:,:3,:]-arr[i])))
 assert err<1e-5
 report=dict(unique=unique,hash=h,marks=marks,action=name,frames=len(data),objects=len(active),ground=min(ground),transfer_error=float(err),maxstep=round(float(delta.max()),5),stepframe=int(delta.argmax()//10)+2,stepbone=int(delta.argmax()%10),trace=checks)
 (here/(k+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 print(k,min(ground),err,delta.max(),report['stepframe'])
 if k=='k152':print(checks[0],[(r['frame'],r['overlaps'])for r in checks if r['overlaps']][:4])
 else:print([checks[f-1]for f in (11,18,24,29)])
