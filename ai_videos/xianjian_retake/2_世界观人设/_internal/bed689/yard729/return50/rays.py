from pathlib import Path
from mathutils import Vector
from collections import Counter
import bpy, json, hashlib, math
W=Path(__file__).resolve().parent; B=W.parents[1]
def read(p):return json.loads(p.read_text('utf-8-sig'))
def sha(f):
 with f.open('rb')as fh:return hashlib.file_digest(fh,'sha256').hexdigest()
p=B/'m50/yuhang_689.blend';fp=sha(p)
assert fp==read(W/'m50_yuhang.json')['sha256']
print('READ',p,fp,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=bpy.context.scene
g=bpy.context.evaluated_depsgraph_get()
def xyz(pt):return [round(v,5)for v in pt]
def beam(p,a,reach=100):
 ok,hit,normal,ix,ob,mx=s.ray_cast(g,p,a,distance=reach)
 if not ok:return None
 slot=None;typ=None
 if ob.type=='MESH' and 0<=ix<len(ob.data.polygons):
  poly=ob.data.polygons[ix];typ=len(poly.vertices)
  if poly.material_index<len(ob.material_slots):slot=ob.material_slots[poly.material_index].name
 return [ob.name,xyz(hit),slot,ix,typ,round((hit-p).length,6)]
results={'project':fp,'areas':{},'contacts':{},'camera':'1440x810, 36mm sensor, no shift'}
for view,clusters in [
 ('north',{'wall_top':(113,278,143,307),'wall_bottom':(125,694,178,709),'root':(608,542,661,596),'adjacent_wall':(516,410,555,460),'leaf':(904,20,1002,105)}),
 ('east',{'pot_grass':(148,605,507,693),'bucket_grass':(920,613,1398,686),'wall':(675,362,733,403)}),
 ('south',{'left':(42,337,281,595),'right':(1020,143,1250,360),'front':(1092,655,1295,800)})]:
 r=read(B/f'm50/inspection/streets_yuhang/{view}.json')
 assert r['project']==fp
 p0=Vector(r['eye']);a0=(Vector(r['aim'])-p0).normalized()
 right=a0.cross(Vector((0,0,1))).normalized();up=right.cross(a0).normalized()
 for name,area in clusters.items():
  x0,y0,x1,y1=area
  hit={}
  def interpolate(a,b,i):return round(a+(b-a)*i/8)
  for i in range(9):
   for j in range(9):
    x=interpolate(x0,x1,i);y=interpolate(y0,y1,j)
    direction=(a0+((x+.5-720)*right+(405-y-.5)*up)*(36/1440/r['lens'])).normalized()
    hit[f'{x} {y}']=beam(p0,direction)
  counts=dict(Counter(v[0]for v in hit.values()if v is not None))
  print(view,name,counts,flush=True)
  results['areas'][view+'/'+name]=dict(rect=area,hits=hit,objects=counts)
for n in ['洗衣桶','洗衣盆','洗衣盆.001','洗衣盆.002','院东木桶','汲水桶']:
 o=s.objects[n]
 z0=min((o.matrix_world@Vector(z))[2]for z in o.bound_box)
 local=Vector(o.matrix_world.translation)
 radius=(o.dimensions.x+o.dimensions.y)*.135
 vals=[]
 for j in range(12):
  r=j*math.pi/6;x=local[0]+math.cos(r)*radius;y=local[1]+math.sin(r)*radius
  p0=Vector((x,y,z0-.12))
  # A vertical ray directly under the prop reaches the underside of the stone or the bedding.
  h=beam(p0,Vector((0,0,1)),.40)
  vals.append(h)
 results['contacts'][n]=dict(origin=xyz(local),z0=z0,undersideOnly=vals)
assert fp==sha(p)
(W/'rays.json').write_text(json.dumps(results,ensure_ascii=False,indent=1),'utf-8')
print('RAYS DONE',flush=True)
