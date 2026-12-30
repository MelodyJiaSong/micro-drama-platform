"""可移动小型云台的连续净空，按最终求值网格验证。只存勘景数据。"""
from pathlib import Path
import sys,math,hashlib,json,itertools,collections
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from through import world,V,bpy
def digest(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
read=lambda q:json.loads(q.read_bytes())
def measure(folder,site):
 path=folder/(site+'_689.blend');id=digest(path)
 layout=digest(folder/(site+'_layout.json'))
 bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
 scene=bpy.context.scene
 assert scene.name==site
 spatial,names=world(scene,True)
 jobs=[];references={}
 def get(field):
  q=folder/(site+'_'+field+'.json')
  body=read(q)
  assert body['project']==id and body['layout']==layout
  references[q.name]=digest(q)
  return body
 for name,m in get('through')['measurements'].items():
  jobs.append(('through',name,m['trace']))
 for k in ('bed','store','lower','annex','kitchen','loft','middle','west','sickbed','hall','inn','branch'):
  series=get('blocking_sickbed' if k=='sickbed'else 'actor_'+k)['trace']
  for desc,g in itertools.groupby(series,key=lambda x:x[0]):
   rows=[row[1:4]if k=='sickbed'else row[2:5]for row in g]
   pts=[pt for pt,_ in itertools.groupby(rows)]
   if len(pts)<2:continue
   assert max(math.dist(a,b)for a,b in itertools.pairwise(pts))<.19,(desc,k,pts[:2])
   jobs.append((k,desc,pts))
 out=[];radius=.16;pitch=.02
 for origin,name,points in jobs:
  dist=sum(math.dist(a,b)for a,b in itertools.pairwise(points))
  if dist<.15:continue
  centres=[V(points[0])]
  for p0,p1 in itertools.pairwise(points):
   steps=max(1,math.ceil(math.dist(p0,p1)/pitch))
   centres.extend(V(p0).lerp(V(p1),j/steps)for j in range(1,steps+1))
  max_step=max((b-a).length for a,b in itertools.pairwise(centres))
  assert max_step<pitch+.0001
  spans=[]
  for h in [1.24,1.50,1.74]:
   best=1e9
   for i,pt in enumerate(centres):
    pos=pt+V((0,0,h))
    hit,normal,tri,clearance=spatial.find_nearest(pos)
    assert tri is not None and clearance>=0
    if clearance<best:
     best=clearance
     sample=dict(index=i,camera=list(pos),contact=list(hit),near=names[tri])
   # Distance to a fixed surface is 1-Lipschitz, so subtract half the
   # maximum sample interval and a 0.1 mm floating-point allowance.
   safe=best-max_step*.5-.0001
   spans.append(dict(height=h,headRadius=radius,closest=round(best,6),minFree=math.floor(1e5*(safe-radius))/1e5,clear=safe>radius,**sample))
  row=dict(origin=origin,name=name,start=points[0],end=points[-1],metres=round(dist,4),maxStep=max_step,samples=len(centres),heights=spans)
  if origin=='through':row['trace']=points
  if not all(q['clear']for q in spans):print('LIMIT',origin,name,[(q['height'],q['minFree'],q['near'])for q in spans],flush=True)
  out.append(row)
 assert len([r for r in out if r['origin']=='through'])==21 and len({r['origin']for r in out})==13
 assert digest(path)==id and all(digest(folder/n)==sha for n,sha in references.items())
 results=dict(instance=site,project=id,layout=layout,program=digest(Path(__file__)),sources=references,triangles=len(names),headRadius=radius,step=pitch,paths=out,scope='沿走位折线量取封闭球形小云台的机身边界，拐角先停再变向。转场和室外补景独立列出。未测试脚架、操作员、对焦、视觉构图或负重运动。',method='对每段细分，逐点查到最近三角面的距离，减相邻采样最大步长的一半，另留 0.1 mm 浮点余量。只按已列高度和路线使用。')
 file=folder/(site+'_camera_clearance.json')
 if file.exists():assert read(file)==results
 else:file.write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n','utf8')
 print('MEASURED',site,len(out),'paths',sum(x['samples']*3 for x in out),'samples',[(h,sum(q['heights'][i]['clear']for q in out),min(q['heights'][i]['minFree']for q in out))for i,h in enumerate((1.24,1.5,1.74))],flush=True)
v,k=sys.argv[sys.argv.index('--')+1:]
measure(base/v,k)

