"""Version-local evidence only. Never reuse a sibling episode's release approval."""
from core import *
from datetime import datetime
from tools.production_checklist import ProductionChecklist
K=H/'conform'
preview=U/'preview.json';plan=read(K/'plan.json');media=read(K/'precut.json');d=read(preview)
assert plan['source']==sha(preview) and media['manifest']==sha(K/'plan.json')
assert len(media['files'])==8 and all(sha(Path(x['path']))==x['sha'] for x in media['files'])
assert len(media['files'])+plan['clipCount']==len(d['items'])==80
assert not plan['submitted']
doc=read(H/'readiness.json')
assert sha(preview)==doc['manifest']==read(H/'screen_order.json')['source']
src=Path('.audit/adhoc_agents/2026-12-25')
proof=[src/'lotus125cold/recheck.txt',src/'lotus125views/match.txt',src/'lotus125c/second.txt']
checklist=read(D/'production_checklist.json')
flags={k:sha(k)for k in proof}
for k in [preview,H/'metadata.json',H/'screen_order.json',H/'readiness.json',H/'validation.json',H/'composite.json',H/'pairs.json',H/'browser-normal.json',H/'check.json',H/'reopen.json',K/'precut.json',K/'plan.json',D/'0_research/game_capture/_internal/fidelity/lotus125/report.json']:
 flags[k]=sha(k)
for g in d['seedance']['groups']:
 assert g['promptSha256']==sha(Path(g['promptPath']))
 assert all(i['sha256']==sha(Path(i['path']))for i in g['inputs'])
issues=[]
for name in ['browser.json','browser-normal.json']:
 br=read(H/name)
 assert br['master']==d['sha256'] and br['pair']==d['pairedPreview']['sha256']and br['groups']==80 and not br['missed']and not br['errors']
if checklist['inputs'].get(preview.as_posix())!=sha(preview):issues.append('本剧共享制作清单不包含本版预演，不沿用其他集的批准。')
else:
 try: ProductionChecklist().gate(preview)
 except Exception as exc:issues.append(str(exc))
if doc['missing'] or doc['markers']:issues.append('预演中三句未有实际配音，整段试听确认尚缺。')
if doc['isolatedFailures']:issues.append('隔离模型单独评测仍有漏检，规则组合复核单列，保留原测结果。')
state=read(H.parent/'lotus_verify124/performance-takestate.json')
result=dict(created=datetime.now().astimezone().isoformat(),url=br['url'],source=plan['source'],scope='出林至桃林水声，止于下一场前',links={k.as_posix():v for k,v in flags.items()},budget=plan['estimatedCredits'],missing=doc['missing'],audio=state,issues=issues,planOnly=True,submitted=0,clearForReviewBatch=not issues)
write(K/'release.json',result)
print('bound',len(flags),'records. No video request. Holds:',issues)
sys.exit(1 if issues else 0)
