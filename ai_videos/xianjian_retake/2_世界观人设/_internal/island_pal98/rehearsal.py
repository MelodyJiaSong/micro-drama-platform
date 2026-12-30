import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from walk import *
from perform import setups
from bpy_extras.object_utils import world_to_camera_view
def evaluate(R,people,Q,s):
 issues={}
 def hit(group,reason,p,label):
  k=group+' · '+reason+' · '+label
  if k not in issues:issues[k]=list(p)
 for actor in people:
  part=actor['area'];j=actor['joints']
  for name,p in j.items():
   if actor['action']=='卧' or actor['action']=='跪'and name.endswith(('足','膝')):continue
   if name.endswith('足'):
    x,y,h=p;z,t=Q.sole(x,y)
    if not t or abs(h-.05-z)>.078:hit(part,'脚底',p,t or '无支承')
   radius=.156 if name=='双肩' else .099 if name in ('头部','胯部','上身','物品')else .043
   point,obj,d=Q.wall.near(p,radius)
   if obj and not (actor['action']=='取瓶'and name=='右掌'and obj.startswith('白玉药瓶')or actor['action']=='坐' and name=='胯部'and obj.startswith(('竹','横绳'))):hit(part,name,p,obj)
  for side in ('左','右'):
   for start,end,r in [('双肩',side+'肘',.051),(side+'肘',side+'掌',.036),('胯部',side+'膝',.077),(side+'膝',side+'足',.049)]:
    a,b=Vec(j[start]),Vec(j[end])
    for k in range(1,14):
     p=a.lerp(b,k/14);point,obj,d=Q.wall.near(p,r)
     if obj:
      if actor['action']=='取瓶' and end=='右掌' and obj.startswith('白玉药瓶'):continue
      if actor['action']=='坐' and start=='胯部' and obj.startswith(('竹','横绳','盖石')):continue
      if actor['action']=='卧' and obj.startswith(('竹','横绳','皮枕','枕边')):continue
      if actor['action']=='跪' and obj.startswith(('跪垫','手缝','绒面')):continue
      hit(part,start+'至'+end,p,obj);break
  if actor.get('target'):
   p=Vec(j['右掌']);a=Vec(j['右肘']);b=Vec(j['双肩'])
   actor['contact_m']=round((p-Vec(actor['target'])).length,5);actor['forearm_m']=round((p-a).length,4);actor['reach_m']=round((p-b).length,4)
   if (p-a).length>.415 or (p-b).length>.819:hit(part,'探手',p,'超出手臂长度')
 checks={}
 for name in ('stonegate','hallway','palace','pill','clearwell','vow','courtyard','lotuslake','tomb','landing','path','forest','willow','guardianward','mercy'):
  heads=[a['joints']['头部']for a in people if a['area']==name]
  if not heads:continue
  for end in ['front','reverse','side','wide','plan']:
   camname=name+'_'+end;c=s.objects.get(camname)or s.objects.get('after_'+camname)
   if not c:continue
   fwd=c.matrix_world.to_quaternion()@Vec((0,0,-1))
   rec=[]
   for h in heads:
    target=Vec(h);start=c.location;dist=(target-start).length;q=(target-start).normalized()
    proj=world_to_camera_view(s,c,target)
    crossing= max(c.data.clip_start,.021)/max(.0001,q.dot(fwd))
    if c.data.type=='ORTHO':
     q=fwd;dist=(target-start).dot(fwd);start=target-q*dist
    on=0<=proj.x<=1 and 0<=proj.y<=1 and proj.z>=c.data.clip_start
    obs=Q.wall.cast(start+q*crossing,q,max(0,dist-crossing-.064))[1]if on else None
    rec.append(dict(uv=[round(proj.x,3),round(proj.y,3)],inFrame=on,occluder=obs,open=on and not obs))
   checks[c.name]=rec
 return issues,checks
def audit(ver,k):
 dst,meta,s=load(ver,k)
 Q=Survey(s);R=Set(s,'现场排演 · 仅作人体检验',k);actors=setups(R)
 bpy.context.view_layer.update()
 issues,checks=evaluate(R,actors,Q,s)
 print('排演',k,len(actors),'异常',len(issues),list(issues)[:23],flush=True)
 save(dst/(k+'_actors.json'),dict(project=meta['project'],actors=actors,issues=issues,framing=checks))
if __name__=='__main__':
 ver,*kinds=sys.argv[sys.argv.index('--')+1:]
 for k in kinds:audit(ver,k)
