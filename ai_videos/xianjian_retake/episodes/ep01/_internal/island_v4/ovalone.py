from ovaltake import *
import time
from tools import shot_take
from tools.gen_turntable_videos import video_url
from tools.previz.seedance_ref import MODEL_LIMITS
def check():
 m=rd(T/'trial.json');v=rd(T/'review.json');ev=R/v['evidence'];review=rd(ev);prompt=(T/'prompt.txt').read_text('utf8')
 assert v['thread'] and sha(ev)==v['source']and review['trial']==sha(T/'trial.json')and review['question'].endswith(prompt) and v['conclusion'].lstrip('*').startswith('通过')
 assert m['user']==say and m['duration']==30 and m['resolution']=='720p' and m['model']=='seedance2.5'
 assert MODEL_LIMITS[m['model']]['max_images']>=len(m['refs'])==5 and MODEL_LIMITS[m['model']]['max_seconds']>=30
 assert sha(T/'prompt.txt')==m['prompt']
 assert not (T/'sent.json').exists()
 sheet=Z/'audio_preview.json';assert m['board']==d['board']==sha(sheet)
 assert [r['source']for r in m['refs']]==[k['src']for k in d['candidates']]==[x['images'][0]['path']for j in rd(sheet)['items']for x in j['referencePacks']]
 for r in m['refs']:
  assert r['kind']=='image'and r['tag']in prompt and sha(R/r['source'])==sha(R/r['upload'])==review['refs'][r['upload']]==r['sha256']
 heard=rd(I/'listen.json');hs=R/heard['source'];ha=R/rd(hs)['audio']
 assert heard['approved'] and sha(hs)==heard['sheet'] and sha(ha)==heard['audio']
 c=ProductionChecklist();old=c.load(D)
 assert rel(U/'scope.json') in old['inputs']and old['items']['release']['status']=='pending'
 if not(T/'before.json').exists():wr(T/'before.json',old)
 for src in [sheet,U/'selection.json',U/'index.json',U/'viewcheck.json',U/'grid.jpg']:
  shutil.copyfile(src,T/src.name)
 note=T/'authorization.json'
 wr(note,dict(when=datetime.datetime.now().isoformat(),instruction=say,scope=m['scope'],parameters={k:m[k]for k in ['model','ratio','resolution','duration']},design='这一次独立多图试验，无对白，五张远景定位图。灰白动作预演仅供导演审阅。',permitted_submissions=1,reviewedTakes=0,refs=sha(T/'trial.json'),episode_listen=sha(I/'listen.json')))
 files=[T/f for f in ['audio_preview.json','selection.json','viewcheck.json','index.json','grid.jpg','trial.json','prompt.txt','models.json','review.json','authorization.json']]+[ev,D/'README.md',I/'listen.json',hs,ha]+[R/r[k] for r in m['refs'] for k in ('upload','source')]
 wr(T/'binding.json',{rel(z):sha(z)for z in files})
 assert c.load(D)==old
 c.bind(D,[rel(y)for y in files]+[rel(T/'binding.json')])
 def mark(k,msg,z,person='Codex'):
  c.complete(D,k,[rel(y)for y in z],person,msg)
 mark('vision','救亲途中必须从林道闯过，取景要让观众知道双方何时够得到对方。只试拍一段。',[D/'README.md',T/'trial.json'])
 mark('story','双妖分别从路面和高处追来，借树错开两次进攻。第二阵大妖先放风，再扑跃，露根才可近身斩击。',[T/'index.json',T/'prompt.txt'])
 mark('dialogue','无口播、无对白、无旁白，仅环境与交手同期声。',[T/'prompt.txt'])
 mark('audience',v['conclusion'][:400],[ev,T/'review.json'],'独立观众 Codex '+v['thread'])
 mark('truth','两小一大，施法者只可能是大妖，青年用长刀，双方先接近才能触及。树保持直立。',[T/'grid.jpg',T/'prompt.txt'])
 mark('filming','五张位置图给出远景，屏幕方向固定。用实速体现动作，切换由模型处理。',[T/'audio_preview.json',T/'prompt.txt',T/'viewcheck.json'])
 mark('assets','五张本项目新作无真人空间图全部与审看版逐张比对一致，只有图片文件。无外部人物、旧片、白模或声音作为参考。',[T/'binding.json',T/'trial.json',T/'grid.jpg'])
 mark('audio','第三集整集有声版用户听审回执与原声文件仍匹配。本次为专项无对白试验，不涉及台词改动。',[I/'listen.json',hs,note],'用户听审回执')
 mark('release','用户已明确按远景候选参考图出一次战斗视频。沿用横屏720p，30秒。只此一次，不替换正片。',[note,T/'trial.json',T/'binding.json'],'用户指令，Codex 核实')
 c.gate(E);shutil.copyfile(D/'production_checklist.json',T/'ready.json')
 print('gate passed',datetime.datetime.now().isoformat(),flush=True)
def submit():
 m=rd(T/'trial.json');f=T/'sent.json'
 if f.exists():return
 if not (T/'ready.json').exists():check()
 c=ProductionChecklist();c.gate(E)
 assert sha(T/'ready.json')==sha(D/'production_checklist.json')
 text=(T/'prompt.txt').read_text('utf8');args=[a for r in m['refs']for a in ['--image',str((R/r['upload']).resolve())]]
 cmd=['dreamina','multimodal2video',*args,'--prompt='+text,'--duration=30','--ratio=16:9','--video_resolution=720p','--model_version=seedance2.5','--poll=0']
 stamp=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(T)+sha(T/'trial.json')))
 with f.open('x',encoding='utf8')as fp:json.dump(dict(request_id=stamp,time=datetime.datetime.now().isoformat(),scope=sha(T/'trial.json'),status='submitting'),fp)
 print('dispatch once',stamp,flush=True)
 r=log.cli(cmd,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=850)
 (T/'receipt.txt').write_text(r.stdout or '',encoding='utf8');(T/'err.txt').write_text(r.stderr or '',encoding='utf8')
 rec=json.loads(r.stdout);wr(T/'receipt.json',rec)
 print('accepted?',rec.get('gen_status'),rec.get('submit_id'),rec.get('credit_count'),str(rec.get('fail_reason',''))[:170],flush=True)
def collect():
 rec=rd(T/'receipt.json');sid=rec.get('submit_id')
 if not sid or rec.get('gen_status')in ['fail','failed']:return
 for j in range(155):
  if (T/'video.json').exists():break
  state=shot_take.query(E,sid,None);st=state.get('gen_status')
  wr(T/'progress.json',dict(time=datetime.datetime.now().isoformat(),status=st,submitted=sid,fail_reason=str(state.get('fail_reason',''))[:440]))
  if j%4==0:print('query',j,st,flush=True)
  if st in ['fail','failed','cancelled']:print('stop',str(state.get('fail_reason',''))[:285]);return
  if st=='success' and video_url(state):
   mov=T/'original.mp4'
   if not mov.exists()or shot_take.media_problem(mov,30):
    tmp=T/'download.mp4'
    log.download('dreamina',video_url(state),tmp,timeout=300,attempt=1)
    assert not shot_take.media_problem(tmp,30),shot_take.media_problem(tmp,30)
    tmp.replace(mov)
   wr(T/'video.json',dict(id=sid,file=rel(mov),sha=sha(mov),duration=30,credits=rec.get('credit_count')))
   print('received',mov.stat().st_size,flush=True);break
  time.sleep(24)
if __name__=='__main__':
 if 'send'in sys.argv:submit()
 if 'poll'in sys.argv:collect()
