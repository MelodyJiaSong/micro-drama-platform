from sluice_ready import *
from functools import lru_cache
from tools import reference_use
bd=read(delta/'board.json')
boardmap={(s['id'],j['id']):j for s in bd['scenes']for j in s['shots']}
title='S1 · 木头剑 · 石林追影'
reel=ep/'previews/abyss_review_s1'
storage=reel/'_internal/references';storage.mkdir(parents=True,exist_ok=True)
mapping={n:n.replace('storm_','abyss_')for n in ['storm_review_s1','storm_review_s1_s6','storm_photo_review']}
policy=read(reg)
def freeze(f):
 digest=sha(f);assert digest not in policy['review']
 target=storage/(digest[:20]+f.suffix)
 if not target.exists():shutil.copy2(f,target)
 assert sha(target)==digest
 return rel(target)
def stampf(f):return dict(path=rel(f),mtime=f.stat().st_mtime_ns//1000000)
def name(r):return r['key'].split('_',1)[-1]
def current(k,kind):
 p=pack(k);m=read(p/'manifest.json')
 assert not reference_use.inspect_pack(root,ep,p,m),k
 rows=[]
 for r in m['refs']:
  if r['kind']!='image':continue
  f=p/r['upload']
  assert sha(root/r['src'])==r['sha256'] and sha(f)==policy['assets'][r['src']]['upload']
  rows.append(dict(**stampf(f),tag=r['tag'],name=name(r),role=r['role']))
 return dict(key=k,kind=kind,images=rows)
@lru_cache(None)
def former(n):
 lx=work/('' if n=='g8' else 'rain')/'ledger'/('ep1_s1_'+n+'.json')
 v=read(lx);src=root/v['path'];m=read(src.parent/'generation.json')
 assert sha(src)==v['sha'] and v['sid']==m['submit_id']
 saved=[]
 for r in m['refs']:
  if r['kind']!='image':continue
  f=root/r['src'];h=r['sha256'];assert sha(f)==h
  loc=delta/'reused'/h[:12]
  (loc/'upload').mkdir(exist_ok=True,parents=True)
  if not (loc/f.name).exists():shutil.copy2(f,loc/f.name)
  candidate=loc/shot_pack.upload_copy(loc,dict(file=f.name,kind='image',tag=r['tag']))
  assert sha(candidate)==policy['assets'][r['src']]['upload']
  saved.append(dict(tag=r['tag'],role=r['role'],name=name(r),path=freeze(candidate)))
 return dict(key='past_'+n,kind='reuse',label='沿用旧条',images=saved)
def compile_packs():
 index={}
 for (sc,k),j in boardmap.items():
  if sc!='s1':continue
  if not j.get('generationPacks'):continue
  j['generationPacks']=[current(p['key'],p['kind'])for p in j['generationPacks']]
  pages=copy.deepcopy(j['generationPacks'])
  for p in pages:
   for r in p['images']:
    r.pop('mtime',None);r['path']=freeze(root/r['path'])
   token=p['key'].split('_')[-1]
   if token in ['st25','st24','st19']:p['label']='本轮补镜'
   elif p['kind']=='cover':p['label']='补镜备选'
   elif token in ['g2','g3','g8']:p['label']='本轮主镜'
   elif token=='g4':p['label']='当前主镜包'
   else:p['label']='沿用主镜'
  group=pages[0]['key'].split('_')[-1]
  if group in ['g2','g4']or k=='st22':
   pages.append(former(group))
  if k=='st6':pages.insert(1,dict(current('ep1_s1_st19','cover'),label='插销特写'))
  if k=='st21':pages.insert(1,dict(current('ep1_s1_st19','cover'),label='落锁特写'))
  for p in pages:
   for r in p['images']:
    if 'mtime'in r:r.pop('mtime');r['path']=freeze(root/r['path'])
  index[k]=pages
 save(delta/'pages.json',index);compact(delta/'board_packs.json',bd)
 print('frozen',len(index),len(list(storage.glob('*'))))
if __name__=='__main__':compile_packs()

