"""在 Blender 后台运行，每次构建一个中性动作，不操作用户界面。"""
from pathlib import Path
import sys,json,math
from mathutils import Vector as V,Quaternion,Matrix
here=Path(__file__).resolve().parent
base=here.parents[3]/'_internal'
root=base.parents[1]
key=sys.argv[-1]
row=next(r for r in json.loads((here/'身段.json').read_text('utf8')) if r['id']==key)
armed=key=='k152'
source=(base/'motions.py').read_text('utf8')
header=source[:source.index('hands={')].replace("Path(__file__).with_name('skills.json')","(base/'skills.json')").replace('root=Path(__file__).resolve().parents[2]','')
exec(compile(header,'motions.py','exec'))
for ob in list(weapons.values())+[o for _,o in extras]+[bpy.data.objects['tip'+z] for z in ('.L','.R')]:
 bpy.data.objects.remove(ob,do_unlink=True)
# 保留原人偶的世界空间骨骼。掌骨从腕到握位，金属与手指共用一根道具控制骨。
for suf in ['.L','.R']:
 p=bpy.data.objects['palm'+suf];p.name='掌面'+suf
 for v in p.data.vertices:v.co.y*=.52;v.co.x*=.68;v.co.z*=.68
 if armed:
  bone='grip'+suf
  geom('短戟'+suf,[(-.42,.019),(.29,.019),(.33,.027),(.35,.019),(.368,.033),(.56,.001)],3,bone)
  geom('缠柄'+suf,[(-.32,.020),(.246,.020)],2,bone)
  geom('铜鐏'+suf,[(-.46,.012),(-.433,.037),(-.4,.018)],4,bone)
  for side in [-1,1]:
   poly=[(0,.282),(.092,.282),(.106,.34),(.161,.39),(.136,.31),(.136,.245),(.16,.184),(.10,.223),(.092,.26),(0,.26)]
   verts=[(x*side*(.74 if side==-1 else 1),y,z) for z in (-.007,.007) for x,y in poly]
   mesh=bpy.data.meshes.new('弧刃');mesh.from_pydata(verts,[],[tuple(range(10)),tuple(reversed(range(10,20)))]+[(j,(j+1)%10,(j+1)%10+10,j+10)for j in range(10)])
   blade=add('戟耳'+suf,mesh);mesh.materials.append(mats[3]);blade.parent=rig;blade.parent_type='BONE';blade.parent_bone=bone;blade.matrix_world=arm.bones[bone].matrix_local
  for j in range(5):
   sign=1 if suf=='.L' else -1
   verts=[];faces=[]
   for step in range(13):
    angle=(.09+step*.32 if j<4 else -.12-step*.207)*sign
    for i in range(8):
     rad=.031+.011*cos(i*pi/4)
     verts.append((sin(angle)*rad,(j-2)*.023+.011*sin(i*pi/4),rad*cos(angle)))
     if step:
      q1=(step-1)*8+i;q2=(step-1)*8+(i+1)%8;faces.append((q1,q2,q2+8,q1+8))
   mesh=bpy.data.meshes.new('指节');mesh.from_pydata(verts,[],faces);mesh.materials.append(mats[3])
   o=add('握指'+str(j)+suf,mesh);o.parent=rig;o.parent_type='BONE';o.parent_bone=bone;o.matrix_world=arm.bones[bone].matrix_local
 else:
  geom('拳'+suf,[(-.02,.026),(.025,.046),(.077,.031)],3,'grip'+suf)
  geom('反缚带'+suf,[(-.024,.053),(.023,.053)],4,'palm'+suf)
if not armed:geom('束绳',[(0,.012),(.104,.012)],4,'弦上')
cam.location=(4.7,-6.1,2.48)if armed else (7,-3.1,1.86)
cam.rotation_euler=(V((0,-.15,1.16))-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=49
rig.animation_data_create();act=bpy.data.actions.new(key+'_'+row['name']);rig.animation_data.action=act;act.asset_mark();act.use_fake_user=True
act.asset_data.description=row['design'];act['source']='第一回 L'+str(row['line']);act['role']='c2';act['type']='中性身段推演'
s.frame_start=1;s.frame_end=row['frames']
marks=[(1,'提双戟'),(15,'左开'),(29,'右进'),(42,'跟步'),(53,'两翼分护'),(65,'收势')] if armed else [(1,'双腕在背'),(7,'屈膝'),(11,'蹬地'),(18,'左足高踢'),(21,'左足收转'),(24,'右足至腰'),(29,'触地'),(33,'缓冲'),(43,'回稳')]
for t,label in marks:s.timeline_markers.new(label,frame=t)
last={}
def pose(bone,pos,direction,quat=None):
 b=rig.pose.bones[bone];q=quat or Y.rotation_difference(direction.normalized())
 if bone in last and q.dot(last[bone])<0:q.negate()
 last[bone]=q;b.location=pos;b.rotation_quaternion=q
 b.keyframe_insert('location',frame=f);b.keyframe_insert('rotation_quaternion',frame=f)
def E(a,b):
 t=min(1,max(0,(f-a)/(b-a)));return .5-.5*cos(pi*t)
def blend(keys):
 val=V(keys[0][1])
 for (a,x),(b,y)in zip(keys,keys[1:]): val+=(V(y)-V(x))*E(a,b)
 return val
D=-Y
for f in range(1,s.frame_end+1):
 if armed:
  left=E(3,15)-E(15,29);right=E(16,29)-E(29,43);guard=E(34,53)-E(53,65)
  yaw=-.43*left+.55*right-.14*guard
  rootp=V((.055*(left-right),.36-.56*E(5,33)-.36*E(33,57),.865-.055*left-.04*right-.04*guard))
  tilt=.07+.12*right
 else:
  t=max(0,min(1,(f-11)/18));lift=4*.55*t*(1-t)
  ht=blend([(1,(.88,0)),(7,(.62,0)),(11,(.93,0)),(29,(.93,0)),(33,(.63,0)),(43,(.87,0))]).x+lift
  yaw=-.34*(E(10,18)-E(18,22))+.29*(E(18,24)-E(24,30))
  rootp=V((0,.335-.035*E(5,11)-.76*t-.035*E(29,36),ht));tilt=.08+.32*(E(1,7)-E(7,12))-.48*(E(11,18)-E(24,29))+.31*(E(28,33)-E(33,43))
 Q=Quaternion(Z,yaw)@Quaternion(X,tilt)
 U=Q@Z;A=Q@X;B=Q@D
 pose('pelvis',rootp,U,Q@Quaternion(X,pi/2));pose('chest',rootp,U,Q@Quaternion(X,pi/2))
 pose('head',rootp+.55*U,Z,Quaternion(Z,yaw*.46)@Quaternion(X,pi/2+tilt*.36))
 for side,suf in [(1,'.L'),(-1,'.R')]:
  L=side==1
  shoulder=rootp+U*.445+A*(side*.204)
  if armed:
   drive=left if L else right
   hand=shoulder+side*A*(.215+(.144 if L else .075)*drive+.28*guard)+B*(.3+(.13 if L else .30)*drive-.08*guard)+U*(-.225+(.32 if L else .22)*drive+.17*guard)
   axis=(U*(1-.78*drive-.45*guard)+B*(.095+1.06*drive)+side*A*(.055-.28*drive+.48*guard)).normalized()
   inner=(-side*A*.90-B*.39-U*.27)
   cross=axis.cross(inner).normalized()
   q=Matrix((cross,axis,cross.cross(axis))).transposed().to_quaternion()
   wrist=hand+q@V((0,0,.091))
   elbow,wrist=joint(shoulder,wrist,side*.08*A-U-.21*B,.32,.3)
   hand=wrist-q@V((0,0,.091))
   pose('grip'+suf,hand,axis,q);pose('palm'+suf,wrist,hand-wrist)
  else:
   wrist=rootp-U*(-.128)+A*side*.052-B*.221
   elbow,wrist=joint(shoulder,wrist,A*side*.8-B,.32,.3)
   down=-U*.94-B*.32
   pose('palm'+suf,wrist,down);pose('grip'+suf,wrist+down*.082,down)
   if L:pose('弦上',wrist,-A)
  pose('arm'+suf,shoulder,elbow-shoulder);pose('fore'+suf,elbow,wrist-elbow)
  hip=rootp+side*.106*A
  if armed:
   t1,t2=((7,25) if L else (30,49));t3=E(t1,t2)
   ank=V((side*.206,(.24-.91*t3 if L else .48-.92*t3),.066+.126*sin(pi*t3)))
   foot=D+.09*side*X
  else:
   ankle0=V((side*.159,(.3 if f<11 else -.46)+side*.028,.066))
   if L:
    off=blend([(11,(-.028,-.864)),(12,(.069,-.79)),(13,(.19,-.696)),(14,(.32,-.539)),(15,(.477,-.341)),(16,(.61,-.115)),(17,(.738,.109)),(18,(.82,.279)),(22,(.305,-.29)),(25,(-.15,-.56)),(29,(.029,-.864))])
   else:
    off=blend([(11,(.028,-.864)),(15,(-.26,-.61)),(18,(-.094,-.46)),(21,(.375,-.26)),(24,(.814,-.27)),(25,(.725,-.34)),(26,(.564,-.46)),(27,(.372,-.587)),(28,(.164,-.74)),(29,(-.028,-.864))])
   ank=ankle0 if f<11 or f>29 else rootp+D*off.x+Z*off.y+X*side*.159
   foot=D+Z*((.52 if L else .35)*sin(pi*t))
  bend=D+side*.23*X
  if not armed:
   rise=max(0,min(1,(ank-hip).dot(D)/.58))
   bend=D*(1-.52*rise)+side*.27*X+Z*rise
  knee,ank=joint(hip,ank,bend,.46,.43)
  pose('thigh'+suf,hip,knee-hip);pose('shin'+suf,knee,ank-knee);pose('foot'+suf,ank,foot)
s.frame_set(row['opening']);bpy.context.view_layer.update()
path=root/row['model'];path.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
