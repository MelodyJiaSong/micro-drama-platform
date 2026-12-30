"""选择双手及板底能从同一个视点交代的实景角度。"""
from pathlib import Path
import sys,math,json,collections,random
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from handhold698 import *
def solve(v):
 d=root/v;fname=d/'yuhang_689.blend'
 data=json.loads((d/'yuhang_grip_v2.json').read_bytes())
 bpy.ops.wm.open_mainfile(filepath=str(fname),use_scripts=False);s=bpy.context.scene
 base=V((5,-.5,3.6))
 env,names,mob=spatial(s,base)
 h=s.objects[LID];c=h.matrix_world.copy()
 for t,i in [('touch',114),('lift',202),('crest',290)]:
  row=data['measures'][i];p=row['pose'];a=row['angle']
  spin=c@Matrix.Rotation(-radians(a),4,'X')@c.inverted()
  points,polys,tags,_,arms,touch=shape(base,p[:3],p[3],a,spin,True,True)
  actor=mesh_tree(points,polys)
  lid=mesh_tree([spin@v for v in mob[LID][0]],mob[LID][1])
  target={}
  for name in ['左掌围握','右掌托板','右袍袖','头部','左袍袖']:
   indices=sorted(set(v for j,x in enumerate(tags) if x==name for v in polys[j]))
   target[name]=[points[j]for j in indices[::2]]
  sets=[]
  left=target['左掌围握'];right=target['右掌托板'];center=sum([sum(z,V())/len(z)for z in [left,right,target['头部']]],V())/3
  # Pull the aim slightly to the raised palm.
  center=center.lerp(sum(right,V())/len(right),.27)
  for j in range(720):
   eye=base+V((rng.uniform(2.5,4.36),rng.uniform(4.54,6.27),rng.uniform(-1.21,-.14)if j<550 else rng.uniform(.20,1.26)))
   vector=center-eye;dist=vector.length
   if dist<.62 or dist>1.98:continue
   basis=vector.to_track_quat('-Z','Y').inverted()
   corners=[basis@(point-eye) for name,values in target.items()for point in values]
   if max(c.z for c in corners)>-.24:continue
   fraction=max(max(abs(pt.x/pt.z),abs(pt.y/pt.z)*16/9)for pt in corners)
   lens=min(44.,15.75/fraction)
   if lens<17.35:continue
   if not all(g.find_nearest(eye,.062)[0]is None for g in [env,lid,actor]):continue
   visibility={}
   for name in ['右掌托板','左掌围握','右袍袖','左袍袖','头部']:
    num=0;arr=target[name]
    for pt in arr:
     ray=pt-eye;length=ray.length
     if all(g.ray_cast(eye,ray.normalized(),length-.001)[0]is None for g in [env,lid,actor]):num+=1
    visibility[name]=num/len(arr)
    if name=='右掌托板'and num<2:break
   if len(visibility)<5:continue
   r,l,e,b,h=visibility.values()
   score=r*1.9+l*1.45+min(r,l)*.76+e*1.01+b*.22+h*.17-.08*abs(lens-27)/10
   sets.append([score,list(eye-base),list(center-base),round(lens,3),visibility])
  best=sorted(sets,reverse=True)[:4]
  print(t,len(sets),best[:1],flush=True)
  (d/('access_proposal_'+t+'.json')).write_text(json.dumps(best,ensure_ascii=False,indent=1),'utf8')
rng=random.Random(11223)
solve(sys.argv[-1])

