import bpy as b,json,math
from pathlib import Path
from mathutils import Vector
w=Path(__file__).resolve().parent
sets=[
(15,66,'水月宫前殿',[('供案',0,3,6,1,1),('香炉',0,1.9,1,1,.8),('红毯',0,0,3.8,6,.02)],{1:(-1.8,-.45),34:(0,0),35:(1.9,.65)}),
(30,78,'水月宫偏殿',[('灯台',0,3,.5,.5,1),('榻',2.5,2,3,1.5,.55),('红毯',0,0,3.5,4,.02)],{1:(-1,0),34:(1,0)}),
(34,79,'水月宫晨门',[('左墙',-3,1,4,.4,3),('右墙',3,1,4,.4,3),('门槛',0,1,2,.4,.1)],{1:(-2,-1.8),34:(.7,.8)}),
(35,61,'林间下山路',[('山石',-2,1,2,2,1),('林木',2,2,1,1,4),('石径',0,0,1.8,7,.1)],{1:(0,.5)}),
(36,60,'仙灵岛岸边',[('栈桥',-2,-1,1.6,4,.4),('岩石',2,2,2,1,1)],{1:(0,.2)}),
(39,59,'归舟',[('船板',0,0,5,2.4,.2),('船舷',0,1.3,5,.15,.6),('船尾',2.5,0,.2,2.6,.5)],{1:(-1,0),29:(1.5,0)}),
(48,57,'客栈卧房',[('床',2,0,2,3.5,.5),('木桌',-1,1.4,2,1,.8),('窗',0,3,3,.15,2.6)],{1:(.4,0),2:(1.8,.3)}),
(52,6,'客栈大堂',[('柜台',-3,0,1,5,1),('楼梯',3,2,2,2,2),('门槛',0,-3,3,.25,.1)],{1:(1,1),3:(-.6,0),4:(-1.4,-1.5),5:(.6,-1.5)})]
out={};start=1
for end,bg,title,props,cast in sets:
 b.ops.wm.read_factory_settings(use_empty=True)
 sc=b.context.scene
 def box(name,x,y,a,d,h):
  b.ops.mesh.primitive_cube_add(size=1,location=(x,y,h/2));ob=b.context.object;ob.name=name;ob.dimensions=(a,d,h)
 box(title,0,0,10,8,.01)
 for p in props:box(*p)
 def camera(n,x,y,z,target):
  b.ops.object.camera_add(location=(x,y,z));ob=b.context.object;ob.name=n;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();return ob
 sc.camera=camera('总览',0,-12,9,(0,0,0))
 actors={}
 for n in range(start,end+1):
  if n==43:cast[1]=(-.5,.5)
  if n==44:cast[1]=(-.5,-.3);cast[2]=(.6,.8)
  if n==52:cast.update({3:(0,-2.7),4:(-.7,-2),5:(.65,-1.6)})
  for k,(x,y) in cast.items():
   if k not in actors:
    b.ops.object.empty_add(type='SINGLE_ARROW');actors[k]=b.context.object;actors[k].name='c'+str(k)
   ob=actors[k];ob.location=(x,y,.5 if k==2 and n<44 else .2 if bg==59 else 0);ob.keyframe_insert(data_path='location',frame=n)
  target=[0,35,34,35,34,35,1,35,34,1,35,35,1,35,1,0,1,34,1,34,1,34,1,34,34,0,1,0,34,1,0,1,34,0,1,1,29,1,0,2,0,1,1,1,2,1,1,2,3,1,3,0][n-1]
  tx,ty=cast.get(target,(0,0));x=(-3 if tx>0 else 3) if target else 0;y=-2.6-(n%4)*.35
  if n==41:tx,ty=-1,1.4;x,y=-1,-.2;target=-1
  if n==50:x,y=-2,-.5
  if n==52:x,y=1,3;tx,ty=0,-2.7
  if n==34:
   for ob in actors.values():ob.hide_render=True;ob.hide_viewport=True;ob.keyframe_insert(data_path="hide_render",frame=34);ob.keyframe_insert(data_path="hide_viewport",frame=34)
   cast={}
  if n==33:
   for ob in actors.values():ob.keyframe_insert(data_path="hide_render",frame=33);ob.keyframe_insert(data_path="hide_viewport",frame=33)
  cam=camera('镜头%02d'%n,x,y,1.6 if target else 2.6,(tx,ty,0.85 if n==41 else 1.35 if target else .9));cam.data.lens=55 if target else 26
  sc.timeline_markers.new(cam.name,frame=n).camera=cam
  out[n]=dict(bg=bg,title=title,props=props,cast=cast.copy(),eye=[x,y],aim=[tx,ty],lens=cam.data.lens)
 sc.frame_start=start;sc.frame_end=end;sc.frame_set(start);start=end+1
 b.ops.wm.save_as_mainfile(filepath=str(w/f'set{bg}.blend'))
(w/'stage.json').write_text(json.dumps(out,ensure_ascii=False),'utf8')

