"""第一集本地审片，核验当前剪辑后从印片区发布，新目录与初剪留样分离。"""
from releaseK import *
import shutil
from finishDuet import load_pick
def alias(src,dst):
 if dst.exists():
  assert sha(dst)==sha(src)
  return
 dst.parent.mkdir(exist_ok=True,parents=True)
 try:os.link(src,dst)
 except OSError:shutil.copyfile(src,dst)
 assert sha(dst)==sha(src)
def issue(mode):
 assert mode in ('python','film')
 grid=V/'drawing'/'screen'/mode
 current=get(grid/'reel.json')
 check=get(grid/'pair-full.json')
 pick,choice=load_pick(mode)
 assert current['selection']==sha(pick)
 subjects=[fp(mode),gray(mode),pair(mode)]
 src=[grid/file.name for file in subjects]
 assert check['sources'][0]==current['record']
 for info,k,file in zip(check['sources']+[check['result']],src,subjects):
  assert k.is_file() and info['file']==rel(k)and sha(k)==info['sha256']and info['frames']==18025
  info['file']=rel(file)
 current['record']=check['sources'][0]
 assert len(current['shots'])==len(choice)==215
 for row in current['shots']:
  assert row['model']==choice[row['sid']]['model']
 assert current['score']==sha(deliver_audio())and current['ass']==sha(V/'dialogueJ.ass')
 print('已核对',mode,len(current['shots']),flush=True)
 updates=subjects+[qc_reel(mode),qc_pair(mode)]
 if (title(mode)/'preview.json').exists():
  assert ready(mode)==check and get(qc_reel(mode))==current
  return
 # Only our unpublished laboratory master can be superseded. Keep the previous edit in its own directory.
 if any(q.exists()for q in updates):
  if all(q.exists()for q in updates)and get(qc_reel(mode))==current and get(qc_pair(mode))==check:
   ready(mode);return
  old=ready(mode)
  root=V/'drawing'/'screen'/'workprints'/(mode+'-'+old['sources'][0]['sha256'][:16])
  for q in updates:alias(q,root/q.name)
  dump(root/'origin.json',[dict(file=rel(q),backup=rel(root/q.name),sha256=sha(q))for q in updates])
  print('另存工作拷贝',rel(root),flush=True)
 todo=[]
 for a,b in zip(src,subjects):
  p=b.with_suffix('.new.mp4')
  alias(a,p);todo.append((p,b))
 for data,b in [(current,qc_reel(mode)),(check,qc_pair(mode))]:
  p=b.with_suffix('.new.json');dump(p,data);assert get(p)==data;todo.append((p,b))
 for p,b in todo:os.replace(p,b)
 assert ready(mode)==check
 print(mode,rel(subjects[0]),current['record']['sha256'],flush=True)
if __name__=='__main__':issue(sys.argv[1])
