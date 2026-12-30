"""第一集 · 保留同机位、同一对白窗口和同一白模。按镜头选用已复验的彩色近景。
近景妆发、表情和材质可另行迭代。原空间、画面和显影保留供比较。 
"""
from productionP import cine,ink
from productionP import protect as primary
from pathlib import Path
from functools import lru_cache
import hashlib,sys
V=cine.V
base=V/'portraiture'
selection=base/'select.json'
def picks():
 return cine.get(selection) if selection.exists() else {}
@lru_cache(53)
def info(pl,rev):
 assert rev.isalnum()
 path=base/pl/rev
 manifest=path/'project.json';check=path/'verification.json'
 pr=cine.get(manifest);binding=pr['binding'];quality=cine.get(check)
 root,data=cine.proof(pl,'cinema')
 assert binding['place']==pl and binding['revision']==rev
 assert pr['model']==quality['model']==cine.sha(path/binding['name'])
 assert quality['origin']==cine.sha(manifest)
 assert quality['frames']==data['frames']==binding['duration']
 assert quality['maxCamera']<.0002 and quality['maxLens']<.0002
 assert binding['camera']==quality['camera']==cine.setting(pl)[1]['motion']
 assert binding['parent']==data['scene_binding']['digest']==cine.scene(pl,True)['model']
 assert all(cine.sha(V/k)==h for k,h in binding['maker'].items())
 assert binding['fps']==24
 return path,pr,cine.sha(check)
def identity(q,rev):
 pl=q['place'];sid=q['sid']
 path,project,check=info(pl,rev)
 ref=path/'takes'/sid/'reel.json'
 row=cine.get(ref);meta=row['stamp']
 assert meta['verification']==check and meta['look']==project['model']
 assert meta['spp']==project['binding']['samples']
 assert meta['resolution']==[1920,1080]and meta['fps']==24
 assert meta['renderer']==cine.sha(V/'makeHero.py')
 assert meta['shot']==cine.shot(sid)[1]
 assert len(row['frames'])==q['frames']
 assert meta==cine.get(ref.parent/'opening.json')
 source=path/project['binding']['name']
 identity=dict(model=meta['look'],modelFile=cine.rel(source),reel=cine.sha(ref),origin=cine.sha(path/'project.json'),check=check,revision=rev,renderer=meta['renderer'],art=project['binding']['maker'],samples=meta['spp'])
 return identity,ref.parent,row
def prep(items=None):
 primary(cine)
 init=cine.stamps
 original=cine.sequence
 select=items if items!=None else picks()
 def stamps(q):
  folder,root,stamp,ref,report=init(q)
  sid=q['sid'];pl=q['place']
  if sid in select:
   rev=select[sid]['revision']
   record,fp,row=identity(q,rev)
   assert record==select[sid],(sid,'近景版本与选片记录不一致')
   folder=cine.folder/'portraiture'/rev/folder.name
   folder.mkdir(exist_ok=True,parents=True)
   assert report['model']==info(pl,rev)[1]['binding']['parent']
   report['spatial_model']=report['model']
   report['model']=record['model']
   report['portrait']=record
   report['conform']=cine.sha(Path(__file__))
  return folder,root,stamp,ref,report
 def sequence(q,kind):
  sid=q['sid']
  if kind!='cinema' or sid not in select:
   yield from original(q,kind)
   return
  record,fp,row=identity(q,select[sid]['revision'])
  assert record==select[sid]
  cp=row['stamp']['shot']
  for f,h in zip(range(cp['start'],cp['end']+1),row['frames'],strict=True):
   p=fp/(f'{f:04d}.jpg')
   assert cine.sha(p)==h,p
   yield p
 cine.stamps=stamps;cine.sequence=sequence
 return select
def protect(mod):
 if mod is cine:prep()
 else:primary(mod)
def assemble():
 selected=prep();refs=[]
 assert set(selected)<={q['sid']for q in cine.tl}
 for q in cine.tl:
  r=cine.verify_sources(q)
  if q['sid']in selected:
   m=selected[q['sid']]
   assert r['binding']['portrait']==m
  else:assert 'portrait'not in r['binding']
  refs.append(r)
 assert len(refs)==215
 groups={pl:cine.proof(pl,'cinema')[1]for pl in cine.get(V/'places.json')}
 models={}
 for pl,origin in groups.items():
  shots=[q for q in cine.tl if q['place']==pl]
  assert sum(q['frames']for q in shots)==origin['frames']
  models[pl]=dict(parent=origin['scene_binding']['digest'],default=[],take={})
  for q in shots:
   t=q['sid']
   if t not in selected:models[pl]['default'].append(t)
   else:models[pl]['take'].setdefault(selected[t]['modelFile'],[]).append(t)
 out=cine.fp('film');out.parent.mkdir(exist_ok=True,parents=True);score=cine.deliver_audio()
 reel=cine.conform(refs,out,score,whole=True)
 summaries=[dict(**r['binding'],**{k:r[k]for k in ('source','last','hashes','unique')})for r in refs]
 cine.dump(V/'qc/film-reel.json',dict(record=reel,renderer=groups,mount=models,score=cine.sha(score),ass=cine.sha(V/'dialogue.ass'),selection=cine.sha(selection),shots=summaries,photography=cine.standard()))
 graypath=cine.gray('film');cine.clone(cine.gray(),graypath)
 w=cine.check(graypath,cine.total,False);assert w['sha256']==cine.get(V/'clipsM/reel.json')['sha256']
 double=cine.conform(refs,cine.pair('film'),score,kind='stack',whole=True)
 cine.dump(V/'qc/film-pair-full.json',dict(sources=[reel,w],result=double,mode='grade with synchronized white set, checked lens and frame selection',mount=models))
def filtershots(args):
 for key in args:
  shots=[q for q in cine.tl if key in (q['place'],q['sid'],'all')]
  assert shots,key
  yield from shots
def process(op,*args):
 if op=='assemble':assert not args;assemble();return
 if op in ('print','select'):
  rev,*targets=args;selected=picks()
  shots=list(filtershots(targets));assert shots
  for q in shots:selected[q['sid']]=identity(q,rev)[0]
  prep(selected)
  for q in shots:
   if op=='print':cine.process(q)
   else:cine.verify_sources(q)
  if op=='select':
   tmp=selection.with_suffix('.checking')
   cine.dump(tmp,selected)
   assert cine.get(tmp)==selected
   tmp.replace(selection)
   print('选用',len(selected),[q['sid']for q in shots],flush=True)
  return
 assert op in ('write','verify')
 prep()
 for q in filtershots(args):
  if op=='write':cine.process(q)
  else:print(q['sid'],cine.verify_sources(q)['unique'],flush=True)
if __name__=='__main__':process(*sys.argv[1:])
