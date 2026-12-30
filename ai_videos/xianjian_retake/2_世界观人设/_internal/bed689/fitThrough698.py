"""暗口实测。以整楼原顶点复走暗板与替身体积路径，保留离散点和约束。只读，无角色、动画和渲染。"""
from pathlib import Path
import sys,json,math,collections,hashlib
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from through import V,bpy,BVHTree,digest,Matrix
import body691 as body
def test(version,key,stamp):
 d=root/version;src=d/(key+'_689.blend')
 project=digest(src);layout=digest(d/(key+'_layout.json'))
 slot=d/'yuhang_slot.json';ref=json.loads(slot.read_bytes())
 assert ref['project']==digest(d/'yuhang_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
 s=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get()
 h=s.objects['暗板 · 提起（X 轴 −88°）']
 base=V(ref['origin'])
 assert abs(h.rotation_euler.x)<.0001
 mobile={h,*h.children_recursive}
 closed=h.matrix_world.copy()
 def build(moving):
  verts=[];faces=[];names=[]
  for q in s.objects:
   if q.hide_render or q.hide_viewport or q.type not in {'MESH','CURVE','SURFACE'}:continue
   ob=q.evaluated_get(deps);mx=ob.matrix_world
   part=q in mobile
   if bool(part)!=moving:continue
   coords=[mx@V(v)-base for v in ob.bound_box]
   if not moving and any(max(v[i]for v in coords)<l or min(v[i]for v in coords)>u for i,(l,u) in enumerate(((1.75,3.74),(3.88,6.43),(-3.85,2.3)))):continue
   mesh=ob.to_mesh()
   try:
    mesh.calc_loop_triangles();n=len(verts)
    verts.extend(mx@v.co for v in mesh.vertices)
    faces.extend(tuple(n+j for j in tri.vertices)for tri in mesh.loop_triangles)
    names.extend([q.name]*len(mesh.loop_triangles))
   finally:ob.to_mesh_clear()
  return verts,faces,names
 room,faces,labels=build(False);panel,tri,tags=build(True)
 spatial=BVHTree.FromPolygons(room,faces,all_triangles=True)
 print('AREA',len(labels),'faces','PANEL',len(tri),set(tags),'origin',list(closed.translation),flush=True)
 def pose(angle):
  return closed@Matrix.Rotation(-math.radians(angle),4,'X')@closed.inverted()
 rotations=[]
 for j in [0,44,88]:
  h.rotation_euler.x=-math.radians(j);bpy.context.view_layer.update()
  diff=max((h.matrix_world@v-pose(j)@(closed@v)).length for v in map(V,h.bound_box))
  assert diff<.00001,(j,diff)
  rotations.append([j,diff])
 def moved(deg):
  mx=pose(deg);return [mx@v for v in panel]
 sweeps=[];all_contacts=collections.Counter()
 for i in [*range(177),*range(175,-1,-1)]:
  deg=i/2;verts=moved(deg)
  lid=BVHTree.FromPolygons(verts,tri,all_triangles=True)
  pairs=sorted(set((tags[j],labels[k])for j,k in lid.overlap(spatial)))
  all_contacts.update(pairs)
  sweeps.append([deg,pairs])
 print('LID',len(sweeps),all_contacts.most_common(13),flush=True)
 assert sweeps==sweeps[::-1]
 panel_up=moved(88)
 n=len(room);combined=BVHTree.FromPolygons(room+panel_up,faces+[tuple(n+i for i in f)for f in tri],all_triangles=True)
 names=labels+tags
 # Positions remain the same as the independently compared neutral volume stills.
 a,b,c=[row[1:] for row in ref['poses']]
 lift=[b[0],b[1],.128,b[3]]
 aside=[c[0],c[1],.128,c[3]]
 def sweep(seq,title):
  out=[];all_contacts=collections.Counter();shortest=[]
  for segment,(start,stop)in enumerate(zip(seq,seq[1:])):
   steps=max(math.ceil(math.dist(start[:3],stop[:3])/.008),math.ceil(abs(start[3]-stop[3])/.013),1)
   for i in range(1 if segment else 0,steps+1):
    params=[u+(v-u)*i/steps for u,v in zip(start,stop)]
    pos=base+V(params[:3])
    verts,faces,parts,_=body.mannequin(*pos,params[3])
    tree=BVHTree.FromPolygons(verts,faces)
    pairs=sorted(set((parts[j],names[k])for j,k in tree.overlap(combined)))
    all_contacts.update(pairs)
    near=min((hit[3],names[hit[2]],j) for j,p in enumerate(verts)if p.z>=pos.z+.183 and (hit:=combined.find_nearest(p))[2]is not None)
    out.append([segment,i,params,pairs,near]);shortest.append((near,len(out)-1))
  print(title,'COUNT',len(out),'CONTACTS',all_contacts.most_common(12),'closest',min(shortest),flush=True)
  return dict(label=title,nodes=seq,placements=out,hitPoses=sum(bool(r[3])for r in out),upperMin=min(shortest),mechanical=False)
 paths=[sweep([a,b,c],'两点之间直接插直线'),sweep([a,b,lift,aside,c],'竖直提升再横移至南沿并落地')]
 origin=base+V(a[:3]);rays=[]
 for point in [origin,origin+V((-.12,0,0)),origin+V((.12,0,0)),base+V(c[:3])]:
  hit=combined.ray_cast(point+V((0,0,.05)),V((0,0,-1)),4)
  rays.append((list(point),names[hit[2]]if hit[2]is not None else None,round(hit[3]-.05,4)if hit[0]else None))
 print('GROUND',rays,flush=True)
 data=dict(project=project,layout=layout,instance=key,reference=digest(slot),program=digest(Path(__file__)),body=digest(root/'body691.py'),room=len(labels),moving=len(tags),pivot=list(closed.translation),rotations=rotations,plate=sweeps,paths=paths,rays=rays,
 scope='顶点体积用指定的三姿定位，横移前抬高。离地阶段只测空间边界。它没有支点、受力或攀爬动力学信息。最近值只采靴口以上，穿插检查包含整个人形与衣袖。')
 assert digest(src)==project
 dst=d/(key+'_aperture_'+stamp+'.json')
 assert not dst.exists()
 dst.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
test(*sys.argv[sys.argv.index('--')+1:])

