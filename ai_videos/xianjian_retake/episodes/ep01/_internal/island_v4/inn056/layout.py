from pathlib import Path
repo=Path.cwd()
base=Path(__file__).resolve().parent
template=(base.parent/'inn052/build.py').read_text(encoding='utf8')
exec(template[:template.index("section('01")].replace('root=Path(__file__).resolve().parent','root=base').replace('s.frame_end=28','s.frame_end=6'))
exec(template[template.index('def unit('):template.index('# 每项仅')])
import copy
def hall():
 section('廊道')
 block(0,1.25,-.13,3.8,13,.13,227,'Corridor')
 block(0,7.6,0,3.8,.2,3.35,178)
 for i in range(-2,4):
  post(-1.67,i*2.12,0,3.24,.087,131)
  block(0,i*2.12,2.89,3.5,.15,.24,163)
  for k in range(8):post(-1.65,i*2.12+.265*k,0,.9,.03,165)
 for h in [.24,.84]:block(-1.65,1.54,h,.11,13,.09,135)
 block(1.67,-2.22,0,.15,4.98,3.23,180,'Wall')
 block(1.67,4.8,0,.15,5.7,3.23,180)
 block(1.67,1.11,2.3,.16,1.7,.94,163)
 for y in [.27,1.95]:block(1.65,y,0,.23,.14,2.4,119)
 block(2.5,1,0,.09,2.3,3,111)
 block(0,4.83,0,1.15,2.08,3.23,165,'Return')
 block(-1.03,6.2,0,1.36,1,1.04,193)
def porch():
 exec(template[template.index("section('01"):template.index('# 可复查')],globals())
def record(name,entries,start):
 global c
 s.name=name
 rows=[];sets=[]
 state={}
 for n,(key,camdata,cast,event) in enumerate(entries,start):
  c=collection(f'{n:02} · {key}')
  enter=copy.deepcopy(state or cast)
  state=copy.deepcopy(cast)
  actors={}
  for k,v in cast.items():
   if v is None:continue
   if k=='in':
    actors[k]=obj('orb',v,(.166,.135,.026),'348B6A',key+'-contact')
   else:
    x,y,h,col=v
    actors[k]=unit(key+'-'+k,x,y,0,h,.225 if k=='c6' else .208,col,.155 if k=='c6' else 0)
  cx,cy,cz,tx,ty,tz,lens=camdata
  cam=bpy.data.objects.new('CAM.'+key,bpy.data.cameras.new(key));c.objects.link(cam)
  cam.location=(cx,cy,cz);cam.rotation_euler=(V((tx,ty,tz))-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.data.lens=lens;cam.data.sensor_width=36
  s.timeline_markers.new(key,frame=n).camera=cam
  for ob in actors.values():
   for fr,hidden in [(0,True),(n,False),(n+1,True)]:
    ob.hide_render=ob.hide_viewport=hidden
    for prop in ('hide_render','hide_viewport'):ob.keyframe_insert(data_path=prop,frame=fr)
  contact={'c6':'P1'} if 'c6' in cast else {}
  rows.append(dict(index=n,shot=key,camera=cam.name,eye=[cx,cy,cz],target=[tx,ty,tz],lens=lens,contacts=contact,enter=enter,view=cast,exit=copy.deepcopy(cast),event=event))
  sets.append((cam,actors))
 def stamp():
  return hashlib.sha256(repr([(ob.name,tuple(ob.matrix_world),tuple(ob.color)) for g in fixed for ob in g.objects]).encode()).hexdigest()
 def focus(i):
  s.frame_set(i+start);s.camera=sets[i][0];bpy.context.view_layer.update()
 focus(0);st=stamp();s.frame_start=start;s.frame_end=start+len(entries)-1
 bpy.context.preferences.filepaths.save_version=0
 layout=base/(name+'.blend')
 bpy.ops.wm.save_as_mainfile(filepath=str(layout))
 for i,(cam,actors) in enumerate(sets):
  focus(i);row=rows[i];assert st==stamp()
  row['fixed']=st
  def xy(v):
   u,v,z=world_to_camera_view(s,cam,V(v));return [round(u*960,2),round((1-v)*540,2),round(z,3)]
  screen={k:xy(a.location+V((0,0,0 if k=='in' else castheight*.5))) for k,a in actors.items() for castheight in [row['view'][k][2]]}
  if 'c6' in actors:
   for k in ['P1','D1','T1','Stone1']:screen[k]=xy(bpy.data.objects[k].location)
   o=actors['c6'];p=bpy.data.objects['P1']
   gap=min(((o.matrix_world@v.co).xy-p.location.xy).length-p.scale.x for v in o.data.vertices)
   assert abs(gap)<.0001
   row['gap_m']=round(gap,6)
   assert actors['in'].location.y+.135 < -.1 and actors['in'].location.y < bpy.data.objects['T1'].location.y-.075
  row['screen']=screen
  print(row['shot'],screen,flush=True)
  path=out/(row['shot']+'.png');s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
  row['imageSha256']=sha(path)
 save(base/(name+'.json'),dict(layoutSha256=sha(layout),geometry=st,shots=rows))
blue='537FB4';green='348B6A'
hall()
crew=dict(c1=[-.88,-.16,1.74,blue],c2=[-.11,.23,1.6,'BA709D'],c3=[1.22,-.1,1.8,'394253'],c4=[.84,.63,1.75,'B78A38'],c5=[.39,1.17,1.71,'66958B'])
after=dict(crew,c4=None,c5=None)
record('hall',[('s2_st5',(-.35,-4.1,1.51,.07,.22,1.01,36),crew,'两位随从向右入房，掌柜回身。'),('s2_st8',(.44,-3.12,1.46,.04,.28,1.18,37),after,'两位随从已进房，掌柜转向伙计，说完离开。')],1)
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for col in list(bpy.data.collections):bpy.data.collections.remove(col)
s.timeline_markers.clear();fixed=[]
porch()
seated={'c6':[.895,0,1.04,green],'in':[.21,-.61,.026]}
pair=dict(seated,c1=[-.79,-.92,1.74,blue])
record('porch',[('s2_st21',(.48,-4.67,1.39,.47,0,.72,45),seated,''),
 ('s2_st22',(2.25,-3.91,1.12,.74,-.18,.64,45),seated,''),
 ('s3_st5',(.15,-5.21,1.46,.12,-.22,.92,40),pair,'逍遥走到左侧，听完讨酒转身，回头拒绝。'),
 ('s3_st8',(-1.35,-4.46,1.15,.18,-.25,.87,40),pair,'')],3)

