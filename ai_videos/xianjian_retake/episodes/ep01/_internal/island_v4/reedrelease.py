from reedtail import *
sys.path.insert(0,str(R));sys.path.insert(0,str(I.parent/'s1_summit'))
from tools import shot_pack as sp, shot_take, reference_use
from tools.production_checklist import ProductionChecklist
import reedrequests as shoot
auth='好的，现在出片吧'
keys=rd(W/'keys.json')
def pack(k):return sp.shot_dir(E,k.split('_')[1],k)/sp.PACK
def prepare():
 manifest=rd(W/'validated.json')
 assert manifest['keys']==len(keys)==34 and manifest['jobs']==228
 ptr=rd(W/'dispatch.json');u=rd(ptr['path'])
 assert sha(ptr['path'])==ptr['source']
 for f,d in u['files'].items():assert sha(f)==d,f
 cold=W/('cold_'+u['hash']+'.json');review=rd(cold)
 assert review['conclusion'].lstrip('*').startswith('通过'),review['conclusion']
 assert sha(review['evidence'])==review['source']
 answer=rd(review['evidence']);assert answer['question'].startswith(u['question']) and answer['refs']==u['refs']
 assert review['thread'] and (Path(review['evidence']).parent/'response.txt').read_text('utf8').strip()==review['conclusion']
 assert not shot_take.filming_checks(E,keys)
 opts=sp.es.settings(D).get('prompt',{})
 assert shot_take.stage_resolution(opts,'final')=='720p' and opts.get('model','seedance2.5')=='seedance2.5' and opts.get('ratio','16:9')=='16:9',opts
 assert sha(v['video'])==manifest['preview']==v['sha256'] and round(v['duration']*24)==16960
 assert len(v['items'])==232
 mats=[W/'validated.json',W/'keys.json',W/'timeline.json',W/'subtitle_once.json',W/'models.json',W/'dispatch.json',R/ptr['path'],cold,R/review['evidence'],*(R/k for k in u['refs']),E/'story.json',E/'filming.json',E/'prompts.json',E/'_internal/reference_use.json',pg,I/'reeds/audiolog.json',fold('c34')/'_internal/lock75/decision.json']
 jobs,bad=sp.episode_problems(E);assert not bad
 jobs={j['id']:j for j in jobs}
 packs={}
 for k in keys:
  j=jobs[k];p=pack(k);m=rd(p/'manifest.json')
  assert sp.state(p,j)=='ok'and not j.get('stale')and not(p/sp.INVALID).exists() and not reference_use.inspect_pack(R,E,p,m),k
  assert sha(p/'manifest.json')==manifest['packs'][k]and (p/'prompt.txt').read_text('utf8').strip()==sp.filled(j['text'],j['refs']).strip()
  assert sp.filled(j['text'],j['refs']) in answer['question']
  dur=rd(W/'timeline.json')[k]['duration']
  assert '时长：%d秒'%dur in j['text'] and 4<=dur<=30
  packs[k]=dict(manifest=manifest['packs'][k],duration=dur,uploads=[sha(p/x['upload'])for x in m['refs']],prompt=m['prompt_sha256'])
  mats.extend([p/'manifest.json',p/'prompt.txt'])
  for x in m['refs']:
   assert x['kind']in ['image','audio']and sha(x['src'])==sha(p/x['file'])==x['sha256']
   mats.extend([p/x['upload'],R/x['src']])
 assert all(f.is_file()for f in mats)
 scope=dict(primary=keys,packs=packs,authorization=auth,review=sha(cold),only='第三集《仙灵岛》修订版，3 条插镜与 31 个镜组，720p 横屏。只用定妆声样、净景及独立道具，不传故事板、白模或游戏原图。',reel=v['sha256'],duration=v['duration'])
 wr(W/'scope.json',scope)
 shoot.work=W;shoot.groups=keys;shoot.pack=pack;shoot.auth=auth;shoot.scope=scope
 for k in keys:
  if not shoot.ledger(k).exists():shoot.guard(k)
 print('Review and timeline verified',len(keys),sum(m['duration']for m in packs.values()),flush=True)
 if 'submit'not in sys.argv:return
 listen=rd(W/'listen.json')
 assert listen['approved'] is True and listen['reply'].strip()and listen['authorization']==auth and listen['source']==rel(pg) and listen['sheet']==sha(pg)and listen['video']==v['sha256']
 mats.extend([W/'scope.json',W/'listen.json'])
 c=ProductionChecklist()
 if not(W/'ready.json').exists():
  for p in (D/'production_checklist.json',D/'production_checklist.md'):
   if not (W/'before'/p.name).exists():shutil.copy2(p,W/'before'/p.name)
  c.bind(D,list(dict.fromkeys(rel(f) for f in mats)))
  def mark(k,t,fs,by='Codex · 第三集仙灵岛修订版'):
   c.complete(D,k,[rel(f) for f in fs],by,t)
  ev=[cold,R/review['evidence']]
  mark('vision','让观众跟着求药的人经历走投无路，再从自己走过的路上认出出口。',[D/'README.md',*ev])
  mark('story','急返客栈，求药出海，林中遇袭，破阵，求药，约定再见。',ev)
  mark('dialogue','保留修订版对白。心声另列，只说一次，七声追雷后才求饶。',[pg,W/'subtitle_once.json',*ev])
  mark('audience','独立观众已审本批实际拍摄文本与参考图。',ev,'独立 Codex '+review['thread'])
  mark('truth','破天锤到第六尊才断，五张符、莲子和花簪各自去向清楚。',[W/'timeline.json',*ev])
  mark('filming','对照场次、时间、人物方位、雨势、近身格挡、破阵和追雷落点。',[W/'timeline.json',I/'reeds/audiolog.json',*ev])
  mark('assets','使用X48B、ZL75定妆，分别使用匹配的试镜声音，参考中不含预览画面。',[W/'scope.json',E/'_internal/reference_use.json',*ev])
  mark('audio','用户已听审本次第三集有声预览。',[W/'listen.json',pg],'用户听审记录')
  mark('release',scope['only'],[W/'scope.json',*ev])
  c.gate(E);shutil.copy2(D/'production_checklist.json',W/'ready.json')
 assert sha(D/'production_checklist.json')==sha(W/'ready.json')
 c.gate(E)
 shoot.main(keys)
if __name__=='__main__':prepare()
