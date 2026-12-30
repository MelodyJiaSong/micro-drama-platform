from landed import *
import speech as sp
from collections import defaultdict
jm=next(m['id']for m in modeldb['models'] if m['provider']=='jimeng' and m['kind']=='voice' and m['id']!=model and m['available'])
el=modeldb['review_fallback_voice_model']
uid={q['name'].split()[0]:q['id'] for m in modeldb['models'] if m['id']==el for q in m['voices']}
cases={k:(i,r['who'].split('（')[0],line)for n in range(1,11)for k,g,i,j,r,line in cueinfo(n)if i and (g>=48 or '暂用字幕'in r['who'])}
styles={k:style for k,_,_,_,style in read(w/'speechplan.json')}
switch={f.parent.name for f in InternalArchive.glob(cache,'*/ticket.json') if read(f)['model']==model}
castvoice={30:'Bill',31:'George',1:'Will',29:'Chris',34:'Jessica',42:'Liam',52:'Eric',49:'Liam',4:'Charlie',19:'Laura',5:'Roger',6:'Callum',2:'Sarah',3:'Harry',37:'Lily',35:'Alice',38:'Daniel',39:'Brian',24:'Liam',36:'Bella',8:'George'}
def take(k):
 for f in (cache/(k+'_el'),cache/k):
  if recorded(f/'result.json'):
   meta=read(f/'result.json');return f/meta['path']
def row(k):
 i,name,line=cases[k]
 return [k,name,i,line,styles.get(k,'像日常聊天，普通话清楚')]
def replacement(k):
 i,name,line=cases[k]
 folder=cache/(k+'_el');folder.mkdir(exist_ok=True)
 if recorded(folder/'result.json'):return True
 t=folder/'ticket.json'
 c=MediaClient()
 if recorded(t):
  req=read(t);rid=req['request_id'];job=status(rid)
 else:
  opts=dict(voice_id=uid[castvoice[i]])
  rid=audio_request_id(el,line,1,opts)
  req=dict(model=el,request_id=rid,prompt=line,options=opts,authorization='用户明确允许本次 EP01-10 故事板预览通过媒体服务改用 ElevenLabs 补缺，可能消耗额度。')
  with t.open('x',encoding='utf8')as fh:json.dump(req,fh,ensure_ascii=False)
  job=call('POST /v1/jobs',req,lambda:c.generate(**req))
 for j in range(60):
  state=job.get('state')
  if state in ('completed','unknown','error','failed','cancelled'):break
  time.sleep(3);job=status(rid)
 save(folder/'status.json',job)
 if state!='completed':print('EL',k,state,str(job.get('error'))[:130],flush=True);return False
 files=call('GET artifacts',{'job_id':rid,'output':str(folder)},lambda:c.download(rid,folder))
 a=next(Path(q)for q in files if Path(q).suffix.lower() in ('.wav','.mp3','.m4a'))
 save(folder/'result.json',dict(who=name,text=line,path=a.name,sha=sha(a),rid=rid))
 print('EL',k,a.stat().st_size,flush=True);return True
locks=defaultdict(threading.Lock)
def run(k):
 try:
  if take(k):return True
  if k in switch or k.startswith(('019_','020_')):return replacement(k)
  with locks[cases[k][0]]:
   if not recorded(cache/k/'ticket.json'):asset(cases[k][0])
  sp.render(row(k))
  return bool(take(k))
 except Exception as e:print(k,type(e).__name__,str(e)[:180],flush=True);return False
if __name__=='__main__':
 HotspotReviewGate().check(cache,'pre_audio')
 sp.model=jm
 ks=[k for k in cases if not take(k)]
 if sys.argv[1]=='test':ks=[ks[0],*ks[6:16]]
 elif sys.argv[1]=='group':ks=[k for k in ks if int(sys.argv[2])<=int(k[:3])<=int(sys.argv[3])]
 elif sys.argv[1]=='el':
  for k in sys.argv[2:]:replacement(k)
  sys.exit()
 else:ks=sys.argv[1:]
 print(len(ks),ks[:12],flush=True)
 with concurrent.futures.ThreadPoolExecutor(12)as pool:
  for j in range(0,len(ks),24):
   group=ks[j:j+24]
   results=list(pool.map(run,group))
   if sum(results)<len(group)*.6:break
