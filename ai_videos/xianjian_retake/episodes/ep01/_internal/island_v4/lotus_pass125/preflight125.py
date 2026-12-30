"""只做本镜段审核准备。不得修改其他批次的清单，不提交媒体请求。"""
from core import *
from tools import video_review as vr
from tools.production_checklist import ProductionChecklist,STATE,PAGE
from datetime import datetime
K=H/'conform';source=U/'preview.json'; m=read(source); clip=read(K/'plan.json');release=read(K/'release.json')
aud=Path('.audit/adhoc_agents/2026-12-25')
groups=m['seedance']['groups']
assert clip['source']==release['source']==sha(source)
assert all(sha(Path(p))==h for p,h in release['links'].items())
assert m['seedance']['model']=='Seedance 2.5' and '720p' in m['seedance']['format'] and '16:9' in m['seedance']['format']
keep=['M001','M002','M006','M008','M009','M019','M050','M051']
assert [r['id']for r in read(K/'precut.json')['files']]==keep
items={r['id']:r for r in clip['edit']}
pending={}
voices=set()
for g in groups:
 row=items[g['id']];idx=g['shots'][0]['item']-1
 it=m['items'][idx]
 actual='\n'.join((g['prefix'],g['shots'][0]['text'],g['suffix']))
 assert g['promptSha256']==row['prompt']==sha(Path(g['promptPath']))
 assert actual==Path(g['promptPath']).read_text('utf8')
 assert row['key']==it['key']and row['match']==it['detail']
 for a in g['inputs']:
  assert sha(Path(a['path']))==a['sha256']
  if a['kind']=='audio':voices.add(a['sha256'])
 if g['id'] in keep:
  assert row['action']=='retain_pending_join_check'
  continue
 assert row['action']=='planned_only'and row['seconds']==g['seconds']
 pending[g['id']]=row['reason']+' 本镜重点为'+it['title'].split(' · ')[-1]+'。'
assert len(pending)==72 and sum(items[i]['seconds']for i in pending)==289 and len(voices)==1
assert len(read(H/'pairs.json'))==29 and not read(H/'validation.json')['prompt']['current']
assert all(o['composite']['status']=='pass'for v in read(H/'composite.json')['results'].values()for o in v)
assert '必修问题为零' in (aud/'lotus125cold/recheck.txt').read_text('utf8')
assert not read(H/'screen_order.json')['actual']
old=read(D/STATE)
out=K/'review-ready';out.mkdir(exist_ok=True)
review={
 'vision':('从出林确认安全到桃林闻水声。观众跟随少年辨清荷叶、认出药材、分辨观音与六尊石武士，破阵去求药，遇人前停。',[D/'README.md',source,K/'plan.json']),
 'story':('第四尊碎落再见水路中断，决定绕行。击碎末尊后循单砖白光登台，靴底踩实才起柱。',[H/'screen_order.json',aud/'lotus125cold/recheck.txt']),
 'dialogue':('单人普通话。十句分别核对动作、说话时长、顺序与台词原文。M030、M031、M044 的表演尚缺，听审单列。',[source,H/'readiness.json']),
 'audience':('同一独立观众复审125图文及抽帧通过，未发现必修项。未替代用户听审。',[aud/'lotus125cold/recheck.txt',aud/'lotus125cold/recheck.jsonl']),
 'truth':('实机核对。石像碎石保留、柱路显现节奏是改编；锁定同一格提示和脚踩。',[D/'0_research/game_capture/_internal/fidelity/lotus125/report.json',H/'reopen.json',aud/'lotus125c/second.txt']),
 'filming':('80镜对齐，变更的机位重新取样。音画双模式全段播完。模型单独仍会漏检，显式规则、原文顺序、独立审图交叉检查。',[H/'validation.json',H/'browser-normal.json',H/'composite.json',H/'screen_order.json',aud/'lotus125views/match.txt']),
 'assets':('482份项目内输入逐项核对。十处声线参考为同一文件，逐镜位置图与主图同源。八镜旧片无损预剪。',[H/'served.json',H/'linktest.json',K/'precut.json',H/'readiness.json'])}
x=dict(source=source.as_posix(),sha256=sha(source),groups=pending,voice_reference=next(iter(voices)),seconds=289,estimated=5780,keep=keep)
write(out/'scope.json',x)
write(out/'evidence.json',{k:dict(note=v[0],evidence={p.as_posix():sha(p) for p in v[1]})for k,v in review.items()})
print('coverage',len(groups),'retained',len(keep),'planned',len(pending),x['seconds'],x['estimated'])
print('current audio task',read(H.parent/'lotus_verify124/performance-takestate.json'))
print('matching existing reviews',[(f.parent.name,(f.parent/'clicked.json').exists())for f in vr.QUEUE.glob('*/review.json')if read(f)['plan']['source']==x['source']])
print('bound to project:',x['source']in old['inputs'])
