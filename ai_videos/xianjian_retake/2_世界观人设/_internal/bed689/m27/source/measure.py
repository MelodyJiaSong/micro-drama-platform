from pathlib import Path
import sys,math,json,itertools,hashlib
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
grid=json.loads((w/'game/grid.json').read_bytes())
seen={tuple(v)for v in grid['seen']};blocked={tuple(v)for v in grid['blocked']}
assert len(seen)==132 and len(blocked)==55
def step(v):return ((v[0]-55)*.5,(-v[1]-14)*.5)
edges=[(p,(p[0]+dx,p[1]+dy)) for p in sorted(seen)for dx,dy in [(1,0),(0,1)] if (p[0]+dx,p[1]+dy) in seen]
def rect_dist(a,b,obj):
 x,y=zip(a,b)
 left,bot,z1,right,top,z2=obj[:6]
 return math.hypot(max(0,min(x)-right,left-max(x)),max(0,min(y)-top,bot-max(y)))
def sample_rect(s,evaluated):
 result=[]
 for obj in list(s.objects):
  if obj.type not in ('MESH','CURVE','SURFACE'):continue
  if obj.hide_render or obj.hide_viewport:continue
  o=obj.evaluated_get(evaluated)
  pts=[o.matrix_world@V(x)-BASE for x in o.bound_box]
  r=tuple(f(p[i] for p in pts)for f in (min,max)for i in range(3))
  x,y,z,a,b,c=r
  if x>7.8 or a<-.9 or y>6.65 or b< -1.88 or z>2.5 or c< -3.63:continue
  if obj.type=='MESH' and (obj.get('part') or a-x<1.2 or b-y<1.2):
   result.append((*r,obj.name,obj.get('part')));continue
  # Blender legacy CURVE bounds add 1m per axis. Use evaluated vertices, and separate disconnected elements in old building meshes.
  tmp=o.to_mesh()
  try:
   coords=[o.matrix_world@v.co-BASE for v in tmp.vertices]
   if not coords:continue
   if obj.type=='CURVE':
    groups=[coords]
   else:
    bm=bmesh.new();bm.from_mesh(tmp);bm.verts.index_update();pool=set(bm.verts);groups=[]
    while pool:
     v=pool.pop();stack=[v];group=[coords[v.index]]
     while stack:
      v=stack.pop()
      for e in v.link_edges:
       u=e.other_vert(v)
       if u in pool:pool.remove(u);stack.append(u);group.append(coords[u.index])
     groups.append(group)
    bm.free()
   for grp in groups:
    r=tuple(fn(pt[i]for pt in grp)for fn in (min,max)for i in range(3))
    x,y,z,a,b,c=r
    if x>7.8 or a<-.9 or y>6.65 or b< -1.88 or z>2.5 or c< -3.63:continue
    result.append((*r,obj.name,obj.get('part')))
  finally:o.to_mesh_clear()
 return result
def inspect(f,k):
 file=f/(k+'_689.blend')
 bpy.ops.wm.open_mainfile(filepath=str(file))
 s=bpy.context.scene
 issues=[]
 def req(cond,note):
  if not cond:issues.append(note)
 req(len(bpy.data.scenes)==1 and s.name==k,'实例场景名称')
 libs=[(lib.filepath,bool(lib.packed_file),hashlib.sha256(lib.packed_file.data).hexdigest()if lib.packed_file else None)for lib in bpy.data.libraries]
 req(len(libs)==2 and {x[2] for x in libs}=={digest(f/(n+'_module689.blend'))for n in ('bed','store')},'模块未打包或哈希不一致')
 layer=bpy.context.view_layer
 view=json.loads((f/(k+'_views.json')).read_bytes())
 lay=json.loads((f/(k+'_layout.json')).read_bytes())
 for card,l in lay.items():
  for tag,(n,*pt)in l['anchors'].items():req(s.objects.get(n)and (s.objects[n].location-V(pt)).length<.002,(card,tag,n))
  for name,a in l['views'].items():req(s.objects.get(a['camera'])and s.objects[a['camera']].type=='CAMERA',(card,name))
 pins=json.loads((f/'pins.json').read_bytes())
 for tag,(name,*pos)in pins.items():req((s.objects[name].location-V(pos)).length<.002,(tag,name,'锚点偏移'))
 for i in bpy.data.images:req(not(i.users and i.source=='FILE' and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).is_file()),('缺图',i.name))
 req(not any('棋子'in o.name or '棋局'in o.name or '小棋盘' in o.name for o in s.objects),'残留旧棋局')
 objs=sample_rect(s,bpy.context.evaluated_depsgraph_get())
 def is_block(o):return (o[2]<1.805 and o[5]>.05)
 row=[q for q in objs if is_block(q)]
 groups=('chest','bench','chair','bed','desk','shelf','scrolls','westwall','entry','north','corner')
 # origins and extents after evaluation, including bevel, slanted supports and cloth
 summary={}
 for key in groups:
  rr=[q for q in objs if q[-1]==key]
  summary[key]=dict(count=len(rr),bounds=[round(fn(q[i]for q in rr),4)for i,fn in enumerate((min,min,min,max,max,max))])
 minR=.18
 hits=[];narrow=[];minima=[]
 def distance(a,b):
  return min((rect_dist(a,b,o),o[6],o[7]or '')for o in row)
 def visit(a,b,x,y,kind):
  r,n,t=distance(x,y);minima.append((r,n))
  if r<minR-.0001:hits.append((kind,a,b,round(r,4),n))
  if r<.205:narrow.append((kind,a,b,round(r,4),n))
 for a in sorted(seen):visit(a,a,step(a),step(a),'cell')
 for a,b in edges:visit(a,b,step(a),step(b),'edge')
 # doorway and sharp turn are tested beyond where the gameplay unloads this map
 corridor=[(2.75,.50),(2.75,-.825),(.14,-.825),(-.56,-.825)]
 for a,b in zip(corridor,corridor[1:]):visit(a,b,a,b,'passage')
 req(not narrow,('卧房净距预警',narrow[:7]))
 req(not hits,('走位碰撞',hits[:6]))
 missed=[]
 block_hits=[]
 for a in sorted(blocked):
  r,n,t=distance(step(a),step(a));block_hits.append([a,round(r,4),n])
  if r>minR:missed.append([a,round(r,4),n])
 req(not missed,('不可走点未表现',missed))
 # Cast against the actual loaded geometry. A cell may fall on a 4 mm floorboard seam.
 def trace(a,dir,length):
  dg=bpy.context.evaluated_depsgraph_get()
  ok,pt,no,idx,o,m=s.ray_cast(dg,V(a),V(dir).normalized(),distance=length)
  return o.name if ok else None, (pt-V(a)).length if ok else None
 bad_floor=[]
 for a in sorted(seen):
  x,y=step(a)
  taps=[trace(coords((x+i,y+j,.161)),(0,0,-1),.275) for i in (-.013,.013)for j in (-.018,.018)]
  if not any(t[0]and .118<t[1]<.166 for t in taps):bad_floor.append((a,taps))
 req(not bad_floor,('缺落脚面',bad_floor[:5]))
 visibility={};readable={}
 for key,a in view.items():
  cam=s.objects[a['camera']];origin=cam.matrix_world.translation;vec=cam.matrix_world.to_quaternion()@V((0,0,-1))
  subject,ray=trace(origin,vec,44)
  visibility[key]=[subject,round(ray,5)if ray else 0]
  req(subject and ray>.255,(key,'机位被遮挡',subject,ray))
  req((origin-V(a['eye'])).length<.002 and (V(a['target'])-origin).normalized().dot(vec)>.9998 and abs(a['lens']-cam.data.lens)<.002,(key,'相机未对齐'))
  if key in ['front','reverse','wide','side','film','route','hinge','desk','west','door','threshold']:
   X={}
   for n,(name,*point)in pins.items():
    pt=V(point);axis=cam.matrix_world.inverted()@pt
    if axis.z>=0:continue
    x=.5+cam.data.lens/36*axis.x/-axis.z;y=.5-cam.data.lens/36*axis.y/-axis.z*16/9
    if not(0<=x<=1 and 0<=y<=1):continue
    obj,dist=trace(origin,pt-origin,(pt-origin).length+.02)
    if obj and s.objects[obj].get('part')==s.objects[name].get('part'):X[n]=[round(x,3),round(y,3)]
   readable[key]=X
 # Identify physical obstacles behind entry, chair and shelf. Test the floor hatch in both states
 h=s.objects['暗板 · 提起（X 轴 −88°）']
 from mechanism import opening
 sweep_detail=opening(s,objs,req)
 probe=coords((2.75,5.64,1.77))
 closed=trace(probe,(0,0,-1),4)
 req(closed[0]==h.name and abs(closed[1]-1.77)<.001,('暗板闭合',closed))
 # broad swept hatch envelope. The narrow supporting rebate under the lid is excluded
 swept=[o[6]for o in objs if o[2]<1.02 and o[5]>.003 and o[3]>2.302 and o[0]<3.197 and o[4]>5.197 and o[1]<6.201]
 req(not swept,('开合扫过其他物体',swept[:10]))
 h.rotation_euler.x=radians(-88);layer.update()
 opened=trace(probe,(0,0,-1),6)
 req(not opened[0] or opened[1]>3.60,('开口下部空间不足',opened))
 rect=sample_rect(s,bpy.context.evaluated_depsgraph_get())
 clear=[]
 for o in rect:
  if o[2]>1.84 or o[5]<-1.88:continue
  dist=rect_dist((2.75,5.64),(2.75,5.64),o)
  if dist<.301:clear.append((o[6],round(dist,4)))
 req(not clear,('开口下方半径0.3m',clear[:6]))
 from store_test import check as check_store
 store=check_store(s,objs,lay,req,trace,rect_dist,rect,json.loads((f/(k+'_storeviews.json')).read_bytes()))
 h.rotation_euler.x=0;layer.update()
 clearance=min(minima)
 checks=dict(store=store,version=2,site=k,scene=s.name,project=digest(file),layout=digest(f/(k+'_layout.json')),library=libs,objects=len(s.objects),group=summary,grid=digest(w/'game/grid.json'),standing=len(seen),neighbours=len(edges),min_radius=minR,min_height=1.805,
  min_distance=clearance,hits=hits,narrow=narrow,blocked=len(blocked),block_hits=block_hits,missed=missed,floor_issues=bad_floor,passage=corridor,visibility=visibility,framePoints=readable,hatch=dict(sweep=sweep_detail,closed=closed,opened=opened,swept=swept,obstacles=clear),issues=issues)
 save(f/(k+'_measure.json'),checks)
 print('walk',k,len(row),len(seen),len(edges),len(hits),clearance,'missing',missed,flush=True)
 print('entrance',closed,opened,clear[:5],swept[:5],flush=True)
 print('issues',issues[:8],flush=True)
 return checks
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:];folder=w/args[0]
 data=[inspect(folder,k)for k in ('yuhang','yuhang_after')]
 assert not any(r['issues']for r in data)

