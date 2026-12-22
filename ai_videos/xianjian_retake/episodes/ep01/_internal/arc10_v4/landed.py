from hear_cast import *
import shutil
ids=sorted(map(int,read(w/'people.json')))
def stage(i):
 c=actor(i);name=c.name
 f=actual(i)
 if not f:return False
 target=c/(name+'_turntable.mp4')
 if f!=target:
  assert not target.exists()
  shutil.copy2(f,target)
  assert sha(target)==sha(f)
 audio=c/'views'/(name+'_audio.mp3')
 if i in (4,5,6,35,37):audio=c/'_internal/arc_v4'/(name+'_audio.mp3')
 if not audio.exists():
  audio.parent.mkdir(exist_ok=True,parents=True)
  ff('-i',target,'-vn','-ac',1,'-ar',48000,'-b:a','192k',audio)
 return True
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4)as pool:print('pending',[i for i,r in zip(ids,pool.map(stage,ids))if not r])
