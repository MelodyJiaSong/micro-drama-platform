"""余杭客栈柴房 · 从压木接杆至掀板。对两版整楼原始几何作指定姿态的接触测量。
临时几何仅作虚拟勘景。不改变源文件，不制作角色、动画或视频。"""
import json,math,sys,collections
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from through import V,Matrix,BVHTree,bpy,digest
import body691 as body
from math import radians,sin,cos,pi
LID='暗板 · 提起（X 轴 −88°）'
ROD='卧 · 独杆'
TAB='卧 · 床脚内藏木舌';PIN='卧 · 暗口内销'
Z=V((0,0,1))
def mesh_tree(verts,polys):return BVHTree.FromPolygons(verts,polys)
def rigid(ob,deps):
 mesh=ob.evaluated_get(deps).to_mesh()
 try:
  mesh.calc_loop_triangles()
  return [ob.matrix_world@v.co for v in mesh.vertices],[tuple(tri.vertices)for tri in mesh.loop_triangles]
 finally:ob.evaluated_get(deps).to_mesh_clear()
def spatial(scene,origin):
 deps=bpy.context.evaluated_depsgraph_get()
 vv=[];ff=[];nn=[];moving={}
 for q in scene.objects:
  if q.hide_render or q.hide_viewport or q.type not in {'MESH','CURVE','SURFACE'}:continue
  ob=q.evaluated_get(deps)
  coords=[ob.matrix_world@V(v)-origin for v in ob.bound_box]
  if any(max(v[j]for v in coords)<l or min(v[j]for v in coords)>u for j,(l,u)in enumerate(((1.63,3.89),(4.30,6.58),(-2.5,1.52)))):continue
  v,f=rigid(q,deps)
  if q.name in (LID,ROD,TAB,PIN):moving[q.name]=(v,f)
  if q.name in (LID,PIN,TAB):continue
  n=len(vv);vv.extend(v)
  ff.extend(tuple(index+n for index in tri)for tri in f);nn.extend([q.name]*len(f))
 assert set(moving)=={LID,ROD,TAB,PIN}
 print('HATCH REGION',len(ff),flush=True)
 return mesh_tree(vv,ff),nn,moving
def e(x):return x*x*(3-2*x)
def mix(a,b,t):return a+(b-a)*t
def profile(z):
 levels=[(0,.057),(.051,.057),(.704,.049),(1.451,.046),(2.152,.049),(2.163,.046)]
 for (a,r),(b,s)in zip(levels,levels[1:]):
  if a<=z+2.288<=b:return mix(r,s,(z+2.288-a)/(b-a))
 raise ValueError(z)
def shape(origin,pos,yaw,deg,spin,grip=True,push=True):
 loc=origin+V(pos)
 front=V((cos(yaw),sin(yaw),0));across=V((-sin(yaw),cos(yaw),0))
 raw,fs,pieces,colors=body.mannequin(*loc,yaw)
 labels={'左'}if grip else set()
 if push:labels.add('右')
 mask={s+n for s in labels for n in ['肘','上臂','袍袖','手']}
 points=[];polys=[];tags=[];mats=[];used={};reach={};touch={}
 for face,tag,m in zip(fs,pieces,colors):
  if tag in mask:continue
  poly=[]
  for i in face:
   if i not in used:used[i]=len(points);points.append(raw[i])
   poly.append(used[i])
  polys.append(poly);tags.append(tag);mats.append(m)
 def add(face,name,mat):
  polys.append(tuple(face));tags.append(name);mats.append(mat)
 def tube(a,b,r1,r2,name,mat):
  idx=len(points)
  axis=b-a;q=axis.to_track_quat('Z','Y')
  n=16
  for f,r in [(0.,r1*.7),(.1,r1),(.89,r2),(1.,r2*.71)]:
   for j in range(n):
    t=j*2*pi/n;points.append(a+axis*f+q@V((cos(t)*r,sin(t)*r,0)))
  add(range(idx+n-1,idx-1,-1),name,mat)
  for row in range(3):
   for j in range(n):
    u=idx+row*n+j;v=idx+row*n+(j+1)%n
    add((u,v,v+n,u+n),name,mat)
  add(range(idx+3*n,idx+4*n),name,mat)
 for s,sign in [('左',1),('右',-1)]:
  if s not in labels:continue
  shoulder=loc+Z*1.382+across*(sign*.191)+front*.004
  if s=='左':
   z=min(-.188,pos[2]+1.382+.289)
   pole=origin+V((2.395,5.987,z));r=profile(z)
   side=shoulder-pole;side.z=0;side.normalize()
   wrist=pole+side*(.114)+Z*max(-.048,min(.079,(shoulder.z-pole.z)*.215))
   palm=pole+side*(r+.014)
   start=len(points);n=25
   for t in (-.039,.039):
    for radius in (profile(z+t)+.002,profile(z+t)+.024):
     for j in range(n):
      ang=radians(-111+222*j/(n-1))
      points.append(pole+side*radius*cos(ang)+Z.cross(side)*radius*sin(ang)+Z*t)
   for j in range(n-1):
    a=start+j
    for lo,hi in [(0,2),(3,1),(1,0),(2,3)]:
     u=a+lo*n;v=a+hi*n
     add((u,u+1,v+1,v),'左掌围握',1)
   for j in (0,n-1):
    u=start+j;add((u,u+2*n,u+3*n,u+n),'左掌围握',1)
   touch[s]=[points[start+i*n+j]for i in (0,2)for j in range(n)]
   tube(wrist,palm,.027,.014,'左掌根',1)
  else:
   # Keep contact on one board, later than the crosspiece in x.
   pad=spin@(origin+V((2.803,5.738,-.048)))
   up=V((0,sin(radians(deg)),cos(radians(deg))))
   tip=pad-up*.002
   wrist=pad-up*.137
   tube(wrist,tip,.037,.033,'右掌托板',1)
   touch[s]=points[-16:]
  arm,forearm=.308,.269
  axis=wrist-shoulder;length=axis.length
  reach[s]=[length,arm+forearm-length,list(shoulder),list(wrist)]
  if not abs(arm-forearm)<length<arm+forearm:continue
  axis.normalize()
  k=(arm**2+length**2-forearm**2)/(2*length)
  bend=across*sign*.65-front*.665-Z*.77
  if s=='右':
   # Point the right elbow downstage as the underside rail rises between arm and board.
   bend=bend.lerp(V((.90,-.82,-.16)),e(min(1,max(0,(deg-26)/44))))
  normal=(bend-axis*bend.dot(axis)).normalized()
  elbow=shoulder+axis*k+normal*math.sqrt(max(0.,arm**2-k*k))
  assert abs((elbow-wrist).length-forearm)<.0001
  reach[s]+=[list(elbow)]
  tube(shoulder,elbow,.079,.071,s+'上臂',0)
  tube(elbow,wrist,.069,.062,s+'袍袖',0)
 return points,polys,tags,mats,reach,touch
def sequence(first,finish):
 # Force the same spatial end points as the two other independent runs.
 for i in range(65):
  t=e(i/64)
  yield 'turn',i,0.,[*[mix(a,b,t)for a,b in zip(first,[2.57,5.531,first[2],2.08])]],False,False
 for i in range(49):
  t=e(i/48)
  yield 'pole',i,0.,[mix(2.57,2.627,t),mix(5.531,5.576,t),mix(first[2],-2.027,t),mix(2.08,2.11,t)],True,False
 for i in range(177):
  a=i*.5;q=i/176;t=e(q)
  p=[mix(2.627,finish[0],t),mix(5.576,finish[1],t),mix(-2.027,finish[2],sin(radians(a))*.54/sin(radians(88))+t*.46),mix(2.11,finish[3],t)]
  yield 'press',i,a,p,True,True
def main(v,key,stamp,*flags):
 d=root/v;src=d/(key+'_689.blend')
 sig=digest(src);path=d/(key+'_ascent_first.json')
 links=json.loads(path.read_bytes())
 assert sig==links['project']
 origin=V(links['origin'])
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
 s=bpy.context.scene;h=s.objects[LID];c=h.matrix_world.copy()
 env,labels,parts=spatial(s,origin)
 rod=mesh_tree(*parts[ROD])
 axes=[];fits=[];checks=[];overlap=collections.Counter();length=[];gaps={'左':[],'右':[]};reached=0
 def position(a):
  spin=c@Matrix.Rotation(-radians(a),4,'X')@c.inverted()
  lidpts=[spin@v for v in parts[LID][0]]
  trees={LID:mesh_tree(lidpts,parts[LID][1])}
  for key,shift in [(TAB,.022),(PIN,-.078)]:
   moved=[v+V((shift*min(1,a/3),0,0))for v in parts[key][0]]
   trees[key]=mesh_tree(moved,parts[key][1])
  if a<=3 or a in (15,30,44,60,75,88):
   h.rotation_euler.x=-radians(a);bpy.context.view_layer.update()
   offset=[abs(s.objects[k].matrix_world.translation.x-s.objects[k].location.x-min(1,a/3)*v)for k,v in [(TAB,.022),(PIN,-.078)]]
   errors=[(h.matrix_world@v-spin@(c@v)).length for v in map(V,h.bound_box)]
   err=max(offset+errors);axes.append([a,err]);assert err<.00002,(a,err)
  return spin,trees
 cache=None
 for section,i,angle,where,grip,push in sequence(links['entry'][0],links['entry'][-1]):
  if cache!=angle:
   spin,trees=position(angle);cache=angle
   moving=trees[LID]
   current=sorted(set(labels[k]for _,k in moving.overlap(env)))
   current+=[k for k in [TAB,PIN] if moving.overlap(trees[k])]
   checks.append((angle,current))
   if current: print('ERROR',angle,current,flush=True)
  verts,faces,tags,mats,arms,samples=shape(origin,where[:3],where[3],angle,spin,grip,push)
  tree=mesh_tree(verts,faces)
  contacts=set((tags[j],labels[k])for j,k in tree.overlap(env))
  for obj,part in trees.items():contacts.update((tags[j],obj)for j,k in tree.overlap(part))
  # Test sleeve surfaces against the head and opposite arm independently.
  def pick(names):
   rows=[row for row,tag in zip(faces,tags)if tag in names]
   return mesh_tree(verts,rows)if rows else None
  head=pick({'头部','鼻尖'});trunk=pick({'上身','腰封'})
  hands=[]
  for side in arms:
   hand=pick({side+'袍袖',side+'掌围握',side+'掌根',side+'掌托板'})
   if hand and hand.overlap(head):contacts.add((side+'掌袖','头部'))
   if hand and hand.overlap(trunk):contacts.add((side+'掌袖','上身'))
   if hand:hands.append(hand)
  if len(hands)==2 and hands[0].overlap(hands[1]):contacts.add(('左掌袖','右掌袖'))
  overlap.update(contacts)
  if all(len(entry)==5 for entry in arms.values()):reached+=1
  for side,entry in arms.items():length.append((entry[1],section,i,side))
  near={}
  for side,points in samples.items():
   target=rod if side=='左'else moving
   distances=[target.find_nearest(q)[-1] for q in points]
   near[side]=(min(distances),max(distances));gaps[side]+=distances
  fits.append(dict(segment=section,index=i,angle=angle,pose=where,shoulder=arms,near=near,collisions=sorted(contacts)))
 print('REACHED',reached,'/',len(fits),'worst',sorted(length)[:2],flush=True)
 print('HAND GAP',[(k,min(a),max(a))for k,a in gaps.items()],flush=True)
 print('COLLISIONS',overlap.most_common(10),flush=True)
 for tag,_ in overlap.most_common(8):
  names=[(row['segment'],row['index'])for row in fits if tag in row['collisions']]
  print(tag,names[0],names[-1],flush=True)
 assert digest(src)==sig
 name=d/(key+'_grip_'+stamp+'.json')
 assert not name.exists()
 payload=dict(project=sig,instance=key,body=links['body'],ascent=digest(path),program=digest(Path(__file__)),localTriangles=len(labels),start=links['entry'][0],end=links['entry'][-1],axes=axes,lid=checks,reach=reached,limbs=[.308,.269],measures=fits,limits='左掌环抱按 222 度弧形包络，右掌顶住盖板内侧，掌面与木面留约 2 毫米。逐姿反解等效肘轴。不推断抓紧、换手、吊起自身或承重。位移阶段检查离散净空，伸手和松手之间没有补间。')
 name.write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])
