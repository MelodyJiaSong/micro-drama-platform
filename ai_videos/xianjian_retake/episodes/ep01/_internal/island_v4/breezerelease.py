from breezecheck import *
import reedrequests as shoot
from tools.production_checklist import ProductionChecklist
scopefile=T/'scope.json';listen=T/'listen.json'
auth='出片吧'
def prepare():
 d=rd(T/'dispatch.json');cold=T/('cold_'+d['hash']+'.json')
 for f,h in d['files'].items():assert sha(f)==h,f
 rev=rd(cold);question=rd(rev['evidence'])
 assert sha(rev['evidence'])==rev['source'] and rev['thread']
 assert rev['conclusion'].lstrip('*').startswith('通过') and (Path(rev['evidence']).parent/'response.txt').read_text('utf8').strip()==rev['conclusion']
 assert (R/d['work']/'review.txt').read_text('utf8')in question['question']
 assert all(sha(f)==h for f,h in question['refs'].items())
 assets=rd(T/'check.json')
 assert assets['keys']==keys and len(keys)==34
 assert rd(T/'timing.json')['master']==v['sha256']==sha(v['video'])
 assert rd(whole/'_internal/timeline.json')['fight']==sha(rd(ash/'preview.json')['video'])
 assert rd(whole/'_internal/timeline.json')['spring']==sha(rd(meet/'preview.json')['video'])
 scope=dict(primary=keys,packs=assets['packs'],authorization=auth,review=sha(cold),only='第三集《仙灵岛》LY45 风咒与初遇版。31组、3补镜，16:9 横屏，720p。林战使用新版无声走位参考，六句心声只在后期混入。保留35镜，暂不锁片。',reel=v['sha256'],duration=v['duration'])
 shoot.work=T;shoot.groups=keys;shoot.pack=pack;shoot.auth=auth;shoot.scope=scope
 if not scopefile.exists():wr(scopefile,scope)
 assert rd(scopefile)==scope
 for k in keys:
  assert (pack(k)/'prompt.txt').read_text('utf8').strip()in question['question'],k
  if not shoot.ledger(k).exists():shoot.guard(k)
 assert not shot_take.filming_checks(E,keys)
 ev=[cold,R/rev['evidence'],Path(rev['evidence']).parent/'response.txt']
 mats=list(dict.fromkeys([*d['files'],*assets['inputs'],*question['refs'],*map(rel,[*ev,scopefile,T/'dispatch.json',T/'models.json',D/'README.md',E/'story.json',E/'_internal/reference_use.json',whole/'_internal/timeline.json',whole/'_internal/verified45.json',ash/'_internal/sources.json',meet/'_internal/edits.json'])]))
 assert all(Path(f).is_file()for f in mats)
 print('Independent viewer and inputs',len(mats),len(keys),rev['thread'],flush=True)
 if 'submit'not in sys.argv:return
 reply=rd(listen)
 assert reply['heard_current_episode']is True and reply['motion_ok']is True and reply['quote'].strip() and reply['video']==v['sha256'] and reply['motion']==rd(ash/'preview.json')['sha256'] and reply['authorization']==auth
 mats.append(rel(listen))
 c=ProductionChecklist()
 if not(T/'ready.json').exists():
  (T/'before').mkdir(exist_ok=True)
  for file in (D/'production_checklist.json',D/'production_checklist.md'):
   if not (T/'before'/file.name).exists():shutil.copy2(file,T/'before'/file.name)
  c.bind(D,mats)
  def mark(k,t,fs,by='Codex · 第三集 LY45'):
   c.complete(D,k,[rel(f) for f in fs],by,t)
   print('verified',k,flush=True)
  mark('vision','把惦记客栈里的婶婶落在急着求药的选择上，让观众跟着逍遥认路、破阵，发现灵儿也渴望离岛。',[D/'README.md',*ev])
  mark('story','客栈和出海保留旧片。认出叶妖破绽，再靠莲蓬与倒影认路。初遇从受惊到问清来意、给药和约定。',ev)
  mark('dialogue','当前普通话对白按已审版本。心声后置，不演成口型。两人互报名在交药之后。',[pg,T/'timing.json',*ev])
  mark('audience','独立上下文审查通过，重点复核随身刀包位置、归还外衫时的背向和阵末节奏。',ev,'独立 Codex '+rev['thread'])
  mark('truth','普通佩刀，叶妖施风。石像六尊，破天锤最后一次碎。返程蓝衫簪子归位、原地取走，药只交接一次。',[T/'timing.json',*ev])
  mark('filming','林战16秒、22.75秒无声预演分段衔接。追雷七响，末响后灵儿入画。',[T/'timing.json',whole/'_internal/verified45.json',listen,*ev])
  mark('assets','X48B 与 LY45 使用各自定妆和多视图，声音延续已选声样。真人故事板、实机图和剪辑声轨均不作模型参考。',[scopefile,T/'check.json',E/'_internal/reference_use.json',*ev])
  mark('audio','当前第三集整集听审回执见附件。战斗心声留时，后期配音，不生成说话口型。',[listen,pg],'用户听审记录')
  mark('release',scope['only'],[scopefile,listen,*ev])
  c.gate(E);shutil.copy2(D/'production_checklist.json',T/'ready.json')
 assert sha(D/'production_checklist.json')==sha(T/'ready.json')
 c.gate(E)
 order=[keys[i]for i in [3,4,24,25,0,1,2,*range(26,34),22,23,*range(5,22)]]
 assert len(order)==34 and set(order)==set(keys)
 if not any(shoot.ledger(k).exists() for k in order):
  first=shoot.submit(order[0])
  if first['status']!='pending':raise RuntimeError('首条没有受理回执，先核实状态')
  print('first accepted',first['sid'],flush=True)
 shoot.main(order)
if __name__=='__main__':prepare()
