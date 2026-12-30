"""只重制余杭柴房的劈柴端面。原档不写入。每段以既有五圈木皮和树心为界，重量仍由原高度的平边承受。"""
import sys,json,hashlib,math,random
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector as V
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from balance741 import stain,mathinput
from grain692 import endgrain
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda q:json.loads(q.read_bytes())
def split(o,rng):
 m=o.data;assert m.users==1 and '树心' in m.attributes
 old=np.asarray([v.co[:]for v in m.vertices]);mn=old.min(0);mx=old.max(0)
 ends=[q for q in m.polygons if q.material_index>=7]
 assert len(ends)>0 and len(ends)%2==0 and len(m.materials)==11,(o.name,len(ends),len(m.materials))
 a=0 if '东墙柴'in o.name else 1
 b=1-a
 v=[];f=[];colors=[];seams=[]
 U=rng.uniform
 def face(ix,idx):f.append(tuple(ix));colors.append(int(idx))
 def point(x):v.append(list(x));return len(v)-1
 for start,stop in zip(ends[::2],ends[1::2]):
  n=len(start.vertices);j=min(start.vertices);assert max(stop.vertices)==j+5*n-1
  ring=old[j:j+n*5].reshape(5,n,3).copy()
  # 同一垛有径劈和弦劈。只收缩横向棱边，压板和踏面标高不动。
  dims=ring[1].max(0)-ring[1].min(0);diff=ring[1,:,b].mean()
  assert 5<=n<=9 and .102<dims[2]<.111
  splitmode=rng.choice((0,0,1,2,3,4))
  upper=ring[1,:,2].max();lower=ring[1,:,2].min()
  base=ring[1].copy();minwide=base[:,b].min();maxwide=base[:,b].max()
  scaled=(base[:,b]-minwide)/dims[b]
  # 原件两条水平受力边不移高。偏锋劈开的尖肩、露皮、崩角与薄皮片各异。
  for ix in range(n):
   near_top=abs(base[ix,2]-upper)<.001;near_floor=abs(base[ix,2]-lower)<.001
   side=scaled[ix]<.5
   if splitmode==1 and near_top and side:shrink=.244
   elif splitmode==2 and near_floor and not side:shrink=.266
   elif splitmode==3 and near_top and not side:shrink=.173
   elif splitmode==4 and near_floor and side:shrink=.224
   elif near_top or near_floor:shrink=U(-.096,.093)
   else:shrink=U(.001,.084)
   adjust=np.clip((1 if side else -1)*shrink*dims[b],minwide-base[ix,b],maxwide-base[ix,b])
   ring[:,ix,b]+=adjust
   if not near_top and not near_floor:
    offset=U(-.009,.008)
    ring[:,ix,2]=np.clip(ring[:,ix,2]+offset,lower+.003,upper-.003)
  first=ring[0,:,a].mean();last=ring[4,:,a].mean()
  # 对端保留旧沉缝，仅对外露断口退切，深浅按根变化。
  exposed=first<mn[a]+.088
  retreat=min(U(.001,.041 if a else .033),.16*(last-first)) if exposed else .0
  slant=U(-.012,.012) if exposed else 0.
  for ix in range(n):
   d=retreat+slant*(scaled[ix]-.5)
   ring[:2,ix,a]+=max(.0003,d)
  # 每个侧面产生一次轻微不规则的截面变化，左右端的细劈裂不共用一条直线。
  new=np.empty((5,n*3,3))
  for ix in range(n):
   h=(ix+1)%n;new[:,ix*3]=ring[:,ix]
   bearing=abs(base[ix,2]-base[h,2])<.001
   for part,c in enumerate([U(.174,.409),U(.619,.838)],1):
    new[:,ix*3+part]=ring[:,ix]*(1-c)+ring[:,h]*c
    if not bearing:
     toward=U(.012,.098)
     new[:,ix*3+part,b]+=toward*(diff-new[:,ix*3+part,b])
     new[:,ix*3+part,2]+=U(-.002,.002)
     new[0,ix*3+part,a]+=U(.0008,.004)
     new[4,ix*3+part,a]-=U(.0008,.004)
  for ax in range(3):new[:,:,ax]=np.clip(new[:,:,ax],mn[ax],mx[ax])
  side_count=n*3;begin=len(v)
  v.extend(new.reshape(-1,3).tolist())
  sides=int(m.polygons[start.index-4*n].material_index)
  for level in range(4):
   for q in range(side_count):
    t=begin+level*side_count+q;h=begin+level*side_count+(q+1)%side_count
    ids=[t,h,h+side_count,t+side_count]
    if a==0:ids.reverse()
    code=sides if q%5 else (sides+1)%7
    face(ids,code)
  # 原有年轮重采样到新端面，断口刻线顺纹向心，贴附到实际斜切面。
  for which,parent in ((0,start),(4,stop)):
   ids=[begin+which*side_count+i for i in range(side_count)]
   if (which==0)==bool(a):ids.reverse()
   face(ids,parent.material_index)
  if exposed:
   # 细黑裂纹通过木材表面的凹凸着色，避免新增浮空平片。
   seams.append(round(retreat,5))
 m.clear_geometry()
 for item in list(m.attributes):
  if item.name=='树心':m.attributes.remove(item)
 m.from_pydata(v,[],f);m.polygons.foreach_set('material_index',np.asarray(colors,np.int32));m.update()
 endgrain(o,7,a==1,rng)
 assert '树心'in m.attributes and len(m.attributes['树心'].data)==len(m.loops)
 xyz=np.asarray(v)
 assert np.all(xyz.min(0)>=mn-.00001) and np.all(xyz.max(0)<=mx+.00001)
 # 柴垛原有受力顶面高度保留到毫米。
 assert abs(xyz.max(0)[2]-mx[2])<.00055 and abs(xyz.min(0)[2]-mn[2])<.00055
 return dict(logs=len(ends)//2,exposed=seams,original=len(old),vertices=len(m.vertices),faces=len(m.polygons),envelope=[mn.tolist(),mx.tolist()],new=[xyz.min(0).tolist(),xyz.max(0).tolist()])
def tone(mat):
 tr=mat.node_tree;bs=next(x for x in tr.nodes if x.type=='BSDF_PRINCIPLED')
 stain(tr,bs,(.934,.943,.86),'旧柴断面')
 tree=tr.nodes
 a=next(x for x in tree if x.type=='ATTRIBUTE'and x.attribute_name=='树心')
 link=tr.links.new
 def node(typ,x,y):
  nd=tree.new('ShaderNode'+typ);nd.location=(x,y);return nd
 noise=node('TexNoise',-172,-1240)
 noise.inputs['Scale'].default_value=24.01;noise.inputs['Detail'].default_value=5;noise.inputs['Roughness'].default_value=.682
 link(a.outputs['Vector'],noise.inputs['Vector'])
 bump=node('Bump',288,-1158);bump.inputs['Distance'].default_value=.00115;bump.inputs['Strength'].default_value=.52
 link(noise.outputs['Fac'],bump.inputs['Height'])
 if bs.inputs['Normal'].is_linked:link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
 link(bump.outputs[0],bs.inputs['Normal'])
 # 年轮周边受干裂形成放射线，色差随材质变化。
 wave=node('TexWave',-443,1350);wave.wave_type='RINGS';wave.rings_direction='Z'
 wave.inputs['Scale'].default_value=4.92;wave.inputs['Distortion'].default_value=3.1
 link(a.outputs['Vector'],wave.inputs['Vector'])
 r=node('ValToRGB',-86,1379);r.color_ramp.elements[0].position=.048;r.color_ramp.elements[1].position=.223
 r.color_ramp.elements[0].color=(.39,.32,.22,1);r.color_ramp.elements[1].color=(1.07,1.012,.986,1)
 link(wave.outputs['Fac'],r.inputs[0])
 cb=node('MixRGB',241,1451);cb.blend_type='MULTIPLY';cb.inputs[0].default_value=.432
 link(bs.inputs['Base Color'].links[0].from_socket,cb.inputs[1]);link(r.outputs[0],cb.inputs[2]);link(cb.outputs[0],bs.inputs['Base Color'])
def make(v):
 src=B/'m50';d=B/v;assert v in ('m51','m52')
 file=src/'store_module689.blend';out=d/file.name;d.mkdir(exist_ok=True)
 assert not out.exists() and not (d/'timber.json').exists()
 assert sha(file)==read(src/'yuhang_daylight.json')['packs'][file.name]
 bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
 s=bpy.context.scene;rng=random.Random(7412027)
 before={o.name:list(o.location)for o in s.objects}
 results={}
 for o in list(s.objects):
  if not any(q in o.name for q in ('西垛','东墙柴','柴垛第一步')):continue
  if o.type!='MESH':continue
  results[o.name]=split(o,rng)
 print('STOCK',len(results),list(results)[:3],flush=True)
 assert len(results)==29
 counts=[]
 for mat in bpy.data.materials:
  if '木芯'in mat.name and mat.node_tree:
   tone(mat);counts.append(mat.name)
 assert len(counts)==4
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(out),use_scripts=False)
 s=bpy.context.scene
 assert {o.name:list(o.location)for o in s.objects}==before
 for n,rec in results.items():
  obj=s.objects[n];assert len(obj.data.vertices)==rec['vertices']and '树心'in obj.data.attributes
 row=dict(program=sha(Path(__file__)),annualRings=sha(B/'grain692.py'),source=sha(file),module=sha(out),changes=results,shaders=counts,count=len(before))
 (d/'timber.json').write_text(json.dumps(row,indent=2,ensure_ascii=False),'utf8')
 print('WOOD',row['module'],sum(q['logs']for q in results.values()),flush=True)
if __name__=='__main__':make(sys.argv[-1])
