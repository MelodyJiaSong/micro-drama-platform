import json,hashlib,copy
from pathlib import Path
from apps.api.container import Container
W=Path(__file__).resolve().parent
R=Path.cwd()
D=W.parents[1]
video=D/'renders/exports/eval297_r2/elephant.zh.s1.34s.mp4'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(R).as_posix()
c=Container()
c.repo_root_path.override(R)
cmd=c.eval_suite_command()
query=c.eval_suite_query()
if __name__=='__main__':
    assert not (W/'run.json').exists()
    original=query.run('50403589363948af89422893036abb18').payload
    save(W/'baseline.json',original['report'])
    ws=query.workspace().payload['workspace']
    ds=copy.deepcopy(next(x for x in ws['datasets'] if x['id']=='no_material_labels_v1'))
    target=copy.deepcopy(next(x for x in ws['targets'] if x['id']=='material-artifact-bf7cab097395'))
    h=sha(video)
    assert h==load(W/'review/coverage.json')['video']
    ds.update(id='material-zh455ep01-'+h[:12],name='石片与骨痕 · 正文素材提示复验',description='沿用 no_material_labels_v1 规则，单独绑定修订后第1集。')
    case=ds['cases'][0]
    inp=json.loads(case['input'])
    inp.update(video=rel(video),sha256=h)
    case['input']=json.dumps(inp,ensure_ascii=False,sort_keys=True)
    target.update(id='material-artifact-'+h[:12],version=h,name='石片与骨痕 · 第1集修订版',notes='成品独立验收。检查全部文字层、解码分组和动态区。语义意见与自动判定分列。',tools=['ffprobe','OpenCV','view_image'])
    target['parameters'].update(source_video_sha256=h,sampling='816帧逐帧比对，43组图文状态，144帧动态区域，完整文字层。')
    save(W/'task.json',dict(**inp,rubric=target['prompt'],fps=24,frames=816))
    if not any(x['id']==ds['id'] for x in ws['datasets']):
        ws['datasets'].append(ds)
        ws['targets'].append(target)
        ws=cmd.save(ws)
    run=cmd.create('石片与骨痕｜第1集修订版 · 正文素材性质提示',ds['id'],target['id'],'regression',1,1,ws['revision'],'acceptance')
    save(W/'run.json',run)
    print(run['id'])
