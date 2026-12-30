from cut import *
from datetime import datetime,timezone
B=W.with_name('eval297b')
p=D/'production/state.json'
state=read(p)
pr=D/'previews/zh455ep01/preview.json'
current=read(pr)
result=read(B/'result.json')
run=result['run']
report=result['report']
def ref(path):return dict(path=path.relative_to(R).as_posix(),sha256=sha(path))
assert sha(R/current['video'])==current['video_sha256']==run['target']['version']==read(B/'edit_check.json')['video']==read(B/'player/results.json')['checks'][0]['video_sha256']
assert read(B/'response.json')['verdict']=='pass' and report['gate']=='inconclusive'
assert sha(B/'visual.md')==sha(R/'.audit/adhoc_agents/2026-12-13/elephant297/spawns/visual297b/output.md')
assert state['episodes'][0]['video']['sha256']==read(D/'_internal/eval_cases/no_material_labels_v1/case.json')['source_video_sha256']
assert state['editing_approval']['locked']==False
assert not (B/'prior_state.json').exists()
shutil.copyfile(p,B/'prior_state.json')
evidence=dict(followup=297,scope='第1集单集预览；未改第2集或连看版，未作人工剪辑批准。',gate=report['gate'],run_id=run['id'],previous_runs=[read(W/'baseline.json')['id'],read(W/'run.json')['id']],material_review=ref(B/'review.md'),visual_review=ref(B/'visual.md'),checks=ref(B/'edit_check.json'),preview=ref(pr),player=ref(B/'player/results.json'),result=ref(B/'result.json'),prior_state=ref(B/'prior_state.json'),layers=ref(B/'layers.json'),captions=ref(B/'captions.ass'),video=ref(R/current['video']),legacy_validation='edu_review validate 按旧文件布局报缺13段配音和时间轴。已按audio/preview/v2/timeline.json及lines/takes.json核对13条，证据见checks。未重新转写或听审。')
save(B/'candidate.json',evidence)
state['episodes'][0].update(status='candidate',video=evidence['video'],preview_revision=ref(B/'candidate.json'))
state['updated_at']=datetime.now(timezone.utc).isoformat()
state['final_review']['scope']='eval455-r1 两集连看原母版。第1集修订版专项复核另见 episodes[0].preview_revision。'
state['next_action']='第1集已更新至 eval297-r2 单集预览，正文提示与手机画面独立复核完成，自动语义结论无法判定。两集连看版未合入本次修改。尚未人工剪辑批准、锁片或发布。'
save(p,state)
