"""Index the selected actors and bind the current materials. No approvals and no submissions."""
from verify import *
def register():
    report=read(CHECK/'verification.json')
    state=choices/'status.json'
    prev=joint/'before-review.json'
    if not prev.exists():
        base=read(state)
        assert base['status']=='new_user_scope_voiced_tests_only' and base['can_generate']==False
        ensure_file(prev,state,{})
    prior=read(prev)
    assert read(state)['status'] in ('new_user_scope_voiced_tests_only','two_scene_review')
    log=(EP/'_internal/request_log.md').read_text('utf8')
    results={}
    for p in (V/'_internal').glob('*.json'):
        record=read(p)
        job=record.get('job_id')
        if not job or '-request' in p.stem:continue
        values=set(int(i) for r in log.split('## ') if job in r for i in re.findall('"credits": *(\\d+)',r))
        assert len(values)==1,p
        results[p.stem]=dict(credits=values.pop(),used=any(s.get('take')==p.stem for s in S))
    total=sum(row['credits'] for row in results.values())
    save(CHECK/'reported.json',dict(voice_takes=results,voice_reported=total,
      voice_used=sum(row['credits'] for row in results.values() if row['used']),actor_reported=sum(v['reported_credits'] for v in report['actors'].values()),
      scope='按明确成功回执去重。未计无明确结果的请求、图片、转写、以前试片与其他服务费用。不是账户对账单。'))
    print('Voice',len(results),'reported',total)
    status=dict(status='two_scene_review',updated_at=NOW(),approved_actors=['X28','S33'],current_instruction=selection['user'],
       scope='仅两条单人原声试镜及两场静帧有声试剪。旧无声任务已停。两场未听审，正片未授权。',
       current_plan=rel(joint/'selection.json'),archive=rel(prev),review_url='http://127.0.0.1:8766'+HREF,
       dialogue_review_url='http://127.0.0.1:8766'+DRY,review_sources={rel(p):sha(p) for p in [P/'audio_preview.json',P/'mix.m4a',EP/'storyboard/storyboard.json',EP/'audio_preview.json',V/'preview.m4a']},
       no_automatic_retry=True,can_generate=False,**report['actors'])
    save(state,status)
    save(joint/'result.json',status)
    print('status',status['status'])
def bind():
    binder=ProductionChecklist()
    current=binder.load(D)
    assert all(v['status']=='pending' for v in current['items'].values())
    materials={D/'README.md',D/'workflow.json',EP/'story.json',EP/'filming.json',EP/'木头剑.md',EP/'storyboard/storyboard.json',EP/'audio_preview.json',EP/'_internal/source_map.json',EP/'audio/_internal/x28_s33_v2.json',V/'timeline.json',V/'preview.m4a',P/'audio_preview.json',P/'dialogue.vtt',HERE/'cut.json',HERE/'audio.json',HERE/'frames.json',HERE/'captions.json',CHECK/'alignment.json',joint/'selection.json',CAP/'index.json'}
    for sc in ['s1','s2']:
        folder0=EP/'scenes'/sc
        materials.update([folder0/'decisions.md',folder0/'board/scene_board.json'])
    for k in ['G001','G002']:
        materials.add(CAP/k/'continuity.json')
        materials.update((CAP/k).glob('r*/manifest.json'))
    materials.update(REPO/t['path'] for t in doc['tracks'])
    materials.update(REPO/x['path'] for x in preview['images'])
    materials.update(REPO/s['wav'] for s in S if s.get('wav'))
    materials.update(REPO/f['original'] for s in preview['items'] for f in s['frames'])
    materials.update(pmp(primary(s)) for s in S)
    for k,v in ACT.items():
        folder0=CHAR/k
        block=folder0/v
        materials.update([folder0/(k+'.md'),folder0/(k+'.png'),block/(v+'.md'),block/(v+'_turntable.mp4'),block/'_internal/turn/frames.json',block/'_internal/turn/ref.wav'])
        materials.update((folder0/'views').glob('*.png'))
        materials.update((folder0/'views').glob('*.mp3'))
    assert all(p.is_file() and p.is_relative_to(D) for p in materials)
    binder.bind(D,sorted(rel(p) for p in materials))
    bound=binder.load(D)
    binder.current(D,bound)
    assert len(bound['items'])==9 and all(v['status']=='pending' for v in bound['items'].values())
    print('Bound',len(bound['inputs']),'review files. 9 pending, no approvals.')
if __name__=='__main__':register();bind()
