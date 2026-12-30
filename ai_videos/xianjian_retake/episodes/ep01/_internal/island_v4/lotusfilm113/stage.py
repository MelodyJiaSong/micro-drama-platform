from common113 import *
from tools.preview_handoff import check
from audience113 import review
from copy import deepcopy
import re
d=read(src);print(check(d),flush=True)
a=read(prev/'audio_preview.json')
assert d['editVersion']==a['editVersion']=='1e2945645f42'
assert a['seedance']['groups']==d['seedance']['groups']
assert d['items']==a['items'] and len(a['items'])==145
assert sha(a['audio'])==read(Q/'postweb.json')['sha']==a['sha256']
assert sha(d['video'])==read(Q/'ep03_lotus112-decode.json')['sha']
assert len(keys)==25 and len(set(keys))==25
assert sha(D/'production_checklist.json')==sha(N/'ready.json')
assert not list(W.glob('*/sent.json'))
for f in ['production_checklist.json','production_checklist.md']:
 if not (W/f).exists():shutil.copyfile(D/f,W/f)
params=next(z for z in read(W/'models.json')['models']if z['id']=='jimeng_video' and z['available'])['parameters']
model='seedance2.5'
assert '720p'in params['resolution']['by_model'][model] and '16:9'in params['ratio']['enum']
groups=deepcopy(d['seedance']['groups'])
review_hashes={sha(s['image']) for data in (d,read(route/'audio_preview.json')) for s in data['items']}
upload_count=0
for g in groups:
 k=g['id'];dst=W/k;(dst/'upload').mkdir(parents=True,exist_ok=True)
 t=joined(g);assert t==rd(g['promptPath']) and 4<=g['seconds']<=30
 assert not re.search('船|舟|抱拳|作揖|拜到底|赵灵儿|水月宫|沐浴|雷咒',t)
 for f in g['inputs']:
  p=Path(f['path']);q=dst/'upload'/p.name
  if not q.exists():shutil.copyfile(p,q)
  assert f['sha256']==sha(q)==sha(p) and sha(q)not in review_hashes
  assert f['tag']in t and f['kind'] in ('image','audio')
  if f['kind']=='audio':assert sha(q)==read(I/'breeze45/performance/ref.json')['sha']
  f.update(source=rel(p),path=rel(q));upload_count+=1
 p=dst/'prompt.txt';p.write_bytes(t.encode())
 assert g['promptSha256']==sha(p)
 g.update(promptPath=rel(p))
 save(dst/'manifest.json',g)
assert upload_count==156
print('prepared',len(groups),sum(g['seconds']for g in groups),upload_count,flush=True)
plan=W/'plan.json'
save(plan,dict(groups=groups,model=model,resolution='720p',ratio='16:9',review=rel(src),reviewHash=sha(src),cut=d['sha256'],audioPreviewHash=sha(prev/'audio_preview.json'),items=d['items'],cues=d['cues'],spatialPlan=d['spatialPlan']))
if 'review'in sys.argv:
 texts='\n'.join(g['id']+' '+g['title']+'\n'+joined(g) for g in groups)
 pack=[Q/'part0.jpg',Q/'part1.jpg',Q/'part2.jpg',Q/'part3.jpg',Q/'maps/atlas.jpg']
 ask='独立冷眼观众兼出片前审稿。仅审以下图文，不调用工具。少年刚击败两只小叶妖和一只大叶妖，正赶去求药救婶婶。六尊石武士已由临行人交代要破坏，观音不计入。前三张和第四张按行从左往右为连续镜头，角落素材号并非次序，图五是全局走位。请通读全段，检查能否看懂人物动机、两类荷叶的发现和绕回、四五台换叶、六尊与踩砖的先后，检查动作、台词自然度、道具和机位、情绪及结尾。电影可能用省略剪辑，不必展现每一步。仅反馈真正影响理解或出片的错误，不虚构规则。答复以通过或退回开头，1-5分，300字内。\n'+texts
 review('cold',plan,ask,pack)
