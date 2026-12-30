import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parent
old=(base.parent/'formation.py').read_text('utf8')
armset=old[old.index('cast='):old.index('target=root/')]
exec(armset)
def measure(p):
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
 s=bpy.context.scene
 rigs=[bpy.data.objects[l+' · '+c]for l,c in zip(stars,cast)]
 joints=[];dist=[[]for i in rigs];hands=[[]for i in rigs]
 for j,o in enumerate(rigs):
  assert o.animation_data.action.asset_data
  t=rigs[neighbors[j]]
  palm=next(ob for ob in o.children if ob.name.startswith('palm.L'))
  sides=[ob for ob in t.children if ob.name.startswith('关节.arm')]
  joints.append((palm,[(ob,BVHTree.FromPolygons([v.co for v in ob.data.vertices],[q.vertices[:]for q in ob.data.polygons]))for ob in sides]))
 for f in range(1,s.frame_end+1):
  s.frame_set(f)
  for j,(palm,grp)in enumerate(joints):
   hits=[]
   for ob,bvh in grp:
    inv=ob.matrix_world.inverted()@palm.matrix_world
    for pt in palm.data.vertices:
     x=inv@pt.co;v,n,_,d=bvh.find_nearest(x)
     hits.append(d if n.dot(x-v)>0 else -d)
   dist[j].append(min(hits))
   hands[j].append(tuple(rigs[j].pose.bones['palm.R'].head))
 global framegaps
 framegaps=dist
 return [[cast[i],cast[neighbors[i]],round(min(ds),5),round(max(ds),5),len(set(hands[i]))]for i,ds in enumerate(dist)]
ori=json.loads((base.parent/'formation.json').read_text(encoding='utf8'))
oldfile=base.parents[2]/ori['file']
before=measure(oldfile)
print('初版',before,flush=True)
def rebuild():
 src=old[:old.index('bpy.ops.wm.open_mainfile')]
 src=src.replace("root=Path(__file__).resolve().parents[2]","root=base.parents[2]").replace("Path(__file__).with_name('skills.json')","(base.parent/'skills.json')")
 src=src.replace("if target.exists():raise FileExistsError(target)","target=base/'k123.blend'")
 src=src.replace('origin=list(rig.children)','pts=[(.87*x,.87*y)for x,y in pts]\norigin=list(rig.children)')
 src=src.replace(' for f in range(1,97):',''' j2=neighbors[j];u2=pts[neighbors[j2]]
 angle=math.atan2(u2[1]-pts[j2][1],u2[0]-pts[j2][0])-phi
 shoulder=min([V((dist+.183*sg*cos(angle),.183*sg*sin(angle),.671))for sg in [-1,1]],key=lambda p:(p-V((.183,0,.671))).length)
 for f in range(1,97):''')
 src=src.replace("V((dist-.079,0,sh.z+.038))","shoulder+V((-.066,0,heights[j][f-1]))")
 src=src.replace('X*a-Z*.31','X*a+Z*.10')
 exec(compile(src,'七人合阵','exec'),globals())
heights=[[.087]*96 for _ in range(7)]
for trial in range(5):
 rebuild()
 test=measure(base/'k123.blend')
 print(trial,test,flush=True)
 for i,(_,__,lo,hi,_) in enumerate(test):
  for idx,delta in enumerate(framegaps[i]):heights[i][idx]-=max(-.032,min(.032,delta))
report=dict(before=before,after=test,hash=hashlib.sha256((base/'k123.blend').read_bytes()).hexdigest(),frames=96)
(base/'阵法读回.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
