"""余杭客栈柴房。逐级复核六级压木，另检上垛至穿楼取样首姿的体积。"""
from pathlib import Path
import sys,json,math,collections
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from through import V,bpy,BVHTree,digest
import body691 as body
def load(d,key):
 src=d/(key+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
 s=bpy.context.scene
 h=s.objects['暗板 · 提起（X 轴 −88°）'];h.rotation_euler.x=-math.radians(88)
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 verts=[];faces=[];names=[]
 for q in s.objects:
  if q.hide_render or q.hide_viewport or q.type not in {'MESH','CURVE','SURFACE'}:continue
  ob=q.evaluated_get(deps);mx=ob.matrix_world
  coords=[mx@V(v)for v in ob.bound_box]
  if any(max(v[i]for v in coords)<l or min(v[i]for v in coords)>u for i,(l,u)in enumerate(((6.85,10.5),(3.9,6.1),(-.14,5.6)))):continue
  mesh=ob.to_mesh()
  try:
   mesh.calc_loop_triangles();n=len(verts)
   verts.extend(mx@v.co for v in mesh.vertices)
   faces.extend(tuple(n+j for j in tri.vertices)for tri in mesh.loop_triangles)
   names.extend([q.name]*len(mesh.loop_triangles))
  finally:ob.to_mesh_clear()
 print(key,'LOCAL',len(names),'triangles',flush=True)
 return BVHTree.FromPolygons(verts,faces,all_triangles=True),names
def test(ver,key,stamp):
 d=root/ver;sig=digest(d/(key+'_689.blend'))
 proof=d/(key+'_aperture_first.json');ref=json.loads(proof.read_bytes())
 assert ref['project']==sig
 slot=json.loads((d/'yuhang_slot.json').read_bytes());base=V(slot['origin'])
 world,names=load(d,key)
 steps=[(4.668,.013),(4.35,.2675),(4.095,.4795),(3.794,.6915),(3.44,.9035),(3.025,1.1155),(2.57,1.3275)]
 y=5.416
 # Ball and arch require support. The heel may extend past a short board.
 def pad(x,z,side):
  points=[]
  for longitudinal in (-.077,-.04,0,.035,.073,.105,.14,.17):
   for width in (-.026,0,.026):
    cast=V((base.x+x-longitudinal,base.y+y-.127*side+width,z+.041))
    pt,nrm,idx,gap=world.ray_cast(cast,V((0,0,-1)),.24)
    ok=idx is not None and nrm.z>.82 and abs(gap-.041)<.0025
    points.append((longitudinal,width,names[idx]if pt else None,round(.041-gap,5)if pt else None,ok))
  return dict(points=points,core=sum(1 for offset,_,_,_,ok in points if ok and offset>=0),full=sum(1 for *_,ok in points if ok))
 contacts=collections.Counter()
 def inspect(index,side,verts,faces,parts):
  tree=BVHTree.FromPolygons(verts,faces)
  pairs=sorted(set((parts[j],names[k])for j,k in tree.overlap(world)))
  contacts.update(pairs)
  if pairs and len(history)<15:history.append([index,side,pairs[:6]])
  return pairs
 history=[];pads=[[pad(x,z,side)for side in (-1,1)]for x,z in steps]
 print('PADS',[[[v['core'],v['full']] for v in row]for row in pads],flush=True)
 trials=[]
 # Repeated short step ascent. Left-leading and right-leading. For each stride,
 # one leg is fixed while the other steps; knee from two rigid-length bones.
 def ease(x):return x*x*(3-2*x)
 for side in (-1,1):
  sample=[];peak=0;prev=None
  def pose(i,phase,footsteps,x,z,lean):
   nonlocal peak,prev
   feet={s:(x-fx,fz-z)for s,(fx,fz)in footsteps.items()}
   verts,faces,parts,_=body.mannequin(base.x+x,base.y+y,z+.003,math.pi,lean,footfalls=feet)
   pairs=inspect([i,phase,len(sample)],side,verts,faces,parts)
   step=max(((a-b).length for a,b in zip(verts,prev)),default=0.) if prev else 0.
   prev=verts;peak=max(peak,step)
   sample.append([i,phase,x,z,lean,footsteps,pairs,step])
  for i,((a,b),(x,z)) in enumerate(zip(steps,steps[1:]),1):
   run=a-x
   # (lead foot travel and rise, trailing foot travel and rise, pelvis advance and rise, bend)
   start=.0 if i==1 else .31
   end=.0 if i==6 else .31
   rows=[(0,0,0,0,0,0,start),(.0,z-b+.058,0,0,.19,0,.42),(.94,z-b+.055,0,0,.39,0,.43),(1,z-b,0,0,.46,0,.43),(1,z-b,.0,z-b+.052,.75,.62,.4),(1,z-b,.95,z-b+.042,.9,.89,.34),(1,z-b,1,z-b,1,1,end)]
   for j,(p,q)in enumerate(zip(rows,rows[1:])):
    size=55
    for part in range(0 if i==1 and not j else 1,size+1):
     f=ease(part/size)
     u,r,v,t,m,n,lean=[left+(right-left)*f for left,right in zip(p,q)]
     pose(i,j,{side:(a-run*u,b+r),-side:(a-run*v,b+t)},a-run*m,b+(z-b)*n,lean)
  trials.append(dict(leader=side,poses=sample,contacts=sum(bool(p[-2])for p in sample),maxVertexShift=peak))
  print('TEST',side,len(sample),peak,trials[-1]['contacts'],contacts.most_common(10),history[:2],flush=True)
 # Geometric bridge only. No support or grip asserted after lifting from the high tread.
 nodes=[[steps[-1][0],y,steps[-1][1]+.003-base.z,math.pi],[2.57,y,-2.1,math.pi],[2.767,5.642,-2.08,2.356],ref['paths'][1]['nodes'][0]]
 bridge=[]
 for j,(a,b)in enumerate(zip(nodes,nodes[1:])):
  size=max(1,math.ceil(math.dist(a[:3],b[:3])/.006),math.ceil(abs(a[3]-b[3])/.01))
  for t in range(int(bool(j)),size+1):
   config=[x+(z-x)*t/size for x,z in zip(a,b)]
   loc=base+V(config[:3])
   verts,faces,parts,_=body.mannequin(*loc,config[3])
   pairs=inspect([j,t],0,verts,faces,parts)
   bridge.append((j,config,pairs))
 print('LIFT',len(bridge),sum(bool(r[2]) for r in bridge),'faults',contacts.most_common(10),history[-1:],flush=True)
 assert digest(d/(key+'_689.blend'))==sig
 payload=dict(instance=key,project=sig,layout=ref['layout'],aperture=digest(proof),body=digest(root/'body691.py'),program=digest(Path(__file__)),localTriangles=len(names),origin=list(base),y=y,steps=steps,support=pads,runs=trials,entry=nodes,bridge=bridge,limits='左、右各先行一次。一级一并步。单脚在实物板面上的离散采样仅描述落脚，脚跟不作完全支撑的假定。柴垛上方离地至穿楼首姿仅检查体积，无攀爬支撑及受力。')
 name=d/(key+'_ascent_'+stamp+'.json')
 assert not name.exists()
 name.write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
if __name__=='__main__':test(*sys.argv[sys.argv.index('--')+1:])
