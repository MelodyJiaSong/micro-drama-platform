import json,hashlib,os
from pathlib import Path
w=Path(__file__).parent.relative_to(Path.cwd());o=w.parent;e=w.parents[2]
art=e.parents[1]/'2_世界观人设'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,d):path.write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
j=json.loads((e/'previews/ep04_arc_v8/audio_preview.json').read_text('utf8'))
v=w/'promise09.mp4'
data=dict(version=3,part='ep04',lang='zh',title='第 4 集 · 既不回头',tagline='仙剑奇侠传 · 有声分镜试剪 09 · 9 场 52 镜 · 未锁片',duration=j['duration'],sha256=sha(v),video=v.as_posix(),editVersion=sha(v)[:12],chapters=j['chapters'],items=[],notes=[dict(title='审看版 09',items=['承接上集水月宫相识。沿用 v8 混音，人物原声与预览配音有音色差异。','分镜画面仅供审看。提示词和参考待核定，未提交拍摄。'])])
for c in data['chapters']:c['title']=c['title'].replace('G0','S')
for i in j['items']:
 a={k:i[k] for k in ['chapter','shot','title','detail','image','subtitle','t','end']}
 a.update(key=i['chapter']+'_'+i['shot'],referenceUse='preview-only')
 data['items'].append(a)
