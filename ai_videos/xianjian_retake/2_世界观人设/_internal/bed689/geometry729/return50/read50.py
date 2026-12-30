"""静态复核。仅重新读取场景，绝不保存工程。每一实例交付坐标以同版 layout 为准。"""
import bpy,numpy as np,hashlib,sys,json,gc,math,collections,traceback,os,time
from pathlib import Path
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,atan2,radians
sys.dont_write_bytecode=True
W=Path(__file__).resolve().parent; B=W.parent.parent
def load(n):return json.loads(n.read_bytes())
def write(n,d): (W/n).write_text(json.dumps(d,ensure_ascii=False,indent=1,allow_nan=False),'utf8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rr(a):return round(float(a),6)
def v3(p):return [rr(a)for a in p]
def area(lo,hi,region):
 return all(b>=i and a<=j for a,b,(i,j) in zip(lo,hi,region))
model=(B/'body691.py').read_text('utf-8-sig')
exec(compile('def mannequin('+model.split('def mannequin(')[1].split('def put(')[0],str(B/'body691.py'),'exec'))
def body(x,y,z,a,load=None):return mannequin(x,y,z,a,load=load)
class Layers:
 def __init__(self):self.bvhs=[]
 def add(self,verts,faces,offset):
  if faces:self.bvhs.append((BVHTree.FromPolygons(verts,faces,all_triangles=True),offset))
  verts.clear();faces.clear()
 def ray_cast(self,x,v,lim):
  best=(None,None,None,None)
  for t,i in self.bvhs:
   p,n,k,d=t.ray_cast(x,v,lim)
   if k is not None and (best[2] is None or d<lim):best=(p,n,k+i,d);lim=d
  return best
 def find_nearest(self,x,lim):
  best=(None,None,None,None)
  for t,i in self.bvhs:
   p,n,k,d=t.find_nearest(x,lim)
   if k is not None and (best[2] is None or d<lim):best=(p,n,k+i,d);lim=d
  return best
 def touches(self,shape):
  for t,i in self.bvhs:
   for face,k in shape.overlap(t):yield face,k+i
def main():
 print('START',bpy.app.version_string,sys.argv,flush=True)
 for rev,key in [('m50','yuhang'),('m50','yuhang_after')]:
  try:read(rev,key)
  except Exception:traceback.print_exc()
  gc.collect()
def read(rev,key):
 path=B/rev/(key+'_689.blend');layout_file=B/rev/(key+'_layout.json')
 profile=load(B/rev/(key+'_daylight.json'))
 sig=sha(path);assert sig==profile['project']
 tag=rev+'_'+key
 bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
 sc=bpy.context.scene
 bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
 m=load(layout_file);start=time.monotonic()
 result=dict(version=bpy.app.version_string,project=sig,layout=sha(layout_file),scene=sc.name,units=sc.unit_settings.system,scale=sc.unit_settings.scale_length,source=sha(Path(__file__)),body=sha(B/'body691.py'),count=len(sc.objects),controls={},anchors={},raw_cams={},layers=list(sc.view_layers.keys()),links=[(i.filepath,hashlib.sha256(i.packed_file.data).hexdigest() if i.packed_file else None)for i in bpy.data.libraries])
 print('OPEN',tag,sig,len(sc.objects),flush=True)
 for name in sc.objects:
  if name.type=='EMPTY' and (name.parent is None or any(t in name.name for t in ('门','窗','屉','暗','梯','柜','椅','扇'))):
   result['controls'][name.name]=[v3(name.matrix_world.translation),v3(name.rotation_euler),{q:str(name[q])[:180] for q in name.keys() if q!='_RNA_UI'}]
  if name.type=='CAMERA':
   c=name.data; result['raw_cams'][name.name]=[v3(name.matrix_world.translation),v3(name.matrix_world.to_quaternion()@V((0,0,-1))),c.type,rr(c.lens),rr(c.sensor_width),rr(c.ortho_scale),rr(c.clip_start),rr(c.clip_end),name.hide_render,c.sensor_fit]
 for room,r in m.items():
  out=result['anchors'][room]={}
  for label,(nm,*xyz) in r['anchors'].items():
   o=sc.objects.get(nm)
   if not o:out[label]=[nm,None];continue
   ob=o.evaluated_get(dep);pts=[ob.matrix_world@V(p)for p in ob.bound_box]
   low=[min(p[k]for p in pts)for k in range(3)];high=[max(p[k]for p in pts)for k in range(3)]
   out[label]=[nm,v3(ob.matrix_world.translation),rr(math.dist(xyz,ob.matrix_world.translation)),v3(low),v3(high)]
 write(tag+'_base.json',result)
 old=rev=='m38'
 bounds=((-10.45,12.98),(-2.7,6.3),(-.20,7.45))if old else ((-22.7,32.2),(-57,7.8),(-.65,15))
 def meshes(limits,keep=True):
  verts=[];faces=[];names=[];sigmap={};counter=0;stack=Layers();nverts=0
  for obj in sc.objects:
   if obj.type not in {'MESH','CURVE','SURFACE','FONT'} or obj.hide_render or obj.hide_viewport:continue
   ob=obj.evaluated_get(dep);mx=ob.matrix_world
   pts=[mx@V(t)for t in ob.bound_box]
   low=[min(p[k]for p in pts)for k in range(3)];high=[max(p[k]for p in pts)for k in range(3)]
   if not area(low,high,limits):continue
   me=ob.to_mesh()
   try:
    n=len(me.vertices);t=len(me.loop_triangles)
    if not n or not t:continue
    verts0=np.empty(3*n,dtype=np.float32);me.vertices.foreach_get('co',verts0)
    tris=np.empty(3*t,dtype=np.int32);me.loop_triangles.foreach_get('vertices',tris)
    h=hashlib.sha256();h.update(np.asarray(mx,dtype=np.float32).tobytes());h.update(verts0);h.update(tris)
    sigmap[obj.name]=[v3(low),v3(high),n,t,h.hexdigest(),obj.parent.name if obj.parent else None]
    counter+=t
    if keep:
     nverts+=n
     off=len(verts)
     verts.extend(mx@v.co for v in me.vertices)
     for tri in me.loop_triangles:
      a,b,c=tri.vertices;faces.append((off+a,off+b,off+c))
     names.extend([obj.name]*t)
     if len(faces)>450000:stack.add(verts,faces,len(names)-len(faces))
   finally:ob.to_mesh_clear()
  if not keep:return None,None,sigmap
  print('INDEX',tag,nverts,len(names),flush=True)
  stack.add(verts,faces,len(names)-len(faces))
  return stack,names,sigmap
 tree,names,sigs=meshes(bounds,not old)
 write(tag+'_mesh.json',sigs)
 print('READY',tag,len(sigs),round(time.monotonic()-start),flush=True)
 if old:return
 def ray(base,vec,lim=4.0):
  pt,n,i,d=tree.ray_cast(V(base),V(vec).normalized(),lim)
  return (rr(lim),'',None)if i is None else (rr(d),names[i],v3(pt))
 def near(p,limit=.85):
  loc,n,i,d=tree.find_nearest(V(p),limit)
  return (rr(limit),'')if i is None else (rr(d),names[i])
 def support(p,up=.245,down=.34):
  x,y,z=p
  d,n,q=ray((x,y,z+up),(0,0,-1),up+down)
  return (q[2],n)if q else (None,'')
 def place(x,y,z,a,load=None,lift=True):
  vs,fs,parts,_=body(x,y,z,a,load)
  shoes={-1:[],1:[]};un=[];terr={}
  for p in vs:
   if p.z>z+.0001:continue
   s=1 if (p.x-x)*-sin(a)+(p.y-y)*cos(a)>0 else -1
   q,n=support(p,.145,.225)
   if q is None:un.append(v3(p))
   else:shoes[s].append(q);terr[n]=terr.get(n,0)+1
  feet={s:max(t+[z-.23])for s,t in shoes.items()}
  if lift:
   for p in vs:
    s=1 if (p.x-x)*-sin(a)+(p.y-y)*cos(a)>0 else -1
    p.z+=.0025+((feet[s]-z)if p.z<z+.22 else (min(feet.values())-z))
  shape=BVHTree.FromPolygons(vs,fs)
  overlaps=sorted(set((parts[i],names[j])for i,j in tree.touches(shape)))
  return dict(base=[rr(x),rr(y),rr(z),rr(a)],load=load,missing=len(un),contact=overlaps[:8],ground=terr,feet=[(rr(min(t)),rr(max(t)),len(t)) if t else None for t in shoes.values()])
 def section(x,y,z,axis='Y',depth=.15):
  sample=[];heights=[]
  for j in range(-3,4):
   xx=x+j*depth/3 if axis=='X'else x;yy=y+j*depth/3 if axis=='Y'else y
   floor,n=support((xx,yy,z));rise,beam,_=ray((xx,yy,z+.31),(0,0,1),6.8)
   heights.append([rr(j*depth/3),floor,n,rr(z+.31+rise-floor)if floor is not None else None,beam])
   for h in (.115,.34,.56,.77,.93,1.016,1.117,1.234,1.354,1.462,1.52,1.68,1.77,1.91):
    f=(1,0,0)if axis=='Y'else (0,1,0)
    left,right=[ray((xx,yy,z+h),V(f)*i,3.)[:2]for i in (-1,1)]
    sample.append([rr(j*depth/3),h,left,right,rr(left[0]+right[0])])
  valid=[v for v in heights if v[3] is not None]
  return dict(center=[x,y,z],axis=axis,stations=len(sample),left=min(sample,key=lambda q:q[2][0]),right=min(sample,key=lambda q:q[3][0]),width=min(sample,key=lambda q:q[4]),heights=heights,head=min(valid,key=lambda q:q[3])if valid else None,poses=[place(x,y,z,a) for a in ([pi/2,-pi/2] if axis=='Y' else [0,pi])])
 def probe_file(suffix,name):
  f=W/suffix
  try:
   scope=dict(locals())
   scope.update({'tree':tree,'sigs':sigs,'dep':dep,'names':names,'rr':rr,'V':V,'m':m,'sc':sc,'B':B,'W':W,'rev':rev,'key':key,'tag':tag,'result':result,'ray':ray,'near':near,'support':support,'place':place,'section':section,'sha':sha,'body':body,'write':write,'load':load,'v3':v3,'meshes':meshes,'math':math,'atan2':atan2,'sin':sin,'cos':cos,'pi':pi,'radians':radians,'Matrix':Matrix,'BVHTree':BVHTree,'collections':collections,'bpy':bpy,'json':json,'__file__':str(f)})
   exec(compile(f.read_text('utf8'),str(f),'exec'),scope)
   write(tag+'_'+name+'.json',dict(project=sig,layout=result['layout'],program=sha(f),host=sha(Path(__file__)),**scope['data']))
   print('PROBE',name,'ok',round(time.monotonic()-start),flush=True)
  except Exception:traceback.print_exc()
 probe_file('risers.py','cross')
 probe_file('cameratest.py','cameras')
 probe_file('routes.py','routes')
 probe_file('facilities.py','facilities')
 del tree,names
 gc.collect()
 if key=='yuhang':
  lock=sc.objects['暗板 · 提起（X 轴 −88°）']
  hole={}
  for angle in [0,44,88]:
   lock.rotation_euler.x=-radians(angle)
   bpy.context.view_layer.update()
   tree,names,els=meshes(((7.035,10.17),(3.395,6.015),(-.23,5.8)),True)
   row=dict(angle=angle,rays={},poses={},pads=[],obstructions=[])
   for y in (4.755,4.78,4.84,4.92,5.1,5.3,5.49,5.54,5.602,5.649,5.681,5.725):
    row['rays'][y]=[ray((x,y,3.94),(0,0,-1),3.0)for x in (7.265,7.305,7.375,7.435,7.51,7.633,7.75,7.86,8.08,8.19,8.21)]
   for z in (3.411,3.495,3.56,3.593,3.618):
    row['obstructions'].append([z,[ray((7.75,5.181,z),v,1.25) for v in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)]]])
   for x,z in [(9.668,.013),(9.35,.2675),(9.095,.4795),(8.794,.6915),(8.44,.9035),(8.025,1.1155),(7.57,1.3275)]:
    row['pads'].append([x,z,[support((x-u,4.916+s*.127,z),.05,.12)for s in (-1,1)for u in (-.074,0,.075,.14)]])
   for label,x,y,z,a in [('exit',7.779,4.249,3.6,-pi/2),('entry',7.75,4.11,3.6,pi/2),('stack',7.57,4.916,1.3275,pi),('upper',7.767,5.142,2.422,2.356),('lip',7.747,5.108,2.697,4.712)]:
    row['poses'][label]=place(x,y,z,a,lift=label not in ('upper','lip'))
   hole[str(angle)]=row
  write(tag+'_hatch.json',dict(project=sig,program=sha(Path(__file__)),measures=hole))
 assert sha(path)==sig
 print('CLOSE',tag,round(time.monotonic()-start),flush=True)
if __name__=='__main__':main()

