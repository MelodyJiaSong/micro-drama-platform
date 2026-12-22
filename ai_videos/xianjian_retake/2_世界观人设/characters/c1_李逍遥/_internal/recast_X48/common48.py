from pathlib import Path
import sys,os,shutil,hashlib,json,datetime,subprocess,re,uuid,copy,time,collections
from concurrent.futures import ThreadPoolExecutor,as_completed
work=Path(__file__).resolve().parent
li=work.parents[1]
chars=li.parent
assets=chars.parent
show=assets.parent
root=show.parents[1]
sys.path.insert(0,str(root))
ep=show/'episodes/ep01'
ward=ep/'_internal/recast_X48'
ward.mkdir(exist_ok=True,parents=True)
nav=assets/'_internal/review_navigation.json'
cc=assets/'_internal/continuity.json'
src=chars/'_internal/casting/G001/v6/X48.png'
portrait=work/'portrait.png'
video=work/'c1_X48_turntable.mp4'
prior=ep/'_internal/ep01_720_review/release_720/confirmation.json'
fp=ep/'filming.json';pp=ep/'prompts.json';sb=ep/'storyboard/storyboard.json'
def ts():return datetime.datetime.now().isoformat(timespec='seconds')
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def rel(p):return Path(p).resolve().relative_to(root).as_posix()
def txt(f,s):
 f.parent.mkdir(exist_ok=True,parents=True)
 q=f.with_suffix('.tmp'+uuid.uuid4().hex)
 q.write_text(s,encoding='utf8',newline='\n');q.replace(f)
def save(f,obj):txt(f,json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def cmd(*args):return subprocess.check_output([str(k)for k in args],cwd=root)
def ff(*args):return cmd('ffmpeg','-v','error','-nostdin','-threads',3,'-filter_threads',3,'-y',*args)
def probe(p):return json.loads(cmd('ffprobe','-v','error','-show_streams','-of','json',p))['streams']
def card(book,id='c1'):return next(c for g in book['groups']for c in g['cards'] if c['id']==id)
def backup(f):
 b=work/'before'/f.relative_to(show)
 if not b.exists()and f.is_file():
  b.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,b);assert sha(b)==sha(f)
def promote(f,g):
 assert f.exists() and g.is_relative_to(show)
 if g.exists() and sha(g)==sha(f):return
 backup(g)
 g.parent.mkdir(exist_ok=True,parents=True)
 tmp=g.with_suffix('.tmp'+uuid.uuid4().hex)
 shutil.copy2(f,tmp);assert sha(f)==sha(tmp);tmp.replace(g)
def figs():
 for path in (sb,fp,pp):
  d=read(path)['content']
  print(path.name,len(d['scenes']),list(d.keys()),list(d['scenes'][0].keys()))
  for i in (0,6,16):
   if len(d['scenes'])<=i:continue
   s=d['scenes'][i];sh=s['shots'][0]if s.get('shots')else{}
   print(s['id'],list(sh.keys())[:26]);print(str(sh)[:600])
 print(str(card(read(cc)))[:1800]); print(str(read(prior))[:530])
if __name__=='__main__':figs()

