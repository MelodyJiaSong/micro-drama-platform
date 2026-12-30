"""本集单次配音场次。取回音轨和词级收据后再排下一场。单次命令无守护任务。"""
from dry import *
def accept(k,n):
 f=rec/k
 t=roles(n);req=get(f/'request.json')
 assert req['options']==t['options'] and req['model']==voice and t['text']in req['prompt']
 q=dict(slate=t['slate'],text=t['text'],role=t['role'],voice=t['voice'],cues=t['cues'],model=voice,request_id=req['request_id'])
 if k==label(n):dump(f/'slate.json',q)
def note():
 accept('d004',4);accept('d066',66)
 for k in ['T001','t019']:
  p=rec/k;s=get(p/'actual.json')[0];dump(p/'hold.json',dict(sha256=s['sha256'],why='裸文本预选的对白带有器乐声，不能跟原有音乐一同使用。按导演本改录独立人声。'))
 note=L/'record'/'iteration.json'
 doc=dict(session='第一集三剪 · 原创分场干声',source=sha(L/'sessions.json'),script=sha(V/'dry.py'),trial=[get(rec/k/'hold.json')for k in ('T001','t019')],scope='仅录新导演本中的带表演指示的单人对白，无配乐、无音效、无视频。旧版裸句和散段状态维持原样，不调用旧任务的重提入口。T024、T048需有特定远近和声线的独立干声，T079跟正式演员相同，录三句而非四句。',approved='用户要求本集改用已恢复的媒体服务 SeedAudio 1.5 整体配音并允许音频使用积分。')
 if note.exists():assert get(note)==doc
 else:dump(note,doc)
def record(k):
 p=rec/k
 if (p/'actual.json').exists() and (L/'qc'/('record'+k)/'scribe.json').exists():return 'ready'
 if (p/'status.json').exists()and get(p/'status.json')['state']=='failed':return 'failed'
 try:return listen(k)
 except Exception as ex:
  print('暂缓',k,str(ex)[:281],flush=True)
  return 'check'
def call(ids):
 note();cases=[]
 for k in sorted([p.parent.name for p in rec.glob('*/request.json')]):
  p=rec/k
  if (p/'status.json').is_file()and get(p/'status.json')['state']in['unknown','failed']:continue
  if not (L/'qc'/('record'+k)/'submit.json').exists():cases.append(k)
 todo=collections.deque(cases)
 for n in ids:
  k=label(n)
  if (rec/k/'request.json').exists():continue
  t=time.time()
  for _ in range(min(len(todo),3)):
   slot=todo.popleft();state=record(slot)
   if state in ('ready','failed','noscribe'):continue
   if state in ('unknown','check'):print('核查后再继续',slot);return
   todo.append(slot);break
  if len(todo)>=10:print('已到排练容量',len(todo),flush=True);return
  select(n)
  if not(rec/k/'accepted.json').is_file():print('缺回执',k,flush=True);return
  todo.append(k)
  time.sleep(max(1.,24.-(time.time()-t)))
 for k in todo:record(k)
if __name__=='__main__':
 l=sys.argv[1:]
 if l[0]=='pass':
  for k in l[1:]:record(k)
 else:call([int(n)for n in l])
