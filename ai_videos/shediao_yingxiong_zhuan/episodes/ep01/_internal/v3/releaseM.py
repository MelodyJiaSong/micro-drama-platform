"""只在原片、整条白模、成对载体及每个镜组原件均通过绑定时更新可见预览。"""
from compactN import *
from copy import deepcopy
import os
def link(k):return '/episode-preview?path='+rel(title(k))
def ready(k):
 trace=get(V/'qc'/(k+'-pair-full.json'))
 picture=fp(k);geometry=gray(k);mux=pair(k)
 for desc,src in zip(trace['sources']+[trace['result']],[picture,geometry,mux],strict=True):
  assert src.is_file() and desc['sha256']==sha(src) and desc['frames']==total and desc['fps']==24 and desc['file']==rel(src)
 assert trace['sources'][0]['sha256']==get(V/'qc'/('board-E-reel.json'if k=='board' else k+'-reel.json'))['record']['sha256']
 return trace
def make(keys):
 groups=get(V/'inputsM.json');selection=get(V/'selection.json')
 assert len(selection)==len(groups)==len(tl)==215
 checks={k:ready(k)for k in keys}
 small={'board':'215 张独立 Codex 剧照，逐镜切换。','python':'Python 逐帧绘制三维几何、运动与纸上明暗。','film':'Blender 场景逐帧渲染。有体积和透视，面部、手指与布料仍属动画预演。'}
 badge={'board':'故事板','python':'水墨动画','film':'三维动画'}
 previous=get(P/'blocking_v2/preview.json')
 nav=[dict(label=labels[k],href=link(k))for k in keys]+[dict(label='白模',href=link(keys[0])+'&view=geometry'),dict(label='上一版',href='/episode-preview?path='+rel(P/'board_v2'))]
 chapters=[];items=[];read=set()
 for q,r,g in zip(tl,selection,groups,strict=True):
  assert q['key']==r['key'] and q['sid']==r['sid'] and q['n']==g['shots'][0]['item']
  assert q['key'] in g['title']
  if q['id']=='st1':chapters.append(dict(id=q['scene'],title=q['scene'].upper()+' · '+q['heading'],t=q['frame']/24))
  assert sha(R/r['source'])==r['sha256']
  assert sha(R/g['promptPath'])==g['promptSha256']
  for a in g['inputs']:
   if a['path']not in read:
    assert sha(R/a['path'])==a['sha256'];read.add(a['path'])
  info=q['location']
  items.append(dict(chapter=q['scene'],shot=q['id'],key=q['key'],t=q['frame']/24,end=(q['frame']+q['frames'])/24,title=q['scene'].upper()+' · '+q['id']+'　'+q['title'],detail=directions[q['sid']],note=info,subtitle=q['text'],badge='审看',flag='pending',image=r['source'],referenceUse='review-only'))
 assert len(chapters)==31 and len({a['id']for a in chapters})==31 and all(p['end']==q['t']for p,q in zip(items,items[1:]))
 for k in keys:
  draft=deepcopy(previous);receipt=checks[k]
  path=fp(k);h=receipt['sources'][0]['sha256']
  notes=[dict(title='本次审看',items=[small[k],'风雪惊变 · 31 场 215 镜。开场看两家怎样结识张十五，雪夜看丘处机为何改口，岔路看三人如何错过。','配乐、现场素材剪辑和字幕已合入。角色配音缺失。请先按正常速度审看。','19 处三维布景各自保留可编辑动画、广角图、逐镜空景及白模。白模用来检查机位和走位。故事板与三维按镜号同步，人物、衣纹和布景细节仍有差异。','夜间守床、客店铺草和递包袱已重排。检查近身动作时请留意手指、视线和衣物穿插。','拟用参考均为本地文件。没有提交 Seedance，尚未锁片。'])]
  draft.update(version='v3N',eyebrow=labels[k]+'　/　第一集 · 三剪 · 审看中',tagline='12 分 31 秒　'+small[k]+' 配乐、音效和字幕版，尚缺配音。',duration=duration,video=rel(path),sha256=h,chapters=chapters,navigation=nav,downloads=[dict(label='本版审看片',file=path.name),dict(label='无声白模',file=gray(k).name)],notes=notes,items=[row|dict(badge=badge[k])for row in items],pairedPreview=dict(path=rel(pair(k)),sha256=receipt['result']['sha256'],cutSha256=h))
  draft['seedance'].update(cutSha256=h,groups=groups)
  document=path.with_name('preview.json')
  temp=path.with_name('.preview.writing')
  packet=json.dumps(draft,ensure_ascii=False,separators=(',',':')).encode('utf8')
  if len(packet)>1048576:raise ValueError(('索引超出页面容量',len(packet)))
  temp.write_bytes(packet)
  assert get(temp)==draft
  os.replace(temp,document)
  print(k,sha(document),len(items),len(read),flush=True)
if __name__=='__main__':make(sys.argv[1:]or ['board'])
