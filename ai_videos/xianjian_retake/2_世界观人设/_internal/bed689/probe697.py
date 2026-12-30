"""独立审查会话的受限 Blender 控制台。只读本栋工程。按复核人自选路线、首尾帧实际重新摆人模和相交测试。"""
from pathlib import Path
import sys,os,json,re,math,hashlib,itertools
work=Path(__file__).resolve().parent
def digest(q):
 with q.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(q):return json.loads(q.read_bytes())
def lookup(k,card):
 if card=='stairs':return k+'_gallery.json'
 if card=='sickbed':return k+'_blocking_sickbed.json'
 if card=='loop':return k+'_middleedge.json'
 if card=='branch':return k+'_actor_branch.json'
 if card=='pan':card='kitchen'
 if card=='load':card='loft'
 return k+'_actor_'+card+'.json'
def table(k,room):
 extra=dict(bed=['loft','load','store'],store=['bed','hall'],sickbed=['hall','store'],hall=['stairs','kitchen','pan','inn','loft','store','sickbed'],loft=['stairs','load','west','middle','bed','hall'],west=['loft','load','stairs'],middle=['loop','loft','load','stairs'],kitchen=['pan','hall','lower'],inn=['branch','hall','kitchen'],lower=['kitchen','hall','annex'],annex=['lower','kitchen','hall'])
 return [room]+[i for i in extra[room] if k=='yuhang' or i not in ['sickbed','branch','loop']]
def route(doc,tag):
 return doc['footfalls'] if tag=='stairs' else doc['tests']if tag=='loop' else doc['trace']
def ranges(doc,tag):
 row=route(doc,tag);a=0;out=[]
 for name,rows in itertools.groupby(row,lambda q: ('上楼'if q['direction']==1 else '朝下楼方向的静姿（编号从低到高，下行时按倒序复核）') if tag=='stairs' else q[0]):
  n=len(list(rows))
  if n>2:out.append('%d–%d%s'%(a,a+n-1,name))
  a+=n
 return '、'.join(out)
def catalog(d,k,room):
 return {tag:load(d/lookup(k,tag))for tag in table(k,room)}
def parse(text,records,room):
 m=re.search(r'^PROBE +([a-z0-9: \-,]+)$',text.strip(),re.M)
 if not m:return []
 parts=m.group(1).replace(',',' ').split();specs=[]
 if not 2<=len(parts)<=10:return []
 for arg in parts:
  ok=re.fullmatch(r'([a-z]+):(\d{1,4})-(\d{1,4})',arg)
  if not ok:return []
  tag,first,last=ok.group(1),int(ok.group(2)),int(ok.group(3))
  if tag not in records or not 0<=first<last<len(route(records[tag],tag)):return []
  specs.append([tag,first,last])
 if len(set(map(tuple,specs)))!=len(parts)or room not in {q[0]for q in specs}:return []
 return specs

def inspect(v,k,room,paper):
 import bpy,bmesh
 from mathutils import Vector as V
 from mathutils.bvhtree import BVHTree
 sys.path.insert(0,str(work))
 import body691 as model
 d=work/v;src=d/(k+'_689.blend')
 assert k in ('yuhang','yuhang_after')and room in table(k,room)
 assert re.fullmatch('m[0-9]{2,4}',v)and re.fullmatch('[a-z0-9_]{3,40}',paper)
 dst=work/paper
 request=load(dst/'check_request.json')
 docs=catalog(d,k,room)
 asked=parse(request['command'],docs,room)
 assert asked and asked==request['queries'] and room==request['room'] and k==request['instance']
 project=digest(src);layout=digest(d/(k+'_layout.json'))
 assert project==request['project'] and all(doc['project']==project and doc['layout']==layout for doc in docs.values())
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
 s=bpy.context.scene;assert s.name==k
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 def coords(tag,row):
  if tag=='stairs':return (*row['origin'],math.pi if row['direction']==1 else 0,0,0)
  if tag=='loop':return (*row[4:8],0,row[8])
  if tag=='sickbed':return tuple(row[1:])
  return (*row[2:6],0,row[6])
 window=[]
 for tag,i,j in asked:
  x,y,z=zip(*(coords(tag,l)[:3]for l in route(docs[tag],tag)[i:j+1]))
  window.append((min(x)-1.688,min(y)-1.688,min(z)-.356,max(x)+1.688,max(y)+1.688,max(z)+2.306))
 verts=[];tri=[];names=[]
 for o in s.objects:
  if o.type not in ('MESH','SURFACE','CURVE')or o.hide_render or o.hide_viewport:continue
  ob=o.evaluated_get(deps);mx=ob.matrix_world
  a,b,c=zip(*(mx@V(pt) for pt in ob.bound_box));x0,x1,y0,y1,z0,z1=min(a),max(a),min(b),max(b),min(c),max(c)
  if not any(x1>=x and y1>=y and z1>=z and x0<=u and y0<=v1 and z0<=zz for x,y,z,u,v1,zz in window):continue
  m=ob.to_mesh()
  try:
   m.calc_loop_triangles()
   offset=len(verts)
   verts.extend(mx@q.co for q in m.vertices)
   tri.extend(tuple(offset+j for j in t.vertices)for t in m.loop_triangles)
   names.extend([o.name]*len(m.loop_triangles))
  finally:ob.to_mesh_clear()
 assert len(tri)>100
 tree=BVHTree.FromPolygons(verts,tri,all_triangles=True)
 print('INDEPENDENT',paper,len(tri),flush=True)
 trail=[];sigs={}
 for tag,first,last in asked:
  doc=docs[tag];seq=route(doc,tag)
  sigs[tag]=digest(d/lookup(k,tag))
  contact=[];low=[10];foot=[10,-10];missing=[];multi=0;trace=[];endpoints=[]
  for f in range(first,last+1):
   q=seq[f];x,y,z,t,lean,step=coords(tag,q);ff=None
   if tag=='stairs':
    dd=q['direction'];ff={side:(-dd*(a['x']-x),a['level']-z)for side,a in zip((-1,1),q['shoes'])}
   if tag=='loop':
    ff={side:(side*step*.117,r[1]-z)for side,r in zip((-1,1),doc['feet'][f])}
   pv,pf,parts,colours=model.mannequin(x,y,z,t,lean,step,load='carry'if tag in ['pan','load','stairs']else None,footfalls=ff)
   left=V((-math.sin(t),math.cos(t),0))
   if not ff and tag!='sickbed':
    a,b=doc['boots'][f][2:4];u=(b-a)/2
    if abs(u)>.000001:
     for p in pv:p.z+=min(1,max(0,(.921+z-p.z)/.792))*(u if (p.x-x)*left.x+(p.y-y)*left.y>0 else -u)
   col=BVHTree.FromPolygons(pv,pf).overlap(tree)
   if col:contact.append([f,sorted({parts[n]+' × '+names[j] for n,j in col})])
   heights={side:[p for p in pv if p.z<z+.294 and (1 if (p.x-x)*left.x+(p.y-y)*left.y>0 else -1)==side]for side in (-1,1)}
   boxes=[]
   for side,allpts in heights.items():
    ground=min(t1.z for t1 in allpts)
    shoes=[t1 for t1 in allpts if t1.z<ground+.00001]
    samples=[]
    for pt in shoes:
     proj,_,i,distance=tree.ray_cast(pt+V((0,0,.102)),V((0,0,-1)),.318)
     if i is None:continue
     samples.append((pt.z-proj.z,names[i]))
    if not samples:missing.append([f,side]);continue
    value,obj=min(samples);boxes.append([obj,round(value,5)])
    multi+=len(samples);foot[0]=min(foot[0],value);foot[1]=max(foot[1],value)
   if f in (first,(first+last)//2,last):endpoints.append([f,[round(t1,3)for t1 in (x,y,z)],boxes])
   for j in range(f%5,len(pv),5):
    if pv[j].z<z+.158 or (tag=='stairs' and pv[j].z<z+.36):continue
    pt,_,ix,dist=tree.find_nearest(pv[j],min(low[0],1.042))
    if ix is not None and dist<low[0]:
     part=next((n for n,poly in zip(parts,pf)if j in poly),'?')
     low=[dist,f,part,names[ix],list(pv[j]),list(pt)]
   trace.append([f,len(pv),len(col),len(boxes)])
  result=dict(route=tag,start=first,end=last,intersections=contact,unsupported=missing,firstMiddleLast=endpoints,
   count=len(trace),checks=trace,standing=multi,sole=foot,nearest=low if len(low)>1 else None)
  trail.append(result)
  print(tag,first,last,len(contact),len(missing),foot,low[:4],flush=True)
 receipt=dict(schemaVersion='inn-live-inspection/v1',site=k,room=room,project=project,layout=layout,
  request=digest(dst/'check_request.json'),session=request['session'],program=digest(Path(__file__)),source=sigs,
  execution=bpy.app.version_string,triangles=len(tri),results=trail)
 assert not(dst/'blender.json').exists()
 (dst/'blender.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':inspect(*sys.argv[sys.argv.index('--')+1:])

