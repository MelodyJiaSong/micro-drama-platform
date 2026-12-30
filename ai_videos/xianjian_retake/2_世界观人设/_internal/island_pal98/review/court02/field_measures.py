import sys
sys.dont_write_bytecode=True
import bpy, json, hashlib, re, os, math
from mathutils import Vector
from pathlib import Path
from collections import Counter,defaultdict
x=Path(__file__).resolve().parents[2]
c=x/'review/court02'
p=x/'review/pond02'
assert bpy.app.version[:2]==(5,2)
scene=bpy.context.scene
fp=Path(bpy.data.filepath)
proj=hashlib.sha256(fp.read_bytes()).hexdigest()
assert proj=='661340f04e55d63287b0ec75be28d103faea4b038a2d0546b3e60a4db3445b19'
def put(f,s):
 assert f.parent in (c,p) and not (f.parent/'receipt.json').exists()
 with f.open('x',encoding='utf8') as out: json.dump(s,out,ensure_ascii=False,indent=1)
def v(a): return [round(float(i),6) for i in a]
def bounds(o):
 b=[o.matrix_world@Vector(corner) for corner in o.bound_box]
 return [v(map(min,zip(*b))),v(map(max,zip(*b)))]
def cam(o):
 return dict(pos=v(o.matrix_world.translation),direction=v(-o.matrix_world.col[2].xyz),type=o.data.type,lens=round(o.data.lens,4),sensor=round(o.data.sensor_width,4),clip=v((o.data.clip_start,o.data.clip_end)),ortho=round(o.data.ortho_scale,4))
import numpy as np
import bpy_extras.object_utils as U
import itertools,time
from mathutils import Matrix
from functools import lru_cache
from math import cos,sin,pi,dist,ceil
from mathutils.geometry import intersect_ray_tri
T=time.perf_counter()
def progress(*s):print('TIME',round(time.perf_counter()-T,2),*s,flush=True)
def raw(o):
 if o.parent is not None:return raw(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis
 return o.matrix_basis.copy()
def title(ob):return re.sub(r'\.\d+$','',ob.name)
def coords(ob,mat):
 pts=np.empty(len(ob.data.vertices)*3,np.float32);ob.data.vertices.foreach_get('co',pts)
 ar=pts.reshape(-1,3)
 return ar@np.array(mat.to_3x3(),dtype=np.float64).T+np.array(mat.translation)
def join_box(bb):return [v(map(min,zip(*(q[0] for q in bb)))),v(map(max,zip(*(q[1] for q in bb))))]
def round6(a):return round(float(a),6)
def asbox(pts):return [v(pts.min(0)),v(pts.max(0))]
def flat(z):return v((z[0],z[1]))
def pt(ob):return v(raw(ob).translation)
def linedist(a,b,delta):
 n=max(1,ceil(dist(a,b)/delta))
 return [tuple(x+(y-x)*i/n for x,y in zip(a,b)) for i in range(n)]
def gridline(nodes,step):return [pt for i in range(len(nodes)-1) for pt in linedist(nodes[i],nodes[i+1],step)]+[nodes[-1]]
def radial(r,count):return [(r*cos(i*2*pi/count),r*sin(i*2*pi/count)) for i in range(count)]
geometry=json.loads((x/'basin08/lotus_map.json').read_bytes())
dep=bpy.context.evaluated_depsgraph_get()
allraw={o.name:o for o in scene.objects}
castcollection=next(co for co in bpy.data.collections if co.name.startswith('18 · 人体尺度'))
castnames={o.name for o in castcollection.all_objects}
searchteams=('courtyard','lotuslake','stonegate')
def names(txt):return [ob for ob in scene.objects if title(ob)==txt]
castcos={co.name.split(' ')[0]:co for co in bpy.data.collections if co.name.split(' ')[0] in searchteams and ' · ' in co.name and any(o.name in castnames for o in co.objects)}
progress('ACTORS',{n:len(co.objects) for n,co in castcos.items()})
common=dict(engine=bpy.app.version_string,threads=scene.render.threads,blend=proj,unit=scene.unit_settings.system,scale=scene.unit_settings.scale_length,axis='东X 北Y 高Z',snapshot=dict(meshes=len(bpy.data.meshes),objects=len(scene.objects),vertex=sum(len(o.vertices) for o in bpy.data.meshes),faces=sum(len(o.polygons) for o in bpy.data.meshes)))
ct={**common,'space':'lotus.courtyard'};pd={**common,'space':'lotus.lotuslake'}
boxes={};objs={};transforms={};inv={};stepfloor=set();soft=set()
for ob in scene.objects:
 if ob.name in castnames or ob.type not in ('MESH','CURVE','FONT','SURFACE') or ob.hide_render:continue
 ev=ob.evaluated_get(dep);bb=bounds(ev)
 if any(bb[0][i]>mx or bb[1][i]<mn for i,(mn,mx) in enumerate([(-14,20),(-49,6),(-3,70)])):continue
 if not ev.matrix_world.to_3x3().determinant():continue
 key=ob.name
 boxes[key]=bb;objs[key]=ev
 transforms[key]=ev.matrix_world.copy()
 inv[key]=ev.matrix_world.inverted_safe()
 if title(ob).startswith(('草甸与野径','石径褐土','圆砾散铺','石隙草与砾','小砾延接','殿周散水','桥面整石','接埠长桥承层','接埠衬层','桥身续石','洞天岸基','石埠面','整铺砂岩','石地衬层','绒毯','石阶','池岸地面','花径与落英','桥面阴刻','地坪','门槛','地衬','宫门地面','接壤地面','方石','门口整石','过门石','门前衬层','踏步','半湿砾','压边石','台基')) or bb[1][2]<=0.06 and bb[1][2]>=-.12:
  stepfloor.add(key)
 if title(ob).startswith(('叶片','林叶','叶丛','蕨叶','莲叶','荷叶','气泡','贴水','山花','稀疏树冠','莲茎','花瓣','枝梗','长桥林樾 · 灌木','长桥林樾 · 近山','莲瓣','蕊点')):soft.add(key)
progress('TARGETS',len(objs),len(stepfloor))
@lru_cache(None)
def binlist(lx,ly,ux,uy):
 return [(key,b) for key,b in boxes.items() if b[0][0]<=ux and b[0][1]<=uy and b[1][0]>=lx and b[1][1]>=ly]
def meets(a,h,b):
 low,high=0.,1.
 for i in range(3):
  if abs(h[i])<1.e-9:
   if a[i]<b[0][i]-1e-6 or a[i]>b[1][i]+1e-6:return False
   continue
  lo=(b[0][i]-a[i])/h[i];hi=(b[1][i]-a[i])/h[i]
  low=max(low,min(lo,hi));high=min(high,max(lo,hi))
  if high<low:return False
 return True
def ray(a,q,kind='all',filter_names=None,ignore=None):
 a=Vector(a);q=Vector(q);h=q-a;length=h.length
 if length<1.e-7:return None
 hits=None
 for key,bb in binlist(math.floor(min(a.x,q.x)),math.floor(min(a.y,q.y)),math.ceil(max(a.x,q.x)),math.ceil(max(a.y,q.y))):
  if ignore and key in ignore:continue
  if kind=='support' and key not in stepfloor:continue
  if kind=='solid' and key in soft:continue
  if filter_names is not None and key not in filter_names:continue
  if not meets(a,h,bb):continue
  m=inv[key];pos=m@a;vec=(m@q)-pos
  if vec.length<1e-9:continue
  if objs[key].type!='MESH':continue
  valid,loc,n,ix=objs[key].ray_cast(pos,vec.normalized(),distance=vec.length+1e-6,depsgraph=dep)
  if valid:
   world=transforms[key]@loc;ds=(world-a).length
   if ds<length+1.e-5 and (hits is None or ds<hits[0]):hits=(ds,key,world)
 return hits
def shot(a,q,kind='all',**kw):
 h=ray(a,q,kind,**kw)
 return [round6(h[0]),h[1],v(h[2])] if h else None
def floor(x0,y0):
 h=ray((x0,y0,.25),(x0,y0,-.3),'support')
 return [round6(h[2].z),h[1]] if h else [None,None]
def comp(test):
 return {'n':len(test),'min':min(test),'max':max(test)} if test else {'n':0}
def loadcast(group):
 co=castcos[group]
 obs=list(co.objects)
 hips=sorted([o for o in obs if title(o)=='胯部'],key=lambda o:o.name)
 actors=[dict(hip=o.name,base=pt(o),members={},hidden=[co.hide_render,co.hide_viewport]) for o in hips]
 for ob in obs:
  if ob.type!='MESH':continue
  name=title(ob)
  if name!='手持小匣':
   idx=next((i for i,h in enumerate(hips) if ob.name[len(name):]==h.name[len('胯部'):]),None)
  else:idx=None
  if idx is None:idx=min(range(len(hips)),key=lambda i:dist(pt(hips[i])[:2],pt(ob)[:2]))
  entry=actors[idx];m=raw(ob);pts=coords(ob,m);bb=asbox(pts)
  entry['members'][name]={'id':ob.name,'bounds':bb,'centre':pt(ob),'material':ob.data.materials[0].name if ob.data.materials else None,'world_location':v(ob.matrix_world.translation),'hide_render':ob.hide_render}
  if name.endswith('足'):
   low=pts[pts[:,2]<pts[:,2].min()+.012]
   pts0=sorted(pts,key=lambda q:q[2])[:1]
   ft=[]
   for a in low:
    f=floor(*a[:2])
    if f[0]!=None:ft.append([round6(a[2]-f[0]),f[1]])
   entry['members'][name]['sole']=dict(minVertex=v(pts0[0]),centre_floor=floor(*pt(ob)[:2]),clearance=comp([a[0] for a in ft]),supports=dict(Counter(a[1] for a in ft)))
 for h in actors:
  bb=join_box([r['bounds'] for r in h['members'].values()]);h['box']=bb
  h['dimensions']=v(np.subtract(*reversed(bb)))
  h['xy_radius_max']=round6(max(dist(h['base'][:2],xy) for item in h['members'].values() for xy in itertools.product(*zip(item['bounds'][0][:2],item['bounds'][1][:2]))))
  if '手持小匣' in h['members']:
   obj=h['members']['手持小匣']; h['boxProp']={'id':obj['id'],'size':v(np.subtract(*reversed(obj['bounds']))),'height':obj['centre'][2],'grip_centre_offsets':[round6(dist(h['members'][arm]['centre'],obj['centre'])) for arm in ('左掌','右掌')]}
 return actors
ct['people']=loadcast('courtyard');pd['people']=loadcast('lotuslake')
if 'stonegate' in castcos:ct['gateway_test']=loadcast('stonegate')
progress('PEOPLE',[(t['hip'],t['base'],t['dimensions'],t['xy_radius_max']) for t in ct['people']+pd['people']])
for group,result in [('courtyard',ct),('lotuslake',pd)]:
 result['cameraMatch']={};result['anchorMatch']={}
 for name,place in geometry.items():
  if place['room']!=group:continue
  for k,f in place['views'].items():
   ob=allraw[f['camera']];cl=cam(ob);dif=(Vector(f['target'])-Vector(f['eye'])).normalized()
   result['cameraMatch'][f['camera']]={'data':cl,'eyeErr':round6(dist(cl['pos'],f['eye'])),'axisErr':round6(dist(cl['direction'],dif)),'lensErr':round6(abs(ob.data.lens-f['lens'])),'spanErr':round6(abs(ob.data.ortho_scale-f['span'])) if f['span'] is not None else None,'sensorErr':round6(abs(ob.data.sensor_width-f['sensor'])),'nearFarErr':round6(dist(cl['clip'],[f['near'],f['far']])),'shiftErr':round6(dist(f['shift'],[ob.data.shift_x,ob.data.shift_y])),'ratioErr':round6(abs(scene.render.resolution_y/scene.render.resolution_x-f['ratio']))}
  for label,an in place['anchors'].items():
   ob=allraw.get(an[0])
   if ob is None:result['anchorMatch'][label]=[an,'missing'];continue
   result['anchorMatch'][label]={'declared':an,'actual':pt(ob),'delta':round6(dist(pt(ob),an[1:])),'envelope':bounds(ob)}
progress('ANCHORS',ct['anchorMatch'],pd['anchorMatch'])
def passage(nodes,step=.082,r=.323):
 pts=gridline(nodes,step);zseries=[];sweep=Counter();tests=0;obstacles=[];ob=set();spots=[]
 for i,(xx,yy) in enumerate(pts):
  f,key=floor(xx,yy)
  if f is None:
   obstacles.append([i,xx,yy,'void']);continue
  zseries.append(f);sweep[key]+=1
  if i==0 or i==len(pts)-1 or i%15==0:spots.append([i,*v((xx,yy,f)),key])
  for u,w in [(0,0)]+radial(r,12):
   runs=ray((xx+u,yy+w,f+.065),(xx+u,yy+w,f+1.86),'solid');tests+=1
   if runs:
    if runs[1] not in ob:obstacles.append([i,*v((xx,yy,f)),runs[1],v(runs[2])]);ob.add(runs[1])
 return dict(nodes=nodes,radius=r,step=step,stops=len(pts),tests=tests,hitNames=sorted(ob),problems=obstacles[:30],support=comp(zseries),maxDelta=round6(max([abs(x-y) for x,y in zip(zseries,zseries[1:])] or [0])),supportTypes=Counter(re.sub(r'\.\d+$','',k) for k in sweep),stations=spots)
def turn(xx,yy,rad):
 f,k=floor(xx,yy)
 if f is None:return [xx,yy,'void']
 obstacles=[];n=0
 for z in (.145,.45,.75,1.05,1.35,1.64,1.81):
  for u,w in radial(rad,36):
   n+=1
   h=shot((xx,yy,f+z),(xx+u,yy+w,f+z),'solid')
   if h:obstacles.append([z,h])
 return dict(origin=[xx,yy,f],support=k,radius=rad,n=n,blocked=len(obstacles),first=obstacles[:6])
def horizontal(xx,yy,z,span):
 sides=[shot((xx,yy,z),(xx+dx,yy,z),'solid') for dx in [-span,span]]
 return [xx,yy,z,sides,round6(sum(m[0] for m in sides)) if all(sides) else None]
def gate():
 a=[horizontal(0,y,z,2.3) for y in [-.16,-.12,0,.12,.16] for z in [.09,.25,1.,1.6,2.2,2.56]]
 b=[shot((xx,y,.08),(xx,y,5.),'solid') for xx in [-.76,-.37,0,.37,.76] for y in [-.16,-.10,0,.10,.16]]
 return dict(width_samples=a,overhead=b,width=comp([s[-1] for s in a if s[-1]]),underside=comp([s[-1][2] for s in b if s]),levels=[[yy,floor(0,yy)]for yy in [-.34,-.21,-.16,-.1,0,.1,.19,.24,.4]],jamb={k:v for k,v in boxes.items() if k.startswith('正门槛')})
ct['gate']=gate()
ct['paths']={'road':passage([(3.54,-15.2),(3.54,-13.321),(3.54,-10.35),(3.49,-8.12),(3.26,-6.8),(1.75,-5.36),(.35,-4.0),(0,-2.66),(0,-.15),(0,1.2)]),'across':passage([(2.69,-10.39),(4.53,-10.39)]),'side':passage([(0,-3.35),(-2.3,-3.35),(-3.96,-4.03),(-5.27,-4.80)])}
pd['paths']={str(xx):passage([(xx,-44.5),(xx,-42.6),(xx,-30.),(xx,-20.),(xx,-13.321)],.083) for xx in (2.93,3.54,4.15)}
pd['paths']['switch']=passage([(2.93,-40.0),(4.15,-40.0),(4.15,-30.3),(2.93,-29.55),(2.93,-26.),(4.15,-25.),(4.15,-15.55),(2.93,-15.55)])
for result,more in [(ct,[(3.54,-10.35),(0,-.05),(-4.3,-4.55)]),(pd,[(3.54,-14.464),(3.54,-31.4),(3.54,-42.85)])]:
 result['turns']=[turn(*h['base'][:2],max(.50,h['xy_radius_max']+.01)) for h in result['people']]+[turn(*xy,.52) for xy in more]
 progress(result['space'],[(key,a['stops'],a['support'],a['maxDelta'],a['problems'][:2]) for key,a in result['paths'].items()],[(q['origin'],q['radius'],q['blocked']) if type(q)==dict else q for q in result['turns']])
progress('GATE',ct['gate']['width'],ct['gate']['underside'])
def closest_to(x0,y0,prefix,span=1.5):
 return [o for o in scene.objects if o.name.startswith(prefix) and dist(pt(o)[:2],(x0,y0))<span]
def study_statues():
 anchors=sorted([o for o in scene.objects if title(o)=='莲座底' and -45<pt(o)[1]<-8],key=lambda o:pt(o)[1])
 by={ob.name:[ob] for ob in anchors}
 for ob in scene.objects:
  if not ob.name.startswith('雕 · ') or ob.type!='MESH':continue
  bb=bounds(ob);mid=[(q+w)*.5 for q,w in zip(*bb)]
  base=min(anchors,key=lambda q:dist(pt(q)[:2],mid[:2]))
  if dist(pt(base)[:2],mid[:2])<1:by[base.name].append(ob)
 result=[]
 for ob in anchors:
  group=by[ob.name];bb=join_box([asbox(coords(o,o.matrix_world)) for o in group])
  sel=next(o for o in group if '掌中石莲' in o.name)
  hand=asbox(coords(sel,sel.matrix_world))
  s={'origin':pt(ob),'part_count':len(group),'polygons':sum(len(o.data.polygons) for o in group),'envelope':bb,'true_height':round6(bb[1][2]-bb[0][2]),'lotus':hand,'y_lotus_to_base':round6((hand[0][1]+hand[1][1])*.5-pt(ob)[1]),'base_support':floor(*pt(ob)[:2]),'names':[o.name for o in group]}
  result.append(s)
 return result
ss=study_statues()
for result,sub in [(ct,ss[2:]),(pd,ss[:2])]:
 result['statues']=sorted(sub,key=lambda s:s['origin'][0])
 a0,a1=result['statues']
 result['innerGap']=round6(a1['envelope'][0][0]-a0['envelope'][1][0])
progress('STATUES',[(q['origin'],q['true_height'],q['part_count'],q['y_lotus_to_base']) for q in ss])
pd['bridgeParts']={}
for name in ['桥面整石','桥身续石','石栏望柱','莲苞柱头','云栏','莲苞托','桥墩压顶','桥墩错缝块石','接埠长桥承层','石埠面','石梁 · ','贴水睡莲 · 近处','复瓣式如意纹 · 勾云','桥面阴刻 · 碎苔','莲苞压线']:
 lst=[(k,bb)for k,bb in boxes.items() if (k.startswith(name) if name in ['石梁 · ','贴水睡莲 · 近处'] else title(objs[k])==name)]
 pd['bridgeParts'][name]={'count':len(lst),'bb':join_box([bb for k,bb in lst]) if lst else None,'sample':lst[:2]}
ys=sorted({round6((bb[0][1]+bb[1][1])*.5) for k,bb in boxes.items() if k.startswith('石栏望柱')})
widths=[horizontal(3.54,y,z,1.91) for y in ys+[(a+b)*.5 for a,b in zip(ys,ys[1:])] for z in [.24,.50,.77,.935,1.055,1.12,1.25]]
pd['widths']=dict(points=ys,tests=len(widths),span=comp([q[-1] for q in widths if q[-1]]),minimum=min([q for q in widths if q[-1]],key=lambda q:q[-1],default=None),examples=widths[:7]+widths[-7:])
def linkbridge():
 spans=[];pier=[]
 for key,bb in boxes.items():
  if not key.startswith(('桥面整石','桥身续石')):continue
  for xx in [2.48,4.60]:
   yy=(bb[0][1]+bb[1][1])*.5
   h=shot((xx,yy,bb[0][2]-.00002),(xx,yy,-.8),filter_names={n for n in boxes if n.startswith('石梁 · ')})
   spans.append([key,xx,yy,h[1] if h else None,round6(bb[0][2]-h[2][2]) if h else None])
 for name,bb in boxes.items():
  if not name.startswith('桥墩压顶'):continue
  for x0 in (2.48,4.60):
   yy=(bb[0][1]+bb[1][1])*.5
   hits=[shot((x0,yy+d,bb[1][2]+.00002),(x0,yy+d,.0),filter_names={n for n in boxes if n.startswith('石梁 · ')})for d in (-.11,.11)]
   pier.append([name,x0,yy,[(h[1],round6(h[2][2]-bb[1][2])) if h else None for h in hits]])
 return dict(slabs=spans,caps=pier)
pd['interface']=linkbridge()
progress('BRIDGE',pd['widths']['minimum'],len(pd['interface']['slabs']))
def viewcheck(camera,loc,cast=None,who=None,scan=True):
 o=allraw[camera]
 q=U.world_to_camera_view(scene,o,Vector(loc));inside=0<=q.x<=1 and 0<=q.y<=1 and o.data.clip_start<q.z<o.data.clip_end
 result={'uvz':v(q),'inside':inside}
 if not inside or not scan:return result
 eye=o.matrix_world.translation.copy()
 if o.data.type=='ORTHO':eye=Vector(loc)+o.matrix_world.col[2].xyz*q.z
 end=Vector(loc)
 hit=shot(eye,end,'all')
 result['hit']=hit
 if cast:
  occludes=[]
  for person in cast:
   if person is who:continue
   for name,part in person['members'].items():
    if not meets(eye,end-eye,part['bounds']):continue
    obj=allraw[part['id']];m=raw(obj).inverted_safe();a=m@eye;vec=(m@end)-a
    if obj.type=='MESH':
     from mathutils.bvhtree import BVHTree
     tr=BVHTree.FromPolygons([r.co for r in obj.data.vertices],[p.vertices[:] for p in obj.data.polygons])
     if tr.ray_cast(a,vec.normalized(),vec.length)[0] is not None:occludes.append(part['id'])
  result['occludes']=occludes
 return result
for r,extra in [(ct,['course_pair','forecourt_high']),(pd,['course_step','course_pier'])]:
 r['sight']={};r['optic']={}
 for n in [*r['cameraMatch'],*extra]:
  ob=allraw[n];q=cam(ob);a=Vector(q['pos']);fwd=Vector(q['direction'])
  r['optic'][n]={'origin':q,'central_hit':shot(a,a+fwd*min(99,ob.data.clip_end))}
  r['sight'][n]=[]
  for h in r['people']:
   r['sight'][n].append({k:viewcheck(n,h['members'][k]['centre'],r['people'],h) for k in ['头部','双肩','胯部','左足','右足','手持小匣'] if k in h['members']})
 progress('OPTICS',r['space'],{n:it['central_hit'] for n,it in r['optic'].items() if n in extra})
for cam0 in ['stonepair_front','stonepair_side','courtyard_front','forecourt_high','course_pair','courtyard_reverse']:
 ct['optic'][cam0]['statueFaces']=[]
 for s in ct['statues']:
  ob=next(allraw[n] for n in s['names'] if '面轮廓' in n)
  bb=bounds(ob)
  xyz=[(q+r)/2 for q,r in zip(*bb)]
  ct['optic'][cam0]['statueFaces'].append(viewcheck(cam0,xyz))
for n in ('courtyard_wide','forecourt_high','lotuslake_front','lotuslake_side','bridgeback_side'):
 r=ct if n in ct['optic'] else pd
 ob=allraw[n];fr=ob.data.view_frame(scene=scene)
 origin=ob.matrix_world.translation
 r['optic'][n]['shore_samples']=[]
 samples={'courtyard_wide':[(.16,.825),(.175,.837),(.20,.846),(.22,.87),(.226,.91),(.25,.91),(.88,.716),(.90,.732),(.912,.75),(.93,.76),(.95,.77)],'forecourt_high':[(.20,.79),(.215,.803),(.22,.819),(.212,.825),(.225,.855),(.24,.865),(.25,.884)]}
 for x0,y0 in samples.get(n,[(.25,.55),(.5,.48),(.75,.55)]):
  tl,bl,br,tr=fr[3],fr[2],fr[1],fr[0]
  fwd=(tl.lerp(tr,x0)).lerp(bl.lerp(br,x0),y0)
  r['optic'][n]['shore_samples'].append([x0,y0,shot(origin,origin+(ob.matrix_world.to_3x3()@fwd).normalized()*100.)])
def boundaries():
 out=[]
 for k,bb in boxes.items():
  if bb[0][1]>-13.7 or bb[1][1]<-15.9 or bb[0][0]>12 or bb[1][0]<-5 or bb[0][2]>.1 or bb[1][2]<-.4:continue
  if not k.startswith(('岸边土层','草甸与野径','随岸湿坡','山石','苔岸石','桥面整石','外海及莲湖','林岸','石崖','石隙','岸林')):continue
  ob=objs[k];out.append([k,bb,len(ob.data.vertices) if ob.type=='MESH' else 0])
 return out
ct['northshore']=boundaries()
ct['shoreSections']={}
for xx in [-1.9,-.7,0.,.8,1.6,5.4,6.2,6.9,7.8,9.0]:
 ct['shoreSections'][str(xx)]=[[yy,shot((xx,yy,.55),(xx,yy,-.65),'solid')] for yy in [-13.95,-14.13,-14.21,-14.23,-14.32,-14.50,-14.70,-15.0,-15.3,-15.6,-15.9]]
water={k for k in boxes if k.startswith('外海及莲湖')}
pd['flower_survey']={}
for i,angle in enumerate(('front','reverse','side','wide','plan'),1):
 key='贴水睡莲 · 近处'+str(i)
 parts=[q for q in boxes if title(objs[q])==key]
 outlines=[(k,boxes[k],objs[k].data.materials[0].name if objs[k].data.materials else '-') for k in parts]
 ma=max((coords(objs[k],transforms[k]) for k in parts),key=lambda ar:ar[:,2].max())
 top=ma[ma[:,2]>ma[:,2].max()-.025]
 ctr=top.mean(axis=0);x0,y0,_=ctr
 h=shot((x0,y0,1.),(x0,y0,-.8),filter_names=water)
 projected=viewcheck('lotusclose_'+angle,ctr)
 pd['flower_survey'][angle]={'topCentre':v(ctr),'water':h,'parts':outlines,'projection':projected}
leaves=[]
for k,bb in boxes.items():
 if not (title(objs[k])=='荷叶' or ('莲叶' in k and '主脉' not in k)):continue
 xc,yc=[(xx+yy)/2 for xx,yy in zip(*bb)][:2]
 if -45<yc<-13 and -14<xc<20:
  leaves.append([k,xc,yc,bb[0][2],bb[1][2]])
pd['leaf_checks']={'leaves':len(leaves),'samples':[]}
for k,xx,yy,zlo,zhi in leaves[::max(1,len(leaves)//24)]:
 h=shot((xx,yy,.5),(xx,yy,-.8),filter_names=water)
 pd['leaf_checks']['samples'].append([k,xx,yy,zlo,zhi,h])
for r,names0 in [(ct,['仙灵 · 岸畔石身 · 青苔与烟痕','受雨外墙 · 石青大板','月 · 卵砾0','月 · 黑青筒瓦','逍 · 深褐门匾底','月 · 岛叶0']),(pd,['月 · 莲潭','海雾 · 长桥 · 湿板0','海雾 · 长桥 · 栏板0','海雾 · 睡莲厚瓣0','海雾 · 贴水嫩莲','海雾 · 压桥石梁','长桥雨缝 · 海雾 · 长桥 · 湿板0 · 湿边'])]:
 r['shader']={}
 for name in names0:
  mat=bpy.data.materials.get(name)
  if not mat or not mat.node_tree:continue
  out=[]
  for node in mat.node_tree.nodes:
   if node.type not in ['BSDF_PRINCIPLED','BUMP','TEX_NOISE','TEX_VORONOI','NORMAL_MAP','TEX_COORD','MAPPING','MIX_SHADER','TEX_IMAGE','BSDF_GLASS','VOLUME_ABSORPTION']:continue
   params={}
   for i in node.inputs:
    if i.name not in ['Roughness','IOR','Metallic','Transmission Weight','Normal','Scale','Detail','Strength','Distance','Height','Base Color','Vector','Density','Color','Fac','Distortion']:continue
    if i.is_linked:params[i.name]=[i.links[0].from_node.name,i.links[0].from_socket.name]
    elif hasattr(i,'default_value'):
     try:params[i.name]=round6(i.default_value)
     except TypeError:params[i.name]=v(i.default_value)
   out.append([node.name,node.type,params])
  r['shader'][name]=out
progress('COMPLETE')
for folder,result in [(c,ct),(p,pd)]:
 put(folder/'geometry.json',result)
