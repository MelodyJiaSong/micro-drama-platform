from inventory import *
from tools.asset_registry import Registry
from frames import target
def ref(a):return {x:a[x] for x in ('id','version','sha256')}
paths={a['path']:a for a in assets.values()}
owners={a['sha256']:a for a in assets.values() if a['status']=='current'}
def add(p,id,slot,subject,title,category='角色',kind='image',status='current',sources=(),**kw):
 path=p.as_posix();digest=sha(p)
 if path in paths:
  a=paths[path];assert digest==a['sha256'] and a['status']!='retired',path
  if a['status']=='candidate':a['status']=status
  return ref(a)
 if status=='current' and digest in owners:
  a=owners[digest]
  assert a['slot']==slot=='plate' and not a.get('shot'),(path,a['path'])
  return ref(a)
 assert id not in assets,id
 a=dict(id=id,path=path,slot=slot,subject=subject,title=title,kind=kind,status=status,version='1',category=category,sha256=digest,sources=list(sources),**kw)
 assets[id]=paths[path]=a;reg['assets'].append(a)
 if status=='current':owners[digest]=a
 return ref(a)
def publish(p):
 if p['status']!='pending':return
 f=folder(p)
 if not (f/'composition.json').exists():return
 for path,h in read(f/'composition.json').items():assert sha(Path(path))==h
 name=p['character'];cid=p['characterId'];pid=p['id']
 def char(slot,title,path,sources=(),status='source',kind='image'):
  return add(f/path,pid+'_'+slot,slot,cid,name+' · '+title,kind=kind,status=status,sources=sources,variant=p['version'],character=name)
 if not p['voice']:p['voice']=char('voice','声样','voice/sample_s1.wav',status='current',kind='audio')
 if not p['views']:p['views']=char('views','全身三视图','views.png',[p['portrait']])
 for t in ('views','portrait','voice'):
  linkpath(p,t);a=assets[p[t]['id']]
  if t=='voice':a['status']='current'
  elif a['status']=='candidate':a['status']='source'
 src=[p.pop('portrait'),p.pop('views')]
 expressions=char('expressions','开心、悲伤、愤怒','expressions.png',src)
 p.update(status='current',card=char('card','定妆、三视图和三种表情','card.jpg',src+[expressions],'current'))
def main():
 previous=sha(regpath);before=sha(sel)
 for p in packs.values():publish(p)
 mapping={}
 for k,scene in scenes.items():
  if k=='s44':continue
  loc=w/'layouts'/k;rows=read(loc/'projection.json')
  if not all((target(k,r)/'blocking.jpg').exists() for r in rows):continue
  geo=add(loc/'layout.blend',k+'_layout','geometry',k,scene['title']+' · 布景机位','镜头','geometry','source')
  mapping[k]={}
  for row,pick in zip(rows,scene['shots'],strict=True):
   st=row['id'];sid=row['key'];prefix=k+'_'+st;assert st==pick['id']
   source=Path(row['source']);folder=target(k,row)
   origin=add(source,'set_'+sha(source)[:18],'plate','set_'+sha(source)[:18],row['place'],'背景',status='source')
   pl=add(folder/'plate.jpg',prefix+'_plate','plate',prefix,row['place']+' · '+prefix,'背景',sources=[origin,geo])
   cam=add(folder/'overhead.png',prefix+'_overhead','overhead',k,prefix+' 机位俯视图','镜头',sources=[geo],shot=sid)
   block=add(folder/'blocking.jpg',prefix+'_blocking','blocking',k,prefix+' 带景位置图','镜头',sources=[pl,cam],shot=sid)
   mapping[k][st]=[q['id'] for q in (pl,cam,block,geo)]
   pick['references']=[pl,cam,block]+[q for q in pick['references'] if assets[q['id']]['category']=='道具']
 Registry.model_validate(reg)
 print(len(mapping),len(assets),sum(p['status']=='current' for p in packs.values()))
 if 'write' in sys.argv:
  assert previous==sha(regpath) and before==sha(sel)
  save(regpath,reg);save(sel,doc);save(w/'mapping.json',mapping)
if __name__=='__main__':main()
