from start import *
from libs.common.eval_evidence import BODY_OVERLAY_COUNT_FORMULA
from datetime import datetime,timezone
from apps.api.main import _build_container,create_app,PORT
from fastapi.testclient import TestClient
rid=load(W/'run.json')['id']
raw=W/'response.json'
response=load(raw)
cov=load(W/'review/coverage.json')
assert sha(video)==cov['video']
assert sha(W/'review.md')==sha(R/'.audit/adhoc_agents/2026-12-13/elephant297/spawns/accept297b/output.md')
assert response['verdict'] in ('pass','fail','pending')
result=query.run(rid).payload
run=result['run']
trial=run['trials'][0]
if trial['output'] is None:
    run=cmd.submit(rid,run['revision'],[dict(trial_id=trial['id'],output=raw.read_text(encoding='utf-8-sig'),error='',trace='独立上下文验收。原报告见 '+rel(W/'review.md'),artifacts=[rel(p) for p in (video,raw,W/'review.md',W/'review/coverage.json')],latency_ms=None,cost=None)])
if response['score'] is not None and run['trials'][0]['judgements'][0]['score'] is None:
    run=cmd.review(rid,run['revision'],trial['id'],'material-label-compliance-v1',response['score'],response['summary']+' 详见 '+rel(W/'review.md'),'/root/accept297')
files=dict(video=video,output=raw,review=W/'review.md',task=W/'task.json',coverage=W/'review/coverage.json',layers=W/'layers.json',captions=W/'captions.ass',edit=W/'edit_check.json',verify=W/'check.py')
for p in sorted((W/'review').glob('*.png')):files['frame_'+p.stem]=p
issues=response['issues']
obs=[dict(id=f'o{i}',shots=[item['shot']],statement=item['observed'],viewer_effect=item['viewer_effect'],issue_code=item['issue_code'],source_id='output',pointer=f'/issues/{i}',observer='/root/accept297',observed_at=None) for i,item in enumerate(issues)]
count=len({o['shot'] for o in issues if o['issue_code']=='material_identity_overlay' and o['exception_applicable'] is False})
measurements=[dict(id='confirmed_body_overlay_shots',name='确认的正文违规镜头',value=count,unit='镜头',status='derived',method='独立验收报告按镜头去重',formula=BODY_OVERLAY_COUNT_FORMULA,inputs={},source_ids=['output'],limitations=['只证明报告计数。']),
dict(id='decoded_frames',name='实际解码帧数',value=cov['frames'],unit='帧',status='measured',method='逐帧解码并按图文变化分组',formula='',inputs={},source_ids=['video','coverage','verify'],limitations=['不等于逐帧原尺寸人工审阅。']),
dict(id='full_temporal_coverage',name='逐帧原尺寸观看覆盖率',value=None,unit='fraction',status='not_measured',method='独立验收以状态分组、文字层和动态区进行，非逐帧全尺寸观看。',formula='',inputs={},source_ids=['review'],limitations=['完整解码不等于逐帧人工判定。'])]
data=dict(trial_id=trial['id'],output_source_id='output',capture_mode='at_execution',observations=obs,measurements=measurements,sources=[dict(id=k,path=rel(p),sha256=sha(p)) for k,p in files.items()],notes=['本轮只验收第1集。独立判断和自动判定分列。未复测完整两集制作流程。','独立验收耗时和费用没有精确回执。'])
ev=result['evidence_records'][0] if result['evidence_records'] else cmd.record_evidence(rid,data)
if not result['assessments']:cmd.assess_reviewed_evidence(rid,ev['id'],cmd.reader.diagnostic_rule('acceptance'))
current=query.run(rid).payload
save(W/'result.json',current)
print(current['report']['gate'],current['report']['decisions'],flush=True)
assert current['report']['gate']!='invalid'
container=_build_container(False)
client=TestClient(create_app(container,serve_static=False),base_url=f'http://127.0.0.1:{PORT}')
r=client.get('/api/evals/runs/'+rid)
assert r.status_code==200,r.text[:300]
assert r.json()['report']==current['report']
print('GET verified')

