import json,sys,os,datetime,hashlib,shutil,subprocess as sp,time,uuid
from pathlib import Path
W=Path(__file__).resolve().parent
I=W.parent
E=I.parent.parent
D=E.parent.parent
R=D.parent.parent
sys.path.insert(0,str(R));os.chdir(R)
from tools.production_checklist import ProductionChecklist
from tools.service_request import RequestLog
from tools.media_client import MediaClient
from tools import shot_take,shot_pack
from tools.gen_turntable_videos import video_url
from concurrent.futures import ThreadPoolExecutor
C=ProductionChecklist();log=RequestLog(E);F=D/'production_checklist.json'
V=E/'previews/ep01_inn052';A=V/'audio_preview.json';H=E/'_internal/ep01_720_review/release_720/confirmation.json'
T=R/'.audit/adhoc_agents/2026-12-25/inn053'
ad=T/'spawns/firstlook'
def rel(p):return Path(p).resolve().relative_to(R).as_posix()
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
 t=Path(p).with_suffix('.tmp'+str(os.getpid())); t.write_text(json.dumps(x,ensure_ascii=False,indent=2),'utf8');t.replace(p)
def now():return datetime.datetime.now().astimezone().isoformat()
def probe(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,duration,r_frame_rate:format=duration','-of','json',str(p)]))
def joined(g):return '\n'.join([g['prefix'],g['shots'][0]['text'],g['suffix']])
def event(p,**x):
 with p.open('a',encoding='utf8')as f:f.write(json.dumps(dict(ts=now(),task_id='inn053',**x),ensure_ascii=False)+'\n')
assert sha(A)=='60484da6ad5a041b34a36495a60055a6f4b85ac25afdb8f35a1c27471b8be072'
P=read(A);groups=P['seedance']['groups'];keys=[g['id'] for g in groups];plan=W/'plan.json'
reviewed=groups
groups=read(plan)['groups']
assert sha(plan)=='8cc9f14d235fd8442bc39483f6293eb0b07174b6cf77c408b7a2adbe45d2eb22'
def prep():
 from copy import deepcopy
 for g0,g in zip(reviewed,groups):
  k=g0['id']
  expected=deepcopy(g0)
  if k in read(plan)['details']:
   expected['shots'][0]['text']+=read(plan)['details'][k]
   expected.update(promptPath=rel(W/k/'prompt.txt'),promptSha256=sha(W/k/'prompt.txt'))
  assert expected==g and sha(g0['promptPath'])==g0['promptSha256']

 if not (ad/'prompt.md').exists():
  (ad/'prompt.md').write_text('EP1 独立冷眼观众。审阅 '+rel(A)+' '+sha(A)+' 的分镜、对白与 positions-28.png，按原有客房段上下文判断是否通过及实拍后必查项。','utf8')
  event(T.parent/'index.jsonl',task_type='review',task_name='仙剑第一集客栈补拍',status='started',run_dir=rel(T))
  event(T/'events.jsonl',event='worker.spawn',worker_id='firstlook',input=sha(A))
 for file in ['production_checklist.json','production_checklist.md']:
  if not (W/file).exists():shutil.copy2(D/file,W/file)
 m=W/'models.json'
 if not m.exists():save(m,log.invoke('media_generation_service','GET /v1/models',{'target':rel(E),'output':rel(m)},lambda:MediaClient().request('GET','/v1/models')))
 conf=read(H)
 assert sha(conf['review']['path'])==conf['review']['sha256']
 assert sha(P['source']['path'])==P['source']['sha256']and sha(P['audio'])==P['sha256']
 model=next(z for z in read(m)['models']if z['id']=='jimeng_video'and z['available'])
 params=model['parameters']
 assert '720p'in params['resolution']['by_model']['seedance2.5'] and '16:9'in params['ratio']['enum']
 assert keys==['B%02d'%j for j in range(1,29)]and sum(g['seconds']for g in groups)==131
 assert sum(len(g['inputs'])for g in groups)==209
 for g,b in zip(groups,P['items']):
  assert len(g['shots'])==1 and g['shots'][0]['staging']['key']==b['key']
  assert sha(g['promptPath'])==g['promptSha256']and Path(g['promptPath']).read_text('utf8').strip()==joined(g)
  for x in g['inputs']:
   assert sha(x['path'])==x['sha256']and x['kind'] in ['image','audio']
   if x['kind']=='audio':assert x['sha256']in [conf['voice_samples'][j]['sha256']for j in ['1','2','6']]
  d=W/g['id'];d.mkdir(exist_ok=True)
  if not (d/'manifest.json').exists():save(d/'manifest.json',g)
  assert read(d/'manifest.json')==g
  print(g['id'],g['seconds'],len(joined(g)),len(g['inputs']))
 for q in P['cues']:assert sum('「'+q['text']+'」'in g['suffix'] for g in groups)==1,q
 data=dict(model='seedance2.5',resolution='720p',ratio='16:9',source=rel(A),sha=sha(A),groups=groups,details=read(W/'details.json'))
 if not plan.exists():save(plan,data)
 assert read(plan)==data
 scope=W/'scope.json'
 x=dict(authorization='好的，重新出片吧',groups=keys,hash=sha(plan),total=131,confirmation=sha(H),source=P['source'],details=read(W/'details.json'),only='EP1 酒剑仙原声段落，28 个独立机位每镜一条，位置图，仅限内部制作，不发布。')
 if not scope.exists():save(scope,x)
 assert read(scope)==x
 print('confirmed',sha(plan),len(P['cues']),conf['render_options'])
if __name__=='__main__':prep()
