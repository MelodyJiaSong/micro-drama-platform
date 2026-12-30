from base115 import *
from tools.preview_handoff import check
from copy import deepcopy
A=out/'audio_preview.json';V=out/'preview.json'
a=read(A);p=read(V);base=read(H/'spatial.json');site=read(H/'web.json')
print(check(p),flush=True)
assert sha(V)==read(H/'release.json')['sha']
assert p['editVersion']==a['editVersion']=='1270c1c15458' and p['duration']==209
assert p['seedance']['groups']==a['seedance']['groups']
assert sha(p['video'])==site['sha']==p['sha256'] and not site['errors'] and not read(H/'played.json')['missed'] and not read(H/'cue.json')['errors']
assert sha(a['audio'])==a['sha256']==read(H/'sound.json')['sha']
assert not list(T.glob('*/sent.json')) and not list(W.glob('*/sent.json'))
assert sha(F)==sha(T/'prepared.json')
for file in ['production_checklist.json','production_checklist.md']:
 if not (W/file).exists():shutil.copyfile(D/file,W/file)
for n,source in [('second','draft'),('staging','spatial')]:
 v=read(H/(n+'.json'));ev=Path(v['evidence']);d=read(ev)
 assert v['thread'] and v['conclusion'].startswith('通过') and sha(ev)==v['source'] and d['plan']==sha(H/(source+'.json'))
 assert all(sha(q)==h for q,h in d['refs'].items())
h=read(I/'listen.json');sheet=Path(h['source']);au=Path(read(sheet)['audio'])
assert h['approved'] and sha(sheet)==h['sheet'] and sha(au)==h['audio']
params=next(z for z in read(W/'models.json')['models']if z['id']=='jimeng_video' and z['available'])['parameters']
model='seedance2.5'
assert '720p' in params['resolution']['by_model'][model] and '16:9' in params['ratio']['enum']
groups=deepcopy(p['seedance']['groups'])
assert len(set(g['id'] for g in groups))==len(groups)==35 and len(p['items'])==95
assert [x['item'] for g in groups for x in g['shots']]==list(range(1,96))
review_hashes={sha(x['image'])for data in (p,read(atlas/'preview.json')) for x in data['items']}
voices=[];pending=read(H/'sound.json')['pending']
for g,b in zip(groups,base['groups'],strict=True):
 k=g['id'];dst=W/k;(dst/'upload').mkdir(exist_ok=True,parents=True)
 t=joined(g);assert t==rd(g['promptPath'])==joined(b) and 4<=g['seconds']<=30
 assert not any(z in t for z in ['船','舟','沐浴','雷咒','赵灵儿','水月宫','待配音'])
 assert sum(f['kind']=='image' for f in g['inputs'])<=9 and '无配乐'in t
 for f,raw in zip(g['inputs'],b['inputs'],strict=True):
  u=Path(f['path']);q=dst/'upload'/u.name
  if not q.exists():shutil.copyfile(u,q)
  assert f['sha256']==sha(q)==sha(u)==sha(raw['path']) and sha(q)not in review_hashes
  assert [k,f['tag'],200,sha(q)] in site['inputs']
  assert f['tag']in t and f['kind']in ('image','audio')
  if f['kind']=='audio':
   assert sha(q)==read(I/'breeze45/performance/ref.json')['sha']
   voices.append(k)
  f.update(source=rel(u),path=rel(q))
 path=dst/'prompt.txt';path.write_bytes(t.encode());assert g['promptSha256']==sha(path)
 g.update(promptPath=rel(path));save(dst/'manifest.json',g)
assert len(site['inputs'])==292 and len(voices)==5 and voices[-1]=='S38-G01'
for line in pending:assert sum(line['text'].split('〕')[-1] in g['suffix']for g in groups if g['id'] in voices[:-1])==1,line
save(W/'plan.json',dict(groups=groups,model=model,resolution='720p',ratio='16:9',review=rel(V),reviewHash=sha(V),cut=p['sha256'],audioPreviewHash=sha(A),items=p['items'],cues=p['cues'],spatialPlan=p['spatialPlan'],newSpeech=voices[:-1]))
print('ready',len(groups),sum(g['seconds']for g in groups),voices,flush=True)
