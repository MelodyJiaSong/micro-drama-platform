"""第一集，按确实可播的文件分次开放，镜头资料、混音和时间线来自同一剪辑。"""
from compactK import *
from masterK import *
from copy import deepcopy
import os
def link(k):return '/episode-preview?path='+rel(title(k))
def ready(k):
 trace=get(qc_pair(k))
 picture=fp(k);geometry=gray(k);mux=pair(k)
 for desc,src in zip(trace['sources']+[trace['result']],[picture,geometry,mux],strict=True):
  assert src.is_file() and desc['sha256']==sha(src) and desc['frames']==total and desc['fps']==24 and desc['file']==rel(src)
 full=get(qc_reel(k))
 assert trace['sources'][0]['sha256']==full['record']['sha256']
 score=deliver_audio();assert full['score']==sha(score)
 assert trace['sources'][1]['sha256']==get(V/'clipsM/reel.json')['sha256']
 assert streamdigest(picture,'a')==streamdigest(mux,'a')==streamdigest(score,'a')
 return trace
def make(keys):
 groups=get(V/'inputsK.json');selection=get(V/'selectionK.json')
 ed=get(V/'cardsK.json');count=len(ed)
 assert len(ed)==len({x['sha256']for x in ed}) and sum(r['length']for r in ed)==total
 assert all(sha(R/x['source'])==x['sha256']and x['size']in ([1672,941],[1671,941])for x in ed)
 assert not get(V/'qc/board-K-pixels.json')['competing']and get(V/'qc/board-K-pixels.json')['source']==sha(fp('board'))
 assert len(selection)==len(groups)==len(cue)==215
 checks={k:ready(k)for k in keys}
 small={'board':str(count)+' 幅高清故事板原画，随对话和动作切换。','python':'Python 逐帧投影三维网格，以纸色、墨线和明暗表现动作。','film':'Blender 逐帧渲染。人物、动作与环境仍有动画质感。'}
 badge={'board':'故事板','python':'水墨动画','film':'三维动画'}
 previous=get(P/'blocking_v2/preview.json')
 nav=[dict(label=labels[k],href=link(k))for k in keys]+[dict(label='白模',href=link(keys[0])+'&view=geometry'),dict(label='配音初剪',href='/episode-preview?path='+rel(P/'board_voiced'))]
 chapters=[];items=[];seen=set();spoken=0
 for q,r,g in zip(cue,selection,groups,strict=True):
  assert q['key']==r['key']and q['sid']==r['sid']and q['n']==g['shots'][0]['item']
  assert q['key']in g['title'] and q['frame']==r['frame']and q['frames']==r['length']
  if q['id']=='st1':chapters.append(dict(id=q['scene'],title=q['scene'].upper()+' · '+q['heading'],t=q['frame']/24))
  path=R/g['promptPath']
  assert sha(path)==g['promptSha256']
  assert path.read_text('utf8')=='\n'.join((g['prefix'],g['shots'][0]['text'],g['suffix']))
  voices=get(path.with_name('reference_sources.json'))['voices']
  assert len(voices)==len(q['cues'])
  for (_,words),voice in zip(q['cues'],voices,strict=True):
   assert '“'+words+'”'in g['shots'][0]['text']
   assert byid[voice['id']]['source']==voice['take']
   spoken+=1
  for a in g['inputs']:
   if a['path']not in seen:
    assert sha(R/a['path'])==a['sha256'];seen.add(a['path'])
  items.append(dict(chapter=q['scene'],shot=q['id'],key=q['key'],t=q['frame']/24,end=(q['frame']+q['frames'])/24,title=q['scene'].upper()+' · '+q['id']+'　'+q['title'],detail=directions[q['sid']],note=q['location'],subtitle=q['text'],badge='审看',flag='pending',image=r['source'],referenceUse='review-only'))
 assert spoken==207 and len(chapters)==len({a['id']for a in chapters})==31 and all(p['end']==q['t']for p,q in zip(items,items[1:]))
 for k in keys:
  draft=deepcopy(previous);receipt=checks[k]
  path=fp(k);h=receipt['sources'][0]['sha256']
  caveats={'board':'原画宽 1671 至 1672 像素，高 941 像素。放入 1920 × 1080 画幅。同一镜的反应和物件插画，跟相应的白模片段共用一个镜号。','film':'人物为程序绑定的三维角色。面部、口型、手指、衣摆与坐骑仍需精修。','python':'程序从网格、相机与表演数据重新绘制，采用水墨画法。细节、阴影和口型与彩色版有差异。'}
  notes=[dict(title='第一集 · 风雪惊变',items=[small[k],caveats[k],'31 场 215 镜。听酒桌上的问答，看是谁引来风雪夜的不速之客，又是谁在岔路上做了选择。','13 个角色的 207 句对白由 SeedAudio 1.5 配音，保留人声的自然语速。所有版本共用同一条精剪混音。','19 套三维布景，逐镜附广角、同机位空景、人物和白模。白模只供对照机位走位，故事板与三维分开创作，细节有差异。','审看不会触发出片。未向 Seedance 上传或提交生成。'])]
  draft.update(version='ep01K',eyebrow='第一集 · 风雪惊变　/　'+labels[k],tagline='12 分 31 秒　'+small[k]+' 试听完整配音，按原速审看。',duration=total/24,video=rel(path),sha256=h,chapters=chapters,navigation=nav,downloads=[dict(label='本版审看片',file=path.name),dict(label='无声白模',file=gray(k).name)],notes=notes,items=[row|dict(badge=badge[k])for row in items],pairedPreview=dict(path=rel(pair(k)),sha256=receipt['result']['sha256'],cutSha256=h))
  draft['seedance'].update(cutSha256=h,groups=groups)
  document=path.with_name('preview.json')
  temp=path.with_name('.preview.writing')
  packet=json.dumps(draft,ensure_ascii=False,separators=(',',':')).encode('utf8')
  if len(packet)>1048576:raise ValueError(('索引超出页面容量',len(packet)))
  temp.write_bytes(packet)
  assert get(temp)==draft
  if document.exists():
   prev=get(document)
   assert prev['version']==draft['version'] and prev['sha256']==h and prev['seedance']==draft['seedance']
   assert {u['href']for u in prev['navigation']}<={u['href']for u in nav}
   if prev!=draft:dump(V/'qc'/(k+'-K-nav-'+sha(document)[:10]+'.json'),prev)
  os.replace(temp,document)
  print(k,sha(document),len(packet),len(items),len(seen),spoken,flush=True)
if __name__=='__main__':make(sys.argv[1:]or ['board'])