from common114 import *
from tools import shot_pack as pack
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import threading
shots,reason=pack.episode_problems(E)
assert not reason
cache={};pool={};mutex=threading.Lock()
def archive(s):
 path=pack.shot_dir(E,s['scene'],s['id'])/pack.PACK
 flag=path/pack.INVALID
 if not flag.exists()or datetime.datetime.fromtimestamp(flag.stat().st_mtime).strftime('%Y-%m-%d %H:%M')!='2026-12-25 09:00':return [s['id'],'skip']
 stamp=sha(flag);record=pack.wanted(s)
 if (path/pack.MANIFEST).exists():return [s['id'],'existing']
 if not all((R/r['src']).is_file()for r in record['refs']):return [s['id'],'src_unavailable']
 assert path.resolve().is_relative_to(E/'scenes')
 (path/pack.UPLOAD).mkdir(exist_ok=True)
 for r in record['refs']:
  src=R/r['src'];f=path/r['file'];st=src.stat()
  if not f.is_file():shutil.copyfile(src,f)
  h=sha(src);assert sha(f)==h
  with mutex:lock=pool.setdefault(h,threading.Lock())
  with lock:
   if h not in cache:
    u=pack.upload_copy(path,r)
    cache[h]=path/u
   else:
    prev=cache[h]
    u=pack.UPLOAD+'/'+r['file'][:2]+'_'+r['kind']+r['tag'].lstrip('@')[2:]+prev.suffix
    if not(path/u).exists():shutil.copyfile(prev,path/u)
    assert sha(path/u)==sha(prev)
  r.update(sha256=h,size=st.st_size,mtime=int(st.st_mtime),upload=u)
 assert sha(flag)==stamp
 text=pack.filled(s['text'],s.get('refs',[]))+'\n'
 for dest,content in [(path/'prompt.txt',text),(path/pack.MANIFEST,json.dumps(record,ensure_ascii=False,indent=2)+'\n')]:
  if not dest.exists():dest.write_bytes(content.encode())
  assert rd(dest)==content
 return [s['id'],'preserved_invalid',stamp]
def safe(s):
 try:return archive(s)
 except Exception as e:return [s['id'],'error',repr(e)[:170]]
with ThreadPoolExecutor(5)as workers:result=list(workers.map(safe,shots))
save(W/'preserved.json',result)
from collections import Counter
print(Counter(x[1]for x in result),[i for i in result if i[1]=='error'][:2])

