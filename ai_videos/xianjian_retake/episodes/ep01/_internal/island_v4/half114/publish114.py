from common114 import *
from copy import deepcopy
from movie114 import film
from concurrent.futures import ThreadPoolExecutor
def park(source,dest):
 dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():shutil.copyfile(source,dest)
 assert sha(source)==sha(dest)
 return rel(dest)
rev=read(W/'second.json')
assert rev['conclusion'].startswith('通过') and sha(rev['evidence'])==rev['source'] and read(rev['evidence'])['plan']==sha(W/'draft.json')
old=read(src);d=read(W/'spatial.json');a=read(W/'sound.json')
assert sha(W/'short.m4a')==a['sha'] and d['duration']==a['duration']==209 and sha(src)==d['source']
tag=hashlib.sha256((sha(W/'spatial.json')+sha(W/'sound.json')+sha(W/'publish114.py')).encode()).hexdigest()[:12]
home=out/'_internal'/tag
out.mkdir(exist_ok=True,parents=True);atlas.mkdir(exist_ok=True,parents=True)
sc=d['spatialPlan']
for key in ('overview','source'):
 sc[key]=park(sc[key],home/'maps'/Path(sc[key]).name)
for r in sc['steps']:r['image']=park(r['image'],home/'maps'/Path(r['image']).name)
seed=dict(model=old['seedance']['model'],format=old['seedance']['format'],groups=d['groups'])
for g in seed['groups']:
 folder=home/'seedance'/g['id']
 for f in g['inputs']:f['path']=park(f['path'],folder/'upload'/Path(f['path']).name)
 g['promptPath']=park(g['promptPath'],folder/'prompt.txt')
 assert sha(g['promptPath'])==g['promptSha256'] and joined(g)==rd(g['promptPath'])
cues=sorted(a['cues']+a['pending'],key=lambda x:x['t'])
for z,x in zip(d['order'],d['items'],strict=True):
 x['image']=park(x['image'],home/'images'/Path(x['image']).name)
 x['subtitle']=' '.join(v['text'] for v in cues if x['t']<=v['t']<x['end'])
assert len(cues)==11 and all(a0['end']<=b['t'] for a0,b in zip(cues,cues[1:]))
link=lambda f:'/episode-preview?path='+rel(f)
desc='精简故事板 · 3分29秒 · 已有音乐、动作声和'+str(len(a['cues']))+'句对白'+('，另有'+str(len(a['pending']))+'句待配音' if a['pending'] else '')
nav=[dict(label='俯视地图 · 同步精简版',href=link(atlas)),*old['navigation'][1:],dict(label='原版 · 6分58秒',href=link(prev)+'&audio=1')]
notes=[dict(title='精简版的三个转折',items=['认出空莲蓬，才明白走错了水道。接下来的两次落锤直接切换地点。','石像已经塌了，又响了一声。第五尊之后，先看锤柄的裂缝，再听他确认只剩最后一尊。','最后一击后只剩水声。观音、空莲蓬和初次暗下去的四块砖让他想起原路。回踩砖心才接通石路。']),dict(title='审看范围',items=['从林战结束收刀，到桃林里听见水声停步。保留原场镜编号，省略的路段可切到俯视图查看。','人物故事板、俯视图和混音只供审看。资料模式逐组列出准备上传的原件。'])]
if a['pending']:notes[1]['items'].append('带有〔待配音〕的台词尚未收到声音，当前以文字标时。')
song=park(W/'short.m4a',home/'story.m4a')
data=dict(version=3,kind='storyboard',title='第 3 集 · 荷叶水阵 · 只剩最后一尊',tagline=desc,duration=209,audio=song,part='ep03',lang='zh',editVersion=tag,sha256=a['sha'],chapters=d['chapters'],items=d['items'],cues=cues,seedance=seed,navigation=nav,notes=notes,images=[dict(path=sc['overview'],caption='实机路线俯视全图 · 虚线桥只在破阵后出现')],spatialPlan=sc)
maps=deepcopy(data);maps['title']='第 3 集 · 荷叶水阵 · 精简版俯视走位';maps['tagline']='24 段路线按剪辑同步，高亮显示所在区域。'+desc
maps['navigation'][0]=dict(label='切回精简故事板',href=link(out))
coords=read(sc['source'])['steps']
for z,x in zip(d['order'],maps['items'],strict=True):
 n=z['map'];r=sc['steps'][n-1];x['image']=r['image']
 x['title']=x['title'].replace(' · ',f' · 路线{n:02} · ',1)
 x['note']=x['detail']=coords[n-1]['area']+'  ｜  '+x['detail']
save(home/'assembly.json',dict(source=sha(src),draft=sha(W/'draft.json'),order=d['order'],flash=d['flashes'],audio=a,independent=rev,materials=sha(E/'previews/ep03_lotus_game110/_internal/evidence.json')))
for f,doc in [(out,data),(atlas,maps)]:
 alternate=deepcopy(doc)
 alternate['seedance']['cutSha256']=a['sha']
 alternate['title']='第 3 集 · 荷叶水阵 · 逐镜位置图'
 alternate['tagline']='白模位置审看 · '+desc
 for g in alternate['seedance']['groups']:
  for s in g['shots']:
   it=alternate['items'][s['item']-1];it['image']=next(r['path']for r in g['inputs']if r['tag']==s['staging']['view']);it['referenceUse']='model-input'
 save(f/'audio_preview.json',alternate)
 save(home/(f.name+'.json'),doc)
with ThreadPoolExecutor(2)as pool:
 tasks=[pool.submit(film,folder,kind,doc)for folder,kind,doc in [(out,'lotus',data),(atlas,'map',maps)]]
 for task in tasks:task.result()
print(tag)
save(W/'release.json',dict(at=now(),version=tag,preview=rel(out),route=rel(atlas),sha=sha(out/'preview.json'),maps=sha(atlas/'preview.json'),voice=a['pending']))

