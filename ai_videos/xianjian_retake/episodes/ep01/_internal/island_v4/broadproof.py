from broadtimeline import *
from crosspublish import write,validate,pictures
import shutil
nav=A/'_internal/review_navigation.json'
reviewtitle='第 3 集 · 登岛与林战 · 动作预演'
rawtitle='仙灵岛 · 扑击与风咒 · 实机原声'
def poseproof():
 stats={}
 for n in (32,33):
  loc=O/f'tide{n}'
  lookup=rd(loc/'keys.json')
  tr=np.load(loc/'mats.npy',mmap_mode='r')
  def get(f,k):return tr[f,lookup.index(k),:,-1].astype('float64')
  def blade(f,k):
   a=get(f,'03_Prop/grip');v=get(f,'03_Prop/swordtip')-a;u=get(f,k)-a
   return float(np.linalg.norm(u-v*np.clip(np.dot(u,v)/np.dot(v,v),0,1)))
  if n==32:
   stats['start_gap']=float(np.linalg.norm(get(330,'Leaf1/bulb')[:2]-get(330,'02_Xiao/tip')[:2]))
   stats['block']=blade(400,'Leaf1/bulb')
   stats['slash']=blade(606,'Leaf1/bulb')
   stats['dodge']=float(min(np.linalg.norm(get(f,'Leaf1/bulb')-get(f,'02_Xiao/tip'))for f in range(535,556)))
   stats['foot_shift']=float(get(547,'02_Xiao/boot1')[1]-get(515,'02_Xiao/boot1')[1])
   assert stats['block']<.31 and stats['slash']<.21 and stats['dodge']>.90 and stats['foot_shift']>.58
  else:
   stats['attack_gap']=float(np.linalg.norm(get(180,'Leaf2/bulb')[:2]-get(180,'02_Xiao/tip')[:2]))
   stats['postleap_gap']=float(np.linalg.norm(get(327,'Leaf2/bulb')[:2]-get(327,'02_Xiao/tip')[:2]))
   stats['vine_block']=blade(355,'Root/claw-1')
   stats['cut2']=min(blade(f,'Root/claw1') for f in range(574,583))
   stats['cut']=min(blade(f,'Root/claw-1') for f in range(480,489))
   assert stats['attack_gap']>12 and 4.5<stats['postleap_gap']<5.9 and stats['vine_block']<.1 and stats['cut']<.18
  stats[f'blend{n}']=sha(loc/'island.blend')
  assert len(info(O/f'motion{n}.mp4'))==1
  assert int(info(O/f'motion{n}.mp4')[0]['nb_frames'])==720
 print({k:round(v,3)for k,v in stats.items()if not k.startswith('blend')},flush=True)
 save(O/'proof.json',stats)

if __name__=="__main__":poseproof()
