"""逍遥卧房。实测窗扇开闭与交叉遮挡。三屉柜、低格盘的操作余量，保持布景不动。"""
import json,math,sys,collections
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from handhold698 import *
def main(ver,key,stamp):
 d=root/ver;src=d/(key+'_689.blend');sig=digest(src)
 layout=digest(d/(key+'_layout.json'));slot=json.loads((d/'yuhang_slot.json').read_bytes())
 base=V(slot['origin']);hbase=base+V((0,0,0))
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
 s=bpy.context.scene;bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 h=s.objects[LID];hc=h.matrix_world.copy()
 win=sorted([o for o in s.objects if '外推角'in o],key=lambda q:q.matrix_world.translation.x)
 assert len(win)==4
 child={ob:i for i,w in enumerate(win)for ob in w.children_recursive}
 groups=collections.defaultdict(lambda:[[],[],[]])
 chest={'抽屉','抽屉面心','铜花片','提环插销','铜环'}
 helper=collections.defaultdict(list)
 for obj in s.objects:
  if obj.hide_render or obj.hide_viewport or obj.type not in {'MESH','CURVE','SURFACE'}:continue
  ob=obj.evaluated_get(deps);mx=ob.matrix_world
  xyz=[mx@V(p)-base for p in ob.bound_box]
  within=lambda ranges:all(max(p[i]for p in xyz)>=l and min(p[i]for p in xyz)<=u for i,(l,u)in enumerate(ranges))
  north=within([(1.2,7.48),(5.16,7.784),(-.1,2.761)])
  west=within([(-.12,2.18),(1.3,5.02),(-.1,2.18)])
  if not north and not west:continue
  v,f=rigid(obj,deps)
  def collect(tag):
   verts,faces,names=groups[tag]
   n=len(verts);verts.extend(v);faces.extend(tuple(j+n for j in q)for q in f)
   names.extend([obj.name]*len(f));helper[tag].append(obj.name)
  nm=obj.name.split('.')[0].removeprefix('卧 · ')
  if north:
   if obj in child:collect('leaf'+str(child[obj]))
   elif obj==h:collect('panel')
   elif nm in ['窗枢承托','固定合页']:collect('hinge')
   else:collect('surround')
   if nm=='床榻':collect('bed')
  if west:
   collect('room')
   if nm in chest and obj.name.startswith('卧 · '):
    offset=sum(p.z-base.z for p in v)/len(v)
    i=round((offset-.238)/.266)
    assert 0<=i<3,(obj.name,i,offset)
    collect('draw'+str(i))
   elif not(obj.parent and '屉 · 选中后 G X 滑动' in obj.parent.name):collect('near')
   else:collect('trays')
   if nm in {'单人凳面','凳足','座撑','穿撑'}:collect('bench')
   if nm in {'贴地格盘','盘脚','盘耳','刻格面'}:collect('board')
 def bounds(g):return [[round(fun(v[j]-base[j]for v in groups[g][0]),6) for j in range(3)]for fun in (min,max)]
 def tree(g,mx=None):return mesh_tree(groups[g][0]if mx is None else [mx@p for p in groups[g][0]],groups[g][1])
 region={g:dict(box=bounds(g),triangles=len(f),count=len(helper[g]))for g,(v,f,n)in groups.items()}
 print('OBJECTS',[(g,len(a))for g,a in helper.items()],flush=True)
 print('HANDLES',[(k,helper[k])for k in ['draw0','draw1','draw2']],flush=True)
 assert all(len(helper['draw'+str(i)])==5 for i in range(3))
 assert len(helper['trays'])==21
 up=hc@Matrix.Rotation(-radians(88),4,'X')@hc.inverted()
 plate=[tree('panel'),tree('panel',up)]
 surrounding=tree('surround');hinge=tree('hinge')
 closed=[w.matrix_world.copy()for w in win]
 dev=[];hits=collections.Counter()
 sweep=[];pin=collections.Counter()
 for tick in range(157):
  deg=tick/2
  if tick in [0,1,2,6,40,78,112,156]:
   for w in win:w.rotation_euler.z=radians(math.copysign(deg,w['外推角']))
   bpy.context.view_layer.update()
  zone=[];setups=[]
  for j,w in enumerate(win):
   orig=closed[j];ang=radians(math.copysign(deg,w['外推角']))
   axis=orig@Matrix.Rotation(ang,4,'Z')@orig.inverted()
   if tick in [0,1,2,6,40,78,112,156]:
    error=max((w.matrix_world@V(pt)-axis@(orig@V(pt))).length for pt in [(0,0,0),(.76,0,0),(0,.83,.47)])
    dev.append([deg,j,error]);assert error<.00002
   name='leaf'+str(j);pts=[axis@v for v in groups[name][0]];bvh=mesh_tree(pts,groups[name][1])
   bound=[[fun(v[i]for v in pts)-base[i] for i in range(3)]for fun in (min,max)]
   faults={(groups[name][2][a],groups['surround'][2][b])for a,b in bvh.overlap(surrounding)}
   contacts={(groups[name][2][a],groups['hinge'][2][b])for a,b in bvh.overlap(hinge)}
   for k,other in enumerate(setups):
    if bvh.overlap(other):faults.add((name,'窗扇'+str(k)))
   for k,top in enumerate(plate):
    if bvh.overlap(top):faults.add((name,'暗板'+str(k)))
   setups.append(bvh);hits.update(faults);pin.update(contacts)
   zone.append(dict(bounds=bound,clashes=sorted(faults),hinge=sorted(contacts)))
  sweep.append([deg,zone])
 print('WINDOW',len(sweep)*4,'clashes',hits.most_common(10),'hinge',pin.most_common(6),flush=True)
 near=tree('near');drawers=[];interfere=collections.Counter()
 for i in range(3):
  n='draw'+str(i);slides=[]
  for j in range(51):
   q=j*.005;shift=Matrix.Translation(V((q,0,0)))
   panel=tree(n,shift)
   pairs={(groups[n][2][x],groups['near'][2][y])for x,y in panel.overlap(near)}
   interfere.update(pairs);slides.append([q,sorted(pairs)])
  drawers.append(dict(parts=helper[n],slides=slides))
 print('DRAWER',interfere.most_common(9),flush=True)
 bench=region['bench']['box'];board=region['board']['box']
 rig=tree('room')
 # Hand-sized clearance envelope: sweep from the room toward each pull. Keep clear of drawer fronts.
 hands=[]
 for k,z in enumerate((.238,.504,.770)):
  scan=[]
  for j in range(51):
   center=base+V((.795+j*.005,4.002,z))
   t,_,ix,gap=near.find_nearest(center)
   scan.append([j,round(gap-.057,5),groups['near'][2][ix]])
  hands.append(scan)
 poses=[];contact=collections.Counter()
 paths=[[(1.796,2.5,.002,math.pi),(1.581,2.5,.002,math.pi)],
        [(1.795,2.5,.002,math.pi),(1.795,3.983,.002,math.pi),(1.388,3.983,.002,math.pi)]]
 for a,path in enumerate(paths):
  for start,end in zip(path,path[1:]):
   for j in range(61):
    pose=[mix(x,y,j/60)for x,y in zip(start,end)]
    loc=base+V(pose[:3]);verts,faces,parts,colors=body.mannequin(*loc,pose[3])
    tree1=mesh_tree(verts,faces)
    pairs=set((parts[i],groups['room'][2][q])for i,q in tree1.overlap(rig));contact.update(pairs)
    feet=[]
    for sign in (-1,1):
     p=loc+V((0,sign*.127,.06))
     obj=rig.ray_cast(p,-Z,.1)
     feet.append(round(obj[-1]-.06,5)if obj[0]else None)
    poses.append([a,pose,sorted(pairs),feet])
 print('STAND',len(poses),contact.most_common(10),[min(q[1]for q in scan) for scan in hands],flush=True)
 print('BOUNDS',bench,board,region['bed']['box'],region['draw0'],flush=True)
 assert digest(src)==sig
 result=dict(project=sig,layout=layout,instance=key,program=digest(Path(__file__)),actor=digest(root/'body691.py'),bounds=region,axes=dev,leaves=[q.name for q in win],motions=sweep,drawers=drawers,approach=poses,palm=hands,limits='四扇活窗从 0° 到 78° 逐半度采样，固接的五金另列。三屉柜为静态景片。平移测试包括屉面、拉环和固定件，只查操作余量，不把正面板当完整收纳盒。手部用半径 57 毫米的包络球，未按具体人手验证抓握。')
 out=d/(key+'_westrow_'+stamp+'.json');assert not out.exists()
 out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])
