from pathlib import Path
import json,numpy as np,hashlib
s=Path(__file__).resolve().parent;old=s.parent/'motion_abyss'
def read(p):return json.loads(p.read_text('utf8'))
def keys(p):return read(p/'keys.json')
def g(p):return np.load(p/'geometry.npz')['cam']
k=keys(s);ko=keys(old);m=np.load(s/'mats.npy',mmap_mode='r');before=np.load(old/'mats.npy',mmap_mode='r')
def rig(n):return m[:,k.index(n)]
def p(n):return rig(n)[:,:,3]
def error(a):return float(np.abs(a).max())
def norm(x):return np.linalg.norm(x,axis=-1)
assert g(s).shape==(827,11) and np.array_equal(g(s)[:,:8],g(old)[:,:8])
assert np.array_equal(g(s)[65:],g(old)[65:])
assert not any(n.startswith(('02_Xiao/','03_Matron/')) and any(x in n.lower()for x in ('palm','finger','nail','digit','bracer','thumb','sleeve','hand','fold','wrist'))for n in k)
assert len([n for n in k if '/ball_'in n])==4
summary={'blender':hashlib.sha256((s/'chase.blend').read_bytes()).hexdigest(),'samples':827,'camera_max_delta':error(g(s)[:,:8]-g(old)[:,:8]),'neutral_arms':{},'contact':[]}
for prefix,n,r,lower,upper in [('02_Xiao/','light',.069,.333,.302),('03_Matron/','dark',.105,.414,.440)]:
 for leg in ['1','-1']:
  tag=n+leg
  dis=rig(prefix+'ball_'+tag)
  active=np.any(dis!=0,axis=(1,2))
  assert active.sum()==(827 if n=='light' else 345),active.sum()
  assert error(dis[active,:,:3]-np.eye(3)*r)<1e-6
  pts=dis[active,:,3]
  elbow=p(prefix+'elbow_'+tag)[active]
  up=rig(prefix+'upper_'+tag)[active];fore=rig(prefix+'span_'+tag)[active]
  assert error(up[:,:,3]+up[:,:,2]*.5-elbow)<6e-5
  assert error(fore[:,:,3]-fore[:,:,2]*.5-elbow)<6e-5
  assert error(fore[:,:,3]+fore[:,:,2]*.5-pts)<6e-5
  assert error(norm(up[:,:,2])-upper)<5e-5
  span=norm(pts-elbow);assert error(span-lower)<6e-5
  summary['neutral_arms'][tag]=[float(span.min()),float(span.max())]
x='02_Xiao/'
for side in ['1','-1']:
 for n,dim in [('pants',.466),('shin',.453)]:
  assert error(norm(rig(x+n+side)[:65,:,2])-dim)<.0001
 tip=p(x+'boot'+side)+rig(x+'boot'+side)[:,:,:3]@np.array([.205,0,0])
 assert tip[:41,2].min()>=-.0005
 for t in ([-.015,.622,1.224] if side=='1' else [.310,.926,1.505]):
  duration=.190 if t>1.5 else .178
  frames=np.where((np.arange(827)/24>=t)&(np.arange(827)/24<t+duration))[0]
  q=tip[frames];assert len(q)>=3 and error(np.ptp(q,axis=0))<.00005
  summary['contact'].append([side,int(frames[0]+1),int(frames[-1]+1),error(np.ptp(q,axis=0))])
  j=int(frames[0])
  assert p(x+'ball_light'+str(-int(side)))[j,0]>p(x+'ball_light'+side)[j,0],('arm',j)
blade=rig('01_Jian/BLADE')
for side,at in [('1',56),('-1',58)]:
 v=np.einsum('fij,fi->fj',blade[:,:,:3],p(x+'boot'+side)-blade[:,:,3])
 assert error(v[at:721]-v[100])<.00015
shelf=p('11_Grotto/shelf')[0,2]+.59
contact=p(x+'ball_light-1')[736:740]
assert error(contact[:,2]-.069-shelf)<.0001 and error(np.ptp(contact,axis=0))<.0001
summary['brace']=dict(frames=[737,740],drift=error(np.ptp(contact,axis=0)))
assert error(rig(x+'torso')[65:]-before[65:,ko.index(x+'torso')])<1e-6
assert error(rig('01_Jian/BLADE')[56:]-before[56:,ko.index('01_Jian/BLADE')])<1e-6
for b in ['04_Force/focus','03_Matron/mantle']:assert error(rig(b)-before[:,ko.index(b)])<1e-4
print(summary)
(s/'arm_step_check.json').write_text(json.dumps(summary,indent=2),'utf8')

