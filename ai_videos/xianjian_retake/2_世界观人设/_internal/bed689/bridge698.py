"""证明正门、柴垛、暗口和楼上开阔区的相邻区段确实首尾相接。另复核西侧矮物件与板缝。"""
from pathlib import Path
import sys,json,math
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from handhold698 import *
def run(ver,site,stamp):
 d=root/ver;src=d/(site+'_689.blend');sig=digest(src)
 docs={};sources={}
 for name in ['actor_store','actor_bed','ascent_first','grip_v2','aperture_first','westrow_v1']:
  f=d/(site+'_'+name+'.json')
  sources[name]=digest(f);docs[name]=json.loads(f.read_bytes())
  assert docs[name]['project']==sig
 booth=docs['westrow_v1'];store=docs['actor_store']['trace'];bed=docs['actor_bed']['trace']
 ap=docs['aperture_first'];rise=docs['ascent_first'];grip=docs['grip_v2']
 origin=V(rise['origin'])
 assert max(math.dist(pa,pr)for pa,pr in zip((rise['entry'][0],ap['paths'][1]['nodes'][0]),(grip['start'],grip['end'])))<.00001
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
 s=bpy.context.scene;h=s.objects[LID]
 h.rotation_euler.x=-radians(88);bpy.context.view_layer.update()
 deps=bpy.context.evaluated_depsgraph_get()
 verts=[];faces=[];names=[]
 for q in s.objects:
  if q.hide_render or q.hide_viewport or q.type not in {'MESH','CURVE','SURFACE'}:continue
  ob=q.evaluated_get(deps);coords=[ob.matrix_world@V(v) for v in ob.bound_box]
  if any(max(v[j]for v in coords)<l or min(v[j]for v in coords)>u for j,(l,u)in enumerate(((5.23,10.71),(1.25,5.9),(-.15,5.77)))):continue
  v,f=rigid(q,deps);n=len(verts)
  verts.extend(v);faces.extend(tuple(j+n for j in tri)for tri in f);names.extend([q.name]*len(f))
 room=mesh_tree(verts,faces)
 print('SOURCE',site,len(names),flush=True)
 def world(row):return [*list(V(row[:3])+origin),row[3]]
 start=rise['steps'][0];tread=[start[0]+origin.x,rise['y']+origin.y,start[1]+.003,math.pi]
 prior=store[161][2:6]
 y0=prior[-1]-2*pi;assert 0<y0<pi
 lower=[prior,[*prior[:3],math.pi+2*pi],[*tread[:3],3*pi]]
 clear=world(ap['paths'][1]['nodes'][-1]);roomstart=bed[313][2:6]
 upper=[clear,[*roomstart[:3],clear[-1]],roomstart]
 assert math.dist(world(booth['approach'][0][1]),bed[-1][2:5]+[math.pi])<.00001
 def pose(x,y,z,theta):
  v,f,parts,_=body.mannequin(x,y,z,theta)
  bvh=mesh_tree(v,f);hits=sorted(set((parts[i],names[j]) for i,j in bvh.overlap(room)))
  ground=[]
  for side in ['左','右']:
   indices=set(p for j,tag in enumerate(parts)if tag==side+'靴'for p in f[j])
   feet=[v[p]for p in indices if abs(v[p].z-z)<.00001]
   assert len(feet)==12
   rows=[]
   for point in feet:
    hit=room.ray_cast(point+Z*.047,-Z,.095)
    if hit[2]is not None: rows.append([names[hit[2]],round(hit[-1]-.047,6)])
   support=[x[1]for x in rows if -.001<=x[1]<=.011]
   ground.append([len(rows),len(support),min(support,default=None),max(support,default=None),sorted(set(x[0]for x in rows))])
  return [hits,ground]
 def segment(seq):
  raw=[]
  for i,(a,b)in enumerate(zip(seq,seq[1:])):
   ct=max(math.ceil(math.dist(a[:3],b[:3])/.009),math.ceil(abs(a[3]-b[3])/.018))
   raw.extend([[mix(x,y,n/ct)for x,y in zip(a,b)]for n in range(int(i!=0),ct+1)])
  return raw
 traces={}
 for key,points in [('store_to_tread',segment(lower)),('opening_to_bed',segment(upper)),('chest',[world(i[1])for i in booth['approach']])]:
  postures=[[p,*pose(*p)]for p in points]
  collisions=[(i,q[1][:2])for i,q in enumerate(postures)if q[1]]
  low=min((v[1],i) for i,q in enumerate(postures)for v in q[2])
  print(key,len(points),'hits',len(collisions),collisions[:2],'min',low,postures[low[-1]][2],flush=True)
  traces[key]=dict(positions=postures,collisions=collisions,low=low)
 assert digest(src)==sig
 dest=d/(site+'_tie_'+stamp+'.json');assert not dest.exists()
 data=dict(site=site,project=sig,sources=sources,program=digest(Path(__file__)),layout=digest(d/(site+'_layout.json')),localTriangles=len(names),links=[lower,upper],traces=traces,scope='本次将柴房进门区连接至第一板，顶部对齐扶杆组，落脚后对齐楼上入口区，西墙另查靴底各十二点。只核对虚拟替身体积及足下支撑，不模拟步态、负重或动力学。')
 dest.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
if __name__=='__main__':run(*sys.argv[sys.argv.index('--')+1:])
