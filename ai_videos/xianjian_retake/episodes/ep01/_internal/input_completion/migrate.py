from inventory import *
from number_diagrams import numbers
from tools.seedance_schema import Prompt,Uploads,render,require_compiled
import shutil
nav=art/'_internal/review_navigation.json';policy=ep/'_internal/reference_use.json'
idx=sh/'index.json';ser=sh/'series.json'
bak=w/'before_numbering';bak.mkdir(exist_ok=True)
def orig(f):
 b=bak/f.name
 if not b.exists():shutil.copyfile(f,b)
 return read(b)
reg,doc,nv,po,ix,sr=map(orig,[regpath,sel,nav,policy,idx,ser])
assets={a['id']:a for a in reg['assets']}
scenes.clear();scenes.update(doc['scenes'])
aliases={};ren={};cams={};result={}
for old,new,s in numbers():
 sid=new.split('_')[-1]
 aliases[old]=dict(part=s['part'],scene=sid,shots={r['id']:f'st{i}' for i,r in enumerate(s['shots'],1)})
 for i,pick in enumerate(s['shots'],1):
  for ref in pick['references']:
   a=assets[ref['id']];slot=a['slot']
   if slot not in ['plate','overhead','blocking'] or ref['id'] in ren:continue
   key=new+f'_st{i}'
   a.update(id=key+'_'+slot,subject='view_'+key,title=a['title'].split(' · ')[0]+' · '+key)
   if a.get('shot'):a['shot']=sid+f'_st{i}'
   if slot=='overhead' and old!='s44':
    path=w/'numbered'/new/f'st{i}/overhead.png'
    a.update(path=path.as_posix(),sha256=sha(path))
    po['allowed'][a['sha256']]=['layout']
   ren[ref['id']]=a
def fix(r):
 if r['id'] in ren:
  a=ren[r['id']];r.update(id=a['id'],sha256=a['sha256'])
for a in assets.values():
 for r in a.get('sources',[]):fix(r)
for old,new,s in numbers():
 sid=new.split('_')[-1];alias=aliases[old];ids=alias['shots']
 sheet=read(sh/s['sheet']);sheet['id']=sid
 for edition in sheet.get('variants',[sheet]):
  order={r['id']:f'st{i}' for i,r in enumerate(edition['shots'],1)}
  if 'variants' in sheet:alias.setdefault('variants',{})[edition['id']]=order
  for r in edition['shots']:
   r['sourceShot']=r['id'];r['id']=order[r['id']]
   if 'scene' in r:r['scene']=sid
   if r.get('board'):r['board'].update(scene=sid,shot=r['id'])
   for c in r.get('clips',[]):c.update(sourceShot=c['shot'],shot=sid+'_'+r['id'])
  for b in edition['backgrounds']:b['shots']=[order[k] for k in b['shots']]
  for c in edition['checks']:
   if isinstance(c,dict):
    for r in c['pair']:r.update(scene=sid,shot=order.get(r['shot'],r['shot']),ids=[order[k] for k in r['ids']])
 for t in sheet['takes'].values():
  if t.get('singleShot'):t['singleShot']=ids[t['singleShot']]
  if t.get('usedIn'):t['usedIn']=[ids.get(k,k) for k in t['usedIn']]
 binding=ep/'_internal/scene_reviews'/old/'shot_inputs.json';link=read(binding)
 src=Path(link['source']);assert sha(src)==link['sha256']
 data=read(src);plan=data['seedance'];usage=plan['visualUsage']
 target=ep/'previews'/('local_'+new)/src.name;target.parent.mkdir(exist_ok=True)
 data['title']=s['part'].upper()+' · '+sid.upper()+' '+s['title']
 data['chapters'][0].update(id=sid,title=s['title'])
 def move(r,path):
  v=usage.pop(r['path']);r.update(path=path.as_posix(),sha256=sha(path),bytes=path.stat().st_size,name=path.name)
  v.update(sha256=r['sha256']);usage[r['path']]=v
 for i,(item,g,pick) in enumerate(zip(data['items'],plan['groups'],s['shots'],strict=True),1):
  st=f'st{i}';key=sid+'_'+st;gid=new+'_'+st
  assert ids[item['shot']]==st
  pick['id']=st
  for ref in pick['references']:fix(ref)
  item.update(chapter=sid,shot=st,key=key)
  t=g['shots'][0];stage=t['staging'];space=g['space'];master=space['master']
  if old=='s44':
   cams.setdefault(space['calibrationSha256'],{})[stage['key']]=gid
  else:
   stage['camera']=st.upper()
   master.update(view=st,views={ids[k]:v for k,v in master['views'].items()})
   space['place']=new+'_'+space['place'].split('_')[-1]
   move(t['overhead'],w/'numbered'/new/st/'audit.png')
   po['review'][t['overhead']['sha256']]=t['overhead']['path']
  stage['key']=key;t['part']=s['part']
  for r in g['inputs']:
   if r['asset'] in ren:
    a=ren[r['asset']];r['asset']=a['id']
    if a['path']!=r['path']:
     move(r,Path(a['path']));t['inputViews']['camera']=a['sha256']
  spec=g['promptSpec'];spec.update(id=gid);spec['shots'][0]['key']=key
  prefix,bodies,suffix=render(Prompt.model_validate(spec),Uploads(inputs=g['inputs']))
  t['text']=bodies[0];file=target.parent/(gid+'.txt')
  prompt='\n'.join([prefix,*bodies,suffix]);file.write_bytes(prompt.encode())
  g.update(prefix=prefix,suffix=suffix,id=gid,promptPath=file.as_posix(),promptSha256=sha(file))
  if 'variants' in sheet:
   row=sheet['variants'][0]['shots'][i-1]
   if 'draft' in row:row['draft']=prompt
 require_compiled(plan)
 save(target,data);link.update(source=target.as_posix(),sha256=sha(target));save(binding.parents[1]/new/binding.name,link)
 s['sheet']='local/'+new+'.json'
 if 'revision' in sheet:
  sheet.pop('revision');sheet['revision']=hashlib.sha256(json.dumps(sheet,sort_keys=True).encode()).hexdigest()
 save(sh/s['sheet'],sheet);s['sha256']=sha(sh/s['sheet']);result[new]=s
 print(new,flush=True)
for row in ix['scenes']+sr['scenes']+nv['shotScenes']:
 part=row.get('part','ep01');old=row['id'];a=aliases.get(part+'_'+old,aliases.get(old));assert a['part']==part
 row.update(sourceScene=old,id=a['scene'])
 if 'revision' in row:row['revision']=read(sh/result[part+'_'+a['scene']]['sheet'])['revision']
ix.update(numbering='local-v1',aliases=aliases);sr.update(numbering='local-v1');doc.update(numbering='local-v1',scenes=result)
for f,obj in [(sh/'numbering.json',dict(cameras=cams,aliases=aliases)),(regpath,reg),(policy,po),(sel,doc),(ser,sr),(idx,ix),(nav,nv)]:save(f,obj)


