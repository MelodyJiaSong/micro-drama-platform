"""对开放门洞、树身、低位障碍与相机逐项实测。只读取构建成品。"""
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from walk import *
from rehearsal import evaluate
def borders(o):
 xyz=list(zip(*(o.matrix_world@Vec(q) for q in o.bound_box)))
 return tuple([min(q)for q in xyz]),tuple([max(q)for q in xyz])
def overlaps(a,b):
 l,h=a;p,q=b
 return all(l[i]<q[i] and h[i]>p[i]for i in range(3))
def arbor(s):
 dg=bpy.context.evaluated_depsgraph_get()
 wood={};build={};cache={};trunks=defaultdict(int)
 for o in s.objects:
  if o.type!='MESH'or o.hide_render:continue
  k=o.get('part','')
  if o.name.startswith(('枝干','林叶','树干','枝桠','稀疏树冠')):wood[o]=borders(o);trunks[o.name.split('.')[0]]+=1
  if k.split('.')[-1]in ('walls','roof','doors','frames','lintels','windows') or any(q in o.name for q in ('外石墙','坡顶','石过梁','后护墙','门前西壁','门前东壁','正门槛','门匾','扶壁')):build[o]=borders(o)
 def tree(o):
  if o not in cache:
   a=o.evaluated_get(dg);m=a.to_mesh();m.calc_loop_triangles()
   coords=[a.matrix_world@v.co for v in m.vertices];idx=[list(t.vertices)for t in m.loop_triangles]
   cache[o]=BVHTree.FromPolygons(coords,idx,all_triangles=True);a.to_mesh_clear()
  return cache[o]
 hits=[];tested=0
 series=defaultdict(list)
 for b,bb in build.items():series[b.get('part','')].append(b.name)
 import numpy as np
 bodies=list(build);bounds=np.array([build[o]for o in bodies],dtype=np.float64)
 for o,box in wood.items():
  if not len(bodies):break
  mask=np.logical_and(bounds[:,0,:]<box[1],bounds[:,1,:]>box[0]).all(axis=1)
  for j in np.flatnonzero(mask):
   b=bodies[j];bb=build[b];assert overlaps(box,bb)
   tested+=1;ix=tree(o).overlap(tree(b))
   if ix:hits.append(dict(branch=o.name,wall=b.name,pairs=len(ix)))
 return dict(plants=trunks,buildings={k:len(t)for k,t in series.items()},candidates=tested,hits=hits)
def routes(Q):
 tests={}
 # Walk, turn in place and carry a 34 cm object in the shadow of the door frame.
 for name,path,w in [
 ('门外贴墙西向横移',[(2.087,-.633),(.517,-.633),(-.617,-.633),(-2.143,-.633)],.271),
 ('双人交错入门',[(-.344,-2.456),(-.351,.72),(-.542,2.743),(-.541,4.48),(-.57,8.97),(-.539,11.54)],.259),
 ('双人交错出门',[(.52,11.73),(.54,8.01),(.456,4.477),(.36,1.016),(.35,-1.439)],.259),
 ('殿至西翼',[(0,11.044),(-1.57,15.74),(-4.47,18.764),(-4.47,22.262),(-4.47,28.26)],.261),
 ('殿至清泉',[(0,11.044),(4.12,15.34),(5.6,18.34),(5.6,22.3),(5.6,26.611),(5.65,27.09)],.267),
 ('由池侧进侧室',[(5.6,27.112),(4.5,27.116),(2.75,27.117),(1.68,27.065),(1.68,26.324),(1.71,24.213),(1.4,23.436),(-.62,23.38)],.222),
 ('石径转门跟拍',[(3.54,-13.778),(3.55,-11.412),(3.51,-8.641),(3.159,-7.18),(.652,-5.401),(.18,-3.428),(0,-2.241),(0,.61),(0,3.874)],.327)]:
  tests[name]=Q.route(follow(path),.031,w,True)
 # A lens head with dolly swept horizontally, including both ends of each segment.
 cams={}
 for name,points in {
 '桥上推进':[(3.54,-39.56,1.51),(3.54,-27.361,1.539),(3.54,-15.005,1.59),(3.54,-8.927,1.62)],
 '宫门推进':[(.423,-5.248,1.57),(.034,-2.263,1.7),(.023,.91,1.61),(.07,4.482,1.483),(.133,9.888,1.536)],
 '殿内横移':[(6.147,15.8,2.11),(1.656,15.351,2.115),(-1.97,15.32,1.61),(-3.6,15.4,1.09)],
 '药室靠近':[(-4.48,22.042,1.52),(-4.48,27.063,1.56),(-4.965,29.372,1.51)],
 '花榻慢推':[(1.68,26.957,1.59),(1.68,24.632,1.64),(1.211,23.712,1.435),(.077,23.261,1.21)],
 '水阶上摇':[(3.917,27.671,.763),(4.15,28.87,1.22),(4.352,29.748,1.93)]}.items():
  clearance=.651;hits=Counter();near=None;n=0
  for a,b in follow(points):
   a,b=Vec(a),Vec(b);j=math.ceil((b-a).length/.032)
   for i in range(j+1):
    v=a.lerp(b,i/j);n+=1
    pt,mat,d=Q.wall.near(v,max(.153,clearance))
    if not mat:continue
    if d<clearance:clearance=d;near=[mat,list(v)]
    if d<.153:hits[mat]+=1
  cams[name]=dict(path=points,samples=n,radius=.153,clearance=min(.65,clearance),nearest=near,hits=hits)
 return tests,cams
def audit(ver,k):
 dst,meta,s=load(ver,k)
 report=dict(project=meta['project'],opening={},paths={},issues=[],survey=[],turns=[],dependencies=[],verifiedCameras={},materials={})
 f=dst/(k+'_technical.json')
 def record():
  save(f,report)
 dg=bpy.context.evaluated_depsgraph_get()
 for im in bpy.data.images:
  if im.source in ('FILE','TILED')and im.users>0 and not im.packed_file:report['dependencies'].append(im.name)
 if bpy.data.libraries:report['dependencies']+=[a.filepath for a in bpy.data.libraries]
 if report['dependencies']:report['issues'].append('存在未打包依赖')
 for m in bpy.data.materials:
  if m.get('扫描'):report['materials'][m.name]=dict(source=m['扫描'],metres=m['单幅米'])
 for ob in s.objects:
  if ob.type=='CAMERA':
   c=ob.data
   report['verifiedCameras'][ob.name]=dict(eye=list(ob.matrix_world.translation),look=list(ob.matrix_world.to_quaternion()@Vec((0,0,-1))),lens=c.lens,near=c.clip_start,far=c.clip_end,span=c.ortho_scale if c.type=='ORTHO'else None)
 if meta.get('木作接合'):
  from trusswork import verify as inspect_joinery
  report['工艺']=inspect_joinery(s,meta)
 if meta.get('宫门山茶'):
  from coleus import verify as inspect_garden
  report['园庭']=inspect_garden(s,meta,k)
 if meta.get('殿内方位验收'):
  from lantern import verify as inspect_altar
  report['炉案']=inspect_altar(s,meta,k)
  assert report['炉案']==meta['殿内方位验收']
 if meta.get('泉室接触'):
  from lakepin import recheck as inspect_pool
  report['池室承托']=inspect_pool(s,meta,k)
  assert len(report['池室承托']['瓶架'])==(30 if k=='shuiyue_cut' else 0)
 report['arbor']=arbor(s);print('枝干复核',len(report['arbor']['hits']),str(report['arbor']['hits'][:3]),flush=True)
 if report['arbor']['hits']:report['issues'].append('树木与建筑相交')
 record()
 Q=Survey(s);src='shuiyue_after' if k.endswith('after') else 'shuiyue'
 site=read(base/(src+'_site.json'))
 report['opening']={t:Q.port(p['origin'])for t,p in site['links'].items()}
 for name,door in report['opening'].items():
  if door.get('problem')or door['width']<1.19 or door['height']<2.153:report['issues'].append('门洞 '+name)
 report['paths'],report['cameras']=routes(Q)
 for name,r in report['paths'].items():
  print(name,r['events'],flush=True)
  if r['events']:report['issues'].append('路线 '+name)
 for name,c in report['cameras'].items():
  if c['hits']:report['issues'].append('相机 '+name)
 for room,point in [('门槛',(0,.93)),('红毯',(.31,5.18)),('供案前',(-2.213,14.186)),('偏室门',(1.732,24.868)),('花径',(3.64,-10.148)),('桥栏间',(3.54,-27.46)),('石阶边',(6.38,28.23)),('丹房',(-5.36,28.27))]:
  x,y=point;z,tile=Q.sole(x,y);errors=Counter()
  radii=[(.178,.17,.041),(.823,.222,0),(1.101,.359,.143),(1.342,.239,.042),(1.665,0,.121)]
  for i in range(72):
   angle=2*pi*i/72
   for h,r,thickness in radii:
    pt,mat,d=Q.wall.near((x+r*cos(angle),y+r*sin(angle),z+h),max(.068,thickness))
    if mat:errors[mat]+=1
  report['turns'].append(dict(area=room,position=[x,y,z],stepDegrees=5,hits=errors,support=tile))
  if not tile or errors:report['issues'].append('转身 '+room)
 record()
 def measured():
  # A downloadable northern scene stops at the actual map transition to the maze.
  # The island assembly keeps the full coast and its marsh approaches.
  if not meta.get('grid'):
   yield from journeys(k);return
  zone={name:{tuple(p):q for p,q in rows}for name,rows in meta['grid'].items()}
  yield '主殿与两翼',grid(zone['shuiyue']),.063,.214
  yield '殿前',grid(zone['stonegate']),.058,.214
  yield '内外门槛',[(zone['shuiyue'][a,79],zone['stonegate'][z,6])for a in [110,111,112]for z in [71,72]],.034,.269
  for name,segments,pitch,rad in journeys(k):
   if name in ('主殿与两翼','殿前','内外门槛'):continue
   if meta.get('studyArea')=='north'and name not in ('长桥至殿','东墓道','西墓道','地图17'):continue
   yield name,segments,pitch,rad
 if meta.get('grid'):
  from lightwell import lintel
  report['fenestration']=lintel(s,meta)
  if report['fenestration']['issues']:report['issues'].append('借光窗射线异常')
  print('借光窗',len(meta['transoms']),str(report['fenestration']['issues'][:2]),flush=True)
 for label,pairs,pitch,width in measured():
  rec=Q.route(pairs,pitch,width,False)
  rec['name']=label;rec['segments']=len(pairs)
  report['survey'].append(rec)
  if rec['events']:report['issues'].append('通行 '+label)
  print(label,rec['samples'],rec['events'],flush=True)
  record()
 people=meta['rehearsal']
 issues,heads=evaluate(None,people,Q,s)
 report['cast']=dict(people=people,collisions=issues,sightlines=heads)
 if issues:report['issues'].append('排演关节')
 if meta.get('内殿版本'):
  from niche import chest_check
  from supports import touch
  from retinue import resting
  from repose import resolve
  report['chest']=chest_check(s,meta)
  report['contact']={a:touch(s,meta,a,False)for a in ('palace','hallway')}
  if k=='shuiyue_after':report['after']=resting(s,meta,False)
  checks=resolve(s,meta,False)
  report['setRecheck']=checks
  report['issues'].extend(checks['issues'])
 print('总项',report['issues'],str(issues)[:281],flush=True);record()
if __name__=='__main__':
 ver,*keys=sys.argv[sys.argv.index('--')+1:]
 for k in keys:audit(ver,k)
