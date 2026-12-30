"""以重开的导出模型实测外景。保存 Blender 实名、支承、通行和视线交接。"""
import sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from coasttest import *
from survey_mesh import arbor
from rehearsal import evaluate
from bpy_extras.object_utils import world_to_camera_view
import where
def landmarks(dst,k,meta,s):
 cams={};items={};hints=defaultdict(list);names=[c.name for c in bpy.data.collections];bounds={}
 seen=set()
 for o in s.objects:
  if o.type=='CAMERA':
   rec=meta['cameras'].get(o.name);x=o.matrix_world.translation
   u=(o.matrix_world.to_quaternion()@Vec((0,0,-1))).normalized();a=x+u*6
   if rec and rec.get('target')is not None:
    d=Vec(rec['target'])-x
    if d.length>.01 and d.normalized().dot(u)>.999999:a=Vec(rec['target'])
   cams[o.name]=dict(camera=o.name,eye=list(x),target=list(a),lens=o.data.lens,span=(o.data.ortho_scale if o.data.type=='ORTHO'else None),near=o.data.clip_start,far=o.data.clip_end,ratio=s.render.resolution_y/s.render.resolution_x,shift=[o.data.shift_x,o.data.shift_y],sensor=o.data.sensor_width);continue
  tag=o.get('part','')
  if o.type not in ('MESH','CURVE','FONT','SURFACE')or not tag:continue
  label=str(o.get('layout_ref')or '')
  if tag.startswith('blocking.'):continue
  if not label and tag.split('.')[0] not in ['tomb','courtyard','lotus','willow','path','landing','forest','island','maze','outside','stonegate']:continue
  stem=o.name.split('.')[0]
  if not label and (tag,stem)in seen:continue
  seen.add((tag,stem))
  corners=[o.matrix_world@Vec(b)for b in o.bound_box];center=sum(corners,Vec())*.125
  blk=[[round(op(v[j]for v in corners),5)for j in range(3)]for op in (min,max)]
  c=o.users_collection[0].name if o.users_collection else ''
  items[o.name]=dict(position=list(o.matrix_world.translation),part=tag,label=label,center=list(center),bounds=blk,collection=c,material=o.active_material.name if o.active_material else '')
  hints[tag].append([o.name,label,c])
 save(dst/(k+'_anchors.json'),dict(project=meta['project'],scene=s.name,collections=names,cameras=cams,items=items,summary=hints))
 return cams
def check_turn(q,person):
 p=person['joints']['胯部'];x,y=p[:2];z,support=q.sole(x,y);samples=0;contacts=Counter()
 if not support:contacts['无支承']+=1
 for angle in range(0,360,5):
  a=math.radians(angle)
  for h,r,radius in [(.106,.112,.068),(.404,.137,.074),(.813,.116,.089),(1.125,.17,.093),(1.397,.189,.087),(1.653,.058,.097)]:
   point,wall,dist=q.wall.near((x+r*math.cos(a),y+r*math.sin(a),z+h),radius)
   samples+=1
   if wall:contacts[wall]+=1
 return dict(origin=[x,y,z],area=person['area'],samples=samples,hits=contacts,support=support)
def sight(q,camera,h,s):
 a=Vec(h);p=camera.matrix_world.translation;d=a-p;length=d.length;v=d.normalized()
 uv=world_to_camera_view(s,camera,a)
 f=camera.matrix_world.to_quaternion()@Vec((0,0,-1))
 if camera.data.type=='ORTHO':length=d.dot(f);p=a-f*length;v=f
 clip=camera.data.clip_start/max(.0001,v.dot(f))
 inside=0<=uv.x<=1 and 0<=uv.y<=1 and camera.data.clip_start<=uv.z<=camera.data.clip_end
 block=q.wall.cast(p+v*clip,v,max(0,length-clip-.072))[1]if inside else None
 return dict(uv=list(uv),inFrame=inside,open=inside and not block,occluder=block)
def run_export(ver,k):
 dst,m,s=load(ver,k)
 cams=landmarks(dst,k,m,s);print('重开',k,len(s.objects),len(cams),flush=True)
 out=dst/(k+'_technical.json');report=dict(project=m['project'],dependencies=[],issues=[],verifiedCameras=cams,materials={},survey=[],turns=[],paths={},opening={})
 def record():save(out,report)
 for image in bpy.data.images:
  if image.source in ('FILE','TILED') and image.users>0 and not image.packed_file:report['dependencies'].append(image.name)
 report['dependencies']+=[v.filepath for v in bpy.data.libraries]
 if report['dependencies']:report['issues'].append('外部依赖')
 for mat in bpy.data.materials:
  if mat.get('扫描'):report['materials'][mat.name]=dict(source=mat['扫描'],metres=mat['单幅米'])
 for c in where.positions(k).values():
  for v in where.dirs:
   if c+'_'+v not in cams:report['issues'].append('机位缺失 '+c+'_'+v)
 report['arbor']=arbor(s)
 if report['arbor']['hits']:report['issues'].append('树干穿墙')
 record();q=Survey(s);report['omitted']=q.exempt
 routes=examine(k)
 if '桥梁接点'in m:
  from stoneweir import validate_deck
  report['石梁复测']=validate_deck(s)
  assert report['石梁复测']['射线']==94 and report['石梁复测']['最大承托间距']<.000074
  report['莲心投影']={}
  for row in m['花心机位']:
   assert all(s.objects.get(n) for n in row['bloom'])
   petal_view=world_to_camera_view(s,s.objects[row['camera']],Vec(row['location']))
   assert (Vec(row['frame'])-petal_view).length<.0001 and .028<petal_view.x<.972 and .034<petal_view.y<.916
   report['莲心投影'][row['camera']]=list(petal_view)
 if '叶底触水'in m:
  from reedbed import shorewater
  report['叶底触水']=shorewater(s)
  assert report['叶底触水']==m['叶底触水']
 if '北院承台'in m:
  from lichens import profile
  report['北院承台']=profile(s)
  assert report['北院承台']==m['北院承台']
  mist=s.objects['后园 · 空气层'].active_material
  fogport=next(n for n in mist.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
  assert not fogport.inputs['Surface'].is_linked and fogport.inputs['Volume'].is_linked
 if '后园阻挡' in m:
  from grovegraves import passage
  routes=passage(s,m,routes,q,report)
 if '十九图落点' in m:
  from sounding import survey19,test19
  assert k=='maze_open'
  routes=survey19(m)
  report['开路复测']=test19(s,m)
 if '湖岸复原' in m:
  from embankment import check
  report['临岸与接驳']=check(s,m)
 if '水阵远景'in m:
  from fenlight import field
  report['水阵远景']=field(s)
  assert all(m['水阵远景'][k1]==v1 for k1,v1 in report['水阵远景'].items())
  print('林岸重开 · 与初态逐网格核对通过',report['水阵远景']['指纹'],flush=True)
 if '水面格心' in m:
  from tidaline import waterline
  report['叶心水位']=waterline(s,m)
 if '水阵接驳表' in m:
  from ford import examine_ford
  report['渡点核对']=examine_ford(s,m,k)
 if '浮叶间隔' in m:
  from raftfit import fit
  report['浮叶复查']=fit(s,m,k,False)
 for name,pairs,step,r in routes:
  rec=q.route(pairs,step,r,False);rec.update(segments=len(pairs),radius=r,name=name)
  report['survey'].append(rec)
  if not rec['samples']or rec['events']:report['issues'].append('路线 '+name)
  print(k,name,rec['samples'],str(rec['events'])[:164],flush=True);record()
 considered={'tomb':{'tomb'},'lotus':{'lotuslake','courtyard'},'island':{'landing','path','forest','willow','spark'},'maze':{'mazepost','guardianward','mazeleaf','mazestart'},'mercy':{'mercy'}}[where.address(k)]
 if k=='island_robe':considered={'willow'}
 if k=='maze_open':considered={'mazepost'}
 if k=='maze_six':considered={'mazepost','guardianward'}
 people=[a for a in m['rehearsal']if a['area']in considered]
 issues,heads=evaluate(None,people,q,s)
 if issues or not people:report['issues'].append('人体姿态')
 for a in people:
  if a['action']in ('跪','坐','卧'):continue
  report['turns'].append(check_turn(q,a))
 for area in {i['area']for i in people}:
  if not any(not r['hits']and r['area']==area for r in report['turns']):report['issues'].append('转身 '+area)
 for card,name in where.positions(k).items():
  subject=dict(stonepair='courtyard',bridgeback='lotuslake',lotusclose='lotuslake',lotusmaze='mazepost',leafboard='mazeleaf',leafride='mazeleaf',leafturn='mazeleaf').get(card,card)
  for d in where.dirs:
   lens=s.objects.get(name+'_'+d)
   if not lens:continue
   heads[lens.name]=[sight(q,lens,a['joints']['头部'],s)for a in people if a['area']==subject]
 report['cast']=dict(people=people,collisions=issues,sightlines=heads)
 if k=='mercy'and m.get('东来题字'):
  from supports import touch
  from waterstone import inspect_base
  report['contacts']=touch(s,m,'mercy',False)
  report['刻字与步位']=inspect_base(s,m)
 if k in ('island','island_robe')and '泊位'in m:
  from littoral import contact
  report['泊位复查']=contact(s,m)
  if report['泊位复查']:report['issues'].append('舢板搭接')
 if k in ('island','island_robe')and m.get('衣木复验'):
  from fabric import prove
  report['搭衣量测']=prove(s,m)
 if m.get('石台状态'):
  from shoals import feet
  if k=='mercy' and m.get('莲台与守阵同源'):
   assert m['石台状态']==m['莲台与守阵同源']['阵态']=='maze' and m['莲台与守阵同源']['母版']==m['parent']
   report['莲台与守阵同源']=m['莲台与守阵同源']
  else:assert m['石台状态']==k
  report['守阵足位']=feet(s,m,False)
 if k in ('tomb','tomb_after')and m.get('memorialDetails'):
  from inscription import verify
  from supports import touch
  report['carving']=verify(s.objects['碑心'],s.objects['墓碑阴文'])
  report['contacts']=touch(s,m,'tomb',False)
  groups=sorted([o for o in s.objects if o.name.startswith('矮碑')and o.get('part','').startswith('tomb.grave')],key=lambda o:o.name)
  assert len(groups)==(8 if k.endswith('after')else 1)
  for camdir in ('wide','plan'):
   cname=where.prefix(k,'tomb')+'_'+camdir
   cam=s.objects[cname]
   proofs=[]
   for o in groups:
    center=o.matrix_world@Vec((0,0,.263)if camdir=='plan'else(0,-.057,.085))
    a=sight(q,cam,center,s)
    proofs.append(dict(object=o.name,xyz=list(center),**a))
   report[cname]=proofs
   if not all(o['inFrame']for o in proofs):report['issues'].append(cname+' 墓碑出画')
   if not all(o['open']for o in proofs):report['issues'].append(cname+' 墓碑遮挡')
   print(cname,[(n['object'],[round(v,3)for v in n['uv'][:2]],n['occluder'])for n in proofs],flush=True)
 record();print(k,'复测',report['issues'],str(issues)[:342],flush=True)
if __name__=='__main__':
 ver,*keys=sys.argv[sys.argv.index('--')+1:]
 for k in keys:run_export(ver,k)
