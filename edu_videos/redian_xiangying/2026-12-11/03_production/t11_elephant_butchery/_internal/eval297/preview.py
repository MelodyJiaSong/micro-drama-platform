from cut import *
source=D/'previews/zh455ep01/preview.json'
fixture=D/'_internal/eval_cases/no_material_labels_v1/preview.json'
preview=read(fixture)
assert sha(source)==sha(fixture) or read(source)['video_sha256']==sha(OUT)
assert sha(OUT)==read(W/'review/coverage.json')['video']
version='eval297-r1'
preview.update(version=version,video=OUT.relative_to(R).as_posix(),video_sha256=sha(OUT),status='candidate',tagline='第1集修订版 · 34 秒 · 7 镜 · 待人工剪辑确认')
preview['notes']=[dict(title='第1集修订范围',items=['保留中文 v2 配音与原字幕时序。第三、第五镜用几何图说明刃缘，形状和大小不代表出土标本。','本集由 AI 配音。第2集与两集连看版仍沿用上个版本。','本页只对应第1集的7个镜头，未锁片、未发布。'])]
timeline=read(O/'timeline.json')['shots'][:7]
for item,s in zip(preview['items'],timeline,strict=True):
    assert item['t']==s['t'] and item['end']==s['end'] and s['shot'] in item['title']
    item['detail']='第1集修订版 · 中文 v2 配音'
if (W/'result.json').exists():
    report=read(W/'result.json')
    assert report['report']['gate']!='invalid'
    preview['notes'].append(dict(title='Eval Suite 专项复验',items=[read(W/'response.json')['summary'],'自动判定只复核报告计数，画面语义仍需依靠独立审查。']))
save(W/'preview.json',preview)
shutil.copyfile(W/'preview.json',source.with_suffix('.tmp'))
source.with_suffix('.tmp').replace(source)
