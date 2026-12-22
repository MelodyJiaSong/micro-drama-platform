from boards import *
def failed(k):
 f=w/f'b{k:02}.log'
 s=f.read_text(encoding='utf8',errors='ignore')
 tid=re.search('thread_id.{1,10}?([a-f0-9-]{36})',s)[1]
 audit=(chars/'_internal/request_log.md').read_text(encoding='utf8')
 ok=tid in audit and 'failed' in s and '429' in s
 hits=list((Path.home()/'.codex/generated_images'/tid).glob('**/*.png'))
 print(k,tid,ok,hits,flush=True)
 assert ok and not hits and not f.with_suffix('.png').exists()
def resume(k):
 f=w/f'b{k:02}.log'
 if f.with_suffix('.png').exists():return
 if f.exists():
  if f.stat().st_size==0:return
  if f.read_text(encoding='utf8',errors='ignore').strip()!='paused for rate limit':failed(k)
  saved=w/'attempts';saved.mkdir(exist_ok=True)
  target=saved/(f.stem+'_'+str(len(list(saved.glob(f.stem+'*'))))+'.log')
  f.rename(target)
 draw(k)
if __name__=='__main__':
 if sys.argv[1]=='check':
  for f in w.glob('b??.log'):
   if f.stat().st_size>300:failed(int(f.stem[1:]))
 else:
  ids=list(map(int,sys.argv[1:]))
  while len(list(f for f in w.glob('b??.log') if f.stat().st_size==0))>2:time.sleep(6)
  with cf.ThreadPoolExecutor(4)as pool:
   pending=set()
   while pending or ids:
    pending={q for q in pending if not q.done()}
    running=sum(f.stat().st_size==0 for f in w.glob('b??.log'))
    if ids and running<4 and len(pending)<4:
     k=ids.pop(0);pending.add(pool.submit(resume,k));print('begin',ts(),k,flush=True)
     time.sleep(14)
    else:time.sleep(6)
