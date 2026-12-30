from plan import *
sys.path.insert(0,str(R))
from tools.production_checklist import ProductionChecklist
from contextlib import contextmanager
@contextmanager
def check():
 judge=R/'.audit/adhoc_agents/2026-12-24/inn047/spawns/eye047/output.md'
 pics=[B/'proposed.jpg',B/'silent.jpg',C/'one.srt']
 doc=judge.read_text('utf-8-sig').lower()
 assert 'blockers: []' in doc and all(sha(f) in doc for f in pics)
 plan=B/'decision.json'
 assert sha(V)==rd(plan)['version']==rd(A/'verified.json')['sha']
 assert sha(S)==rd(plan)['sha']
 assert sha(E/'story.json')==rd(A/'approved.json')['inputs'][rel(E/'story.json')]
 history=E/'_internal/ep01_720_review/release_720/confirmation.json'
 assert sha(history)==rd(A/'approved.json')['inputs'][rel(history)]
 c=ProductionChecklist()
 previous=B/'before';previous.mkdir(exist_ok=True)
 state=D/'production_checklist.json'
 key=sha(state)
 for name in ['production_checklist.json','production_checklist.md']:
  if not (previous/name).exists():shutil.copy2(D/name,previous/name)
 assert sha(previous/state.name)==key==sha(state)
 files=[plan,judge,*pics,V,S,E/'story.json',history,A/'verified.json',B/'splice.py']
 c.bind(D,[rel(f) for f in files])
 owner=sha(state)
 try:
  def mark(item,note,refs,by='Codex · EP01 剪辑'):
   nonlocal owner
   assert sha(state)==owner
   c.complete(D,item,[rel(f)for f in refs],by,note)
   owner=sha(state)
  mark('vision','客栈迎客时首领安静打量逍遥，等婶婶离开才开口。',[D/'README.md',plan])
  mark('story','保持迎客、退酒、授剑因果及全片顺序。',[E/'story.json',judge])
  mark('dialogue','无新增对白，借用闭口表演段，保留原声。',[C/'one.srt',B/'silent.jpg'])
  mark('audience','核对整集字幕和迎客接戏图，结论仅限所审材料。',[judge,*pics],'独立 Codex eye047')
  mark('truth','保持同一首领、同一走廊和人物方向。',[judge,B/'proposed.jpg'])
  mark('filming','保留全景和反打的两处剪辑点，反打原生 720p。',[plan,B/'proposed.jpg'])
  mark('assets','保留同一条原片，使用其闭嘴段，仅供本地审看。',[plan,history])
  mark('audio','沿用第一集整集听审与上一轮指定的混音，不重编码声音。',[history,A/'verified.json',A/'scope.json'],'用户既有听审及原声修订')
  mark('release','限本次本机修正，无外部提交、发布或锁片。',[plan,history],'用户指示，Codex 核对')
  c.gate(E)
  assert sha(state)==owner
  shutil.copy2(state,B/'approved.json')
  print('gate OK',flush=True)
  yield
 finally:
  if sha(state)==owner:
   for name in ['production_checklist.json','production_checklist.md']:shutil.copy2(previous/name,D/name)
   assert sha(state)==key
   print('previous scope restored',flush=True)
  else:print('Concurrent change preserved',flush=True)

