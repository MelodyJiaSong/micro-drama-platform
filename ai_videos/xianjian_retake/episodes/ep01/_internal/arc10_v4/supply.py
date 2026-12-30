from dub import *
from concurrent.futures import ThreadPoolExecutor
castvoice.update({41:'Sarah',43:'Jessica',44:'Roger',45:'Liam',46:'Bill',47:'George',48:'Alice',50:'Eric',51:'Laura',53:'Bella',54:'Will',55:'Roger',56:'Charlie',57:'Matilda',58:'Bill',59:'Callum',60:'Brian',61:'Jessica',62:'Harry',63:'Eric',64:'Adam',65:'Charlie',66:'George',67:'Chris',68:'Will',69:'Roger',70:'Bella',71:'Laura'})
def resume(f):
 req=read(f);rid=req['request_id'];k=f.parent.name
 if recorded(f.parent/'result.json'):return True
 try:
  r=status(rid)
 except Exception as e:
  if 'HTTP 404' in str(e) and 'Unknown job' in str(e):
   if (f.parent/'notfound.json').exists():return False
   save(f.parent/'notfound.json',dict(rid=rid,t=time.time()))
   print(k,'reconcile missing job',flush=True)
   r=call('POST /v1/jobs same request after confirmed Unknown job',req,lambda:MediaClient().generate(**req))
  else:raise
 save(f.parent/'status.json',r)
 if r['state']=='completed':
  if k.endswith('_el'):return replacement(k[:-3])
  sp.render(row(k));return bool(take(k))
 if r['state']in ('error','failed','unknown'):print(k,r['state'],str(r.get('error'))[:70],flush=True)
 return False
def get(k):
 f=cache/k/'ticket.json'
 try:
  if recorded(f):return resume(f)
  return replacement(k)
 except Exception as ex:
  print(k,str(ex)[:100],flush=True)
  return False
def reuse():
 for k,(i,name,text) in cases.items():
  if i<41 or take(k):continue
  t=w/'listen'/f'actor{i}.json'
  if not recorded(t) or hz(read(t)['text'])!=hz(text):continue
  f=cache/k;f.mkdir(exist_ok=True);a=f/'sample.wav'
  ff('-i',actual(i),'-vn','-ar',48000,'-ac',1,a)
  save(f/'result.json',dict(who=name,text=text,path=a.name,sha=sha(a),sample=sha(actual(i))))
  print('sample',k,i,flush=True)
if __name__=='__main__':
 HotspotReviewGate().check(cache,'pre_audio')
 if sys.argv[1]=='get':
  for t in range(int(sys.argv[2])):
   for f in sorted(InternalArchive.glob(cache,'*/ticket.json')):
    if f.parent.name in switch or recorded(f.parent/'result.json'):continue
    try:resume(f)
    except Exception as ex:print(f.parent.name,str(ex)[:100],flush=True)
   print('ready',sum(bool(take(k))for k in cases),flush=True)
   if t<int(sys.argv[2])-1:time.sleep(32)
 else:
  reuse()
  ks=[k for k in cases if not take(k) and not recorded(cache/k/'ticket.json') and not recorded(cache/(k+'_el')/'ticket.json')]
  print(len(ks),ks[:3],flush=True)
  with ThreadPoolExecutor(3)as pool:
   for j in range(0,len(ks),9):
    ok=list(pool.map(get,ks[j:j+9]))
    if not any(ok):break
