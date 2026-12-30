"""第一集 · 同步放映。每次选片验证前后帧、相机、表演、声音、光学辅助层和画稿。
所有试算与已交付的故事板及工作底片分开。白模按同一空间场记同步，不替代着色帧。
"""
import sys,os,hashlib,types,shutil
from functools import lru_cache
from pathlib import Path
from productionJL import cine,ink,identity,info
from glassK import raster,dest,details
V=cine.V;get=cine.get;sha=cine.sha;dump=cine.dump
rel=cine.rel;tl=cine.tl;P=cine.P
f0=cine.folder;f1=ink.folder
cart=cine.stamps
oldseq=cine.sequence
def load_pick(m):
 f=V/'drawing'/('mount-'+m+'.json')
 return f,get(f)if f.exists()else{}
@lru_cache(62)
def settings(pl,rev):
 if rev=='base':
  return cine.gbase(pl),cine.setting(pl)[1]
 root=dest(pl,rev)
 sig=get(root/'binding.json');assert sig==details(pl,rev)
 return root,sig
@lru_cache(65)
def drawing(pl,rev):
 src,data=raster(pl,rev)
 parent=V/'drawing'/pl/rev/'impressions'
 stub=parent/'batch.json';r=get(stub)
 assert r['renderer']==sha(V/'nibK.py')and r['resolution']==[1920,1080]and r['ss']==1.5
 assert r['geometry']==data['sha256']and r['performances']==data['model']and r['model']==data['parent']
 assert r['frames']==data['frames'] and r['sequence']==data['sequence']
 assert all(sha(V/'skin'/k/'face.png')==digest for k,digest in r['faces'].items())
 return parent,r,dict(meta=sha(stub),geometry=sha(src/'source.json'),renderer=r['renderer'],faces=r['faces'],subsample=r['ss'])
def identity2(q,mode,rev):
 pl=q['place'];sid=q['sid']
 if rev!='base':folder,obj,test=info(pl,rev)
 root,batch=cine.proof(pl,'cinema')
 source=batch['scene_binding']
 name=root/source['file']
 model=source['digest']
 if rev!='base':
  assert model==obj['binding']['parent']
  name=folder/obj['binding']['name']
  model=obj['model']
 assert sha(name)==model
 if mode=='python':
  folder,meta,d=drawing(pl,rev)
  assert meta['performances']==model
 elif rev!='base':
  d,folder,row=identity(q,rev)
  assert d['model']==model
 else:
  folder=root;d=dict(shot=sid,raw=sha(root/'batch.json'))
 return folder,dict(digest=model,version=rev,source=rel(name),material=d)
def source_files(q,mode,rev):
 p,bind=identity2(q,mode,rev)
 if mode=='film'and rev=='base':
  yield from oldseq(q,'cinema');return
 _,cp=cine.shot(q['sid'])
 marks=get(p/'reel.json')['frames'] if mode=='film'else None
 for j,i in enumerate(range(cp['start'],cp['end']+1)):
  path=p/f'{i:04d}.jpg'
  assert path.exists()and path.stat().st_size>=18000,path
  if marks is not None:assert sha(path)==marks[j]
  yield path
def mount(q,mode,rev):
 _,root,prior,ref,result=cart(q)
 pl=q['place'];sid=q['sid']
 cp=cine.shot(sid)[1]
 staging,h=identity2(q,mode,rev)
 sf,g=settings(pl,rev)
 assert g['master']==h['digest']
 plate=sf/(sid+'.json')
 stamp=get(plate)
 assert stamp['start']==cp['start']and stamp['end']==cp['end']and len(stamp['frames'])==q['frames']
 if rev!='base':assert stamp['source']==sha(sf/'binding.json')
 result.update({'stage':result['model'],'model':h['digest'],'performances':h,'geometry':g['motion'],'lenses':g['program'],'slate':sha(plate),'setup':(cine if mode=='film'else ink).standard(),'channel':mode,'integration':sha(Path(__file__))})
 folder=(f0 if mode=='film'else f1)/'final'/rev/f"{q['n']:03d}_{sid}"
 folder.mkdir(parents=True,exist_ok=True)
 return folder,root,stamp,ref,result
def using(q,mode,rev):
 mod=cine if mode=='film'else ink
 def bind(q):return mount(q,mode,rev)
 def sequence(q,kind):return source_files(q,mode,rev)
 def path(pl):return settings(pl,rev)[0]
 def local(fn):
  glob=dict(fn.__globals__,stamps=bind,sequence=sequence,gbase=path)
  return types.FunctionType(fn.__code__,glob,fn.__name__,fn.__defaults__,fn.__closure__)
 return local(mod.process),local(mod.verify_sources)
def filterset(names):
 checked=set()
 for key in names:
  rows=[q for q in tl if key in ('all',q['sid'],q['place'])]
  assert rows,key
  for q in rows:
   if q['sid']in checked:continue
   checked.add(q['sid']);yield q
def record(mode,have):
 assert set(have)<={q['sid']for q in tl}
 file,old=load_pick(mode);tmp=file.with_suffix('.checking')
 dump(tmp,have);assert get(tmp)==have
 tmp.replace(file)
def verify(mode,q,version,rehash):
 _,look=using(q,mode,version)
 item=look(q,rehash=rehash)
 for k in ('grade','stack'):
  p=cine.R/item[k]['file']
  assert p.stat().st_size>10000 and sha(p)==item[k]['sha256']
 return item
def program(mode,op,*args):
 assert op in ('write','select','verify','check','assemble')and mode in ('film','python')
 path,selected=load_pick(mode)
 if op=='assemble':
  assert not args
  return assemble(mode,selected)
 if op=='check':
  for q in filterset(args or ['all']):
   sid=q['sid']
   if sid not in selected:print('尚未选择',sid);continue
   seen=verify(mode,q,selected[sid]['revision'],True)
   assert seen['grade']['sha256']==selected[sid]['grade']
   print('核实',sid,seen['unique'],flush=True)
  return
 revision,*keys=args
 assert keys and revision.isalnum()
 for q in filterset(keys):
  sid=q['sid'];stage,check=using(q,mode,revision)
  if op=='write':stage(q)
  else:
   obj=verify(mode,q,revision,True)
   print(sid,obj['unique'],revision,flush=True)
   if op=='select':selected[sid]=dict(revision=revision,grade=obj['grade']['sha256'],stack=obj['stack']['sha256'],model=obj['binding']['model'])
 if op=='select':record(mode,selected);print('选用',mode,len(selected),flush=True)
def assemble(mode,picks):
 assert set(picks)=={q['sid']for q in tl}
 mod=cine if mode=='film'else ink
 records=[];traces={}
 for q in tl:
  sid=q['sid'];row=picks[sid]
  rev=row['revision']
  r=verify(mode,q,rev,True)
  assert r['binding']['model']==row['model']
  assert r['grade']['sha256']==row['grade']and r['stack']['sha256']==row['stack']
  records.append(r)
  a=traces.setdefault(q['place']+'@'+rev,dict(model=row['model'],shots=[]))
  a['shots'].append(sid)
 assert len(records)==215
 out=V/'drawing'/'screen'/mode;out.mkdir(parents=True,exist_ok=True)
 score=cine.deliver_audio()
 page=mod.conform(records,out/(mode+'.mp4'),score,whole=True)
 clips=[dict(**r['binding'],**{k:r[k]for k in ('source','last','hashes','unique')})for r in records]
 dump(out/'reel.json',dict(record=page,renderer=traces,score=sha(score),ass=sha(V/'dialogueJ.ass'),shots=clips,photography=mod.standard(),selection=sha(load_pick(mode)[0])))
 graypath=out/'white.mp4';mod.clone(mod.fullWhite(),graypath)
 gray=mod.check(graypath,mod.total,False);assert gray['sha256']==get(V/'clipsM/reel.json')['sha256']
 pair=mod.conform(records,out/'pair.mp4',score,kind='stack',whole=True)
 dump(out/'pair-full.json',dict(sources=[page,gray],result=pair,mode='space reference from camera-matched blocking, final shot at left and original white spatial staging at right',mount=traces))
 print('待复核',rel(out),mode,pair['sha256'],flush=True)
if __name__=='__main__':program(*sys.argv[1:])
