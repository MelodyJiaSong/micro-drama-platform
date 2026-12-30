"""整栋工程内复核六阶、抓握包络、抬板和落脚。只渲染有数值记录的静态姿态。"""
from pathlib import Path
import sys,math,json
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from handhold698 import *
from through import mat
from setup_room import render
from bpy_extras.object_utils import world_to_camera_view
def run(ver,*subset):
 key='yuhang';d=root/ver;src=d/(key+'_689.blend');sig=digest(src)
 def read(tag):return json.loads((d/(key+'_'+tag+'.json')).read_bytes())
 grip=read('grip_v2');step=read('ascent_first');way=read('aperture_first')
 assert grip['project']==step['project']==way['project']==sig and grip['program']==digest(root/'handhold698.py')
 assert not any(r['collisions']for r in grip['measures'])
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
 s=bpy.context.scene
 base=V(step['origin']);h=s.objects[LID];c=h.matrix_world.copy()
 folder=d/'inspection/access_yuhang';folder.mkdir(parents=True,exist_ok=True)
 colors=[mat('临时尺寸 · 松绿','347379',.63),mat('临时尺寸 · 榉色','DDBF8C',.641),mat('临时尺寸 · 乌青','253A44',.7)]
 shoes=step['runs'][0]['poses'];aft=way['paths'][1]['placements']
 leftmost=min(range(len(aft)),key=lambda i:math.dist(aft[i][2][:3],[2.765,5.201,.128]))
 poses=[
 ('tread','从砖地向西登垛 · 缩短步幅',('steps',495),(4.964,3.667,-1.988),(3.982,5.398,-2.491),25.7),
 ('take','最高一级 · 伸手扶杆',('arms',65),(4.078,4.319,-1.146),(2.528,5.664,-1.124),30.2),
 ('touch','高垛上方 · 左掌近杆，右掌贴板',('arms',114),(3.83,6.217,-.775),(2.594,5.772,-.582),29.3),
 ('lift','掀板 44° · 右肘向南让开短枋',('arms',202),(3.692,5.668,-.778),(2.665,5.896,-.221),23.1),
 ('crest','掀板 88° · 从卧房回看板边',('arms',290),(3.688,4.981,.849),(2.748,5.789,.174),30.6),
 ('above','出洞 · 两靴越过南沿再落脚',('exit',leftmost),(3.912,4.064,.459),(2.767,5.226,.202),31.3)]
 def point(n):return json.loads((d/('access_proposal_'+n+'.json')).read_bytes())
 picks=[('treadPlus',poses[0][1],poses[0][2],(4.544,2.737,-2.406),(3.846,5.40,-2.407),23.7)]
 for n,i,r in [('touch',2,0),('touch',2,1),('lift',3,0),('crest',4,0),('crest',4,1)]:
  score,eye,aim,lens,details=point(n)[r]
  picks.append((n+str(r+1),poses[i][1],poses[i][2],eye,aim,lens))
 poses=picks
 cams={};objs={};actors=[]
 for label,title,(tag,j),eye,aim,lens in poses:
  if subset and label not in subset:continue
  img=folder/(label+'.jpg');proof=folder/(label+'.json')
  if proof.is_file():
   rec=json.loads(proof.read_bytes());assert rec['project']==sig and digest(img)==rec['image']
   print('already checked',label,flush=True);continue
  assert not img.is_file()
  for prev in actors:prev.hide_render=True;prev.hide_set(True)
  if tag=='steps':
   index,phase,x,z,lean,ff,*_=shoes[j]
   v,f,parts,m=body.mannequin(base.x+x,base.y+step['y'],z+.003,math.pi,lean,footfalls={int(side):(x-q[0],q[1]-z)for side,q in ff.items()})
   deg=0.
  elif tag=='arms':
   pose=grip['measures'][j];deg=pose['angle']
   spin=c@Matrix.Rotation(-radians(deg),4,'X')@c.inverted()
   p=pose['pose'];v,f,parts,m,reach,_=shape(base,p[:3],p[3],deg,spin,True,pose['segment']=='press')
   assert all(abs(reach[arm][0]-q[0])<.000001 for arm,q in pose['shoulder'].items())
  else:
   deg=88;p=aft[j][2]
   v,f,parts,m=body.mannequin(*(base+V(p[:3])),p[3])
  ob=body.put(s,'检验 · '+label,v,f,m,colors);actors.append(ob)
  camera=bpy.data.objects.new('查验 · '+label,bpy.data.cameras.new('查验 · '+label));s.collection.objects.link(camera)
  camera.data.lens=lens;camera.data.clip_start=.012;camera.location=base+V(eye)
  camera.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler();cams[label]={'camera':camera.name}
  render(s,cams,folder,[label],1440,22,hatch_degrees=deg)
  deps=bpy.context.evaluated_depsgraph_get()
  frame=[];points=set()
  for ti,part in enumerate(parts):
   if not any(k in part for k in ('左掌','右掌','靴','袍袖','小腿','头部')):continue
   for ix in f[ti]:
    if ix in points:continue
    points.add(ix);p=v[ix];x,y,z=world_to_camera_view(s,camera,p)
    if not 0<=x<=1 or not 0<=y<=1 or z<.012:continue
    ray=p-camera.location
    hit,pt,norm,index,obj,_=s.ray_cast(deps,camera.location,ray.normalized(),distance=ray.length+.001)
    if hit and obj.name==ob.name and (pt-p).length<.002:frame.append([part,ix,round(x,4),round(y,4)])
  visible=dict(collections.Counter(q[0]for q in frame))
  print('VISIBLE',label,visible,flush=True)
  data=dict(title=title,key=label,project=sig,selection=[tag,j],eye=list(camera.location),aim=list(base+V(aim)),lens=lens,degrees=deg,observation=visible,visible=frame,program=digest(Path(__file__)),rig=grip['program'],source=digest(d/(key+'_'+dict(steps='ascent_first',arms='grip_v2',exit='aperture_first')[tag]+'.json')),image=digest(img))
  proof.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n','utf8')
 assert digest(src)==sig
if __name__=='__main__':run(*sys.argv[sys.argv.index('--')+1:])
