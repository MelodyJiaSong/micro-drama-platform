"""复开勘景母版。用可见三角面的物理命中校验机位，不以相机名称代替取景。"""
from pathlib import Path
from collections import Counter
from mathutils import Vector as V
import bpy,sys,json,time,math
w=Path(__file__).parent
sys.path.insert(0,str(w))
from moonlib696 import digest,save
def inspect(v,k):
 p=w/v;cfg=p/(k+'.blend');layout=p/(k+'_map.json')
 spec=json.loads(layout.read_bytes())
 bpy.ops.wm.open_mainfile(filepath=str(cfg))
 s=bpy.context.scene
 bpy.context.view_layer.update()
 deps=bpy.context.evaluated_depsgraph_get()
 output={};bad=[];start=time.time()
 for card,d in spec.items():
  for label,r in d['views'].items():
   if label=='default':
    assert {a:b for a,b in r.items() if a!='camera'}=={a:b for a,b in d['views']['front'].items() if a!='camera'};continue
   o=s.objects[r['camera']];matrix=o.matrix_world;rot=matrix.to_3x3();eye=matrix.translation
   front=rot@V((0,0,-1))
   assert front.dot((V(r['target'])-eye).normalized())>.99999 and (V(r['eye'])-eye).length<.0001
   span=r['span'];sy=r['ratio'];z=r['near']
   def shoot(x,y):
    local=V((x,sy*y,0))
    if span:
     origin=eye+rot@(local*span)+front*z;direct=front
    else:
     delta=rot@(local*(36/r['lens']))+front
     origin=eye+delta*z;direct=delta.normalized()
    ok,pt,_,_,ob,_=s.ray_cast(deps,origin,direct,distance=248)
    if not ok:return ('-','-',249.)
    return (ob.get('part',''),ob.name.split('.')[0],round((pt-origin).length,4))
   field=[];close=[];parts=Counter();ids=Counter()
   for j in range(-5,6):
    for i in range(-9,10):
     a,b,h=shoot(i/19,j/11)
     field.append([i,j,a,b,h]);parts[a]+=1;ids[b]+=1
     if h<(.056 if card in ['pillclose'] else .157) and not span:close.append([i,j,b,h])
   centre=field[104]
   desc=dict(eye=[round(q,5)for q in eye],camera=o.name,span=span,lens=round(o.data.lens,4),near=z,rays=len(field),nearest=min(q[-1]for q in field),centre=centre,close=len(close),parts=dict(parts),matches=dict(ids),field=field)
   output[o.name]=desc
   if not span and (len(close)>6 or centre[-1]<.095):bad.append([o.name,len(close),centre])
   print(o.name,round(time.time()-start,2),centre[3:],len(close),parts.most_common(3),flush=True)
 save(p/'study'/(k+'_frames.json'),dict(instance=k,project=digest(cfg),layout=digest(layout),items=output,collisions=bad))
 print("CAMERA",k,len(output),bad,flush=True)
v,*items=sys.argv[sys.argv.index('--')+1:]
for k in items:inspect(v,k)

