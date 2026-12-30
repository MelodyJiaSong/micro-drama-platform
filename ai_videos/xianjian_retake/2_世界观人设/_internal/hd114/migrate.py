from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,copy,os
sys.path.insert(0,str(Path.cwd()))
from tools import asset_registry as ar,scene_assets as sa
from tools.service_request import RequestLog
from PIL import Image
w=Path(__file__).resolve().parent.relative_to(Path.cwd())
owner=w.parents[2];cat=owner/ar.CATALOG;doc=owner/'episodes/ep01/_internal/scene_assets.json'
log=owner/'_internal/request_log.md'
source={p:p.read_bytes() for p in (cat,doc)}
reg,shots=map(json.loads,source.values())
build=reg['buildings'];env=reg['environments']
tab={a['id']:a for a in reg['assets']}
def link(a):return {k:a[k] for k in ('id','version','sha256')}
def asset(n,p,k,slot,s,title,src,**kw):
 a=dict(id=n,version='114',sha256=ar.digest(p),category='背景',subject=s,title=title,kind=k,slot=slot,status='candidate',path=p.as_posix(),sources=src,**kw)
 assert n not in tab;reg['assets'].append(a);tab[n]=a;return link(a)
def states():
 for e in env.values():
  yield from [e,*e.get('variants',{}).values()]
def encode(o):return (json.dumps(o,indent=2,ensure_ascii=False)+'\n').encode()
def put(p,buf):
 t=p.with_suffix('.photo114.tmp');t.write_bytes(buf);t.replace(p)
migrate='scene' not in build['yuhang']
if migrate:
 report=json.loads((w/'levels.json').read_bytes())
 assert len(report)==len(build) and all(not x['errors'] for x in report.values())
 for i,a in build.items():
  a['scene']=report[i]['scene']
  assert a['cameras']==report[i]['cards']
  if a['site'] not in ['yuhang','shuiyue']:assert a['blender']['sha256']==report[i]['sha256']
 for site in ['yuhang','shuiyue']:
  directory=w/'levels'/site;after=site+'_after'
  old=[build[i]['blender'] for i in (site,after)]
  src=old.copy()
  for e in states():
   if e['instance'] in [site,after] and e['master'] not in src:src.append(e['master'])
  blend=asset('level114_'+site,directory/(site+'.blend'),'geometry','geometry',site,build[site]['title']+' · 全地点',src)
  for i in [site,after]:
   a=build[i];assert report[i]['sha256']==blend['sha256']
   layout=a['layout'];p=directory/'after.json' if i==after else Path(tab[layout['id']]['path'])
   a.update(blender=blend,layout=asset('layout114_'+i,p,'plan','plan',i,a['title']+' · '+a['state'],[blend,layout]))
   if i==after:a['cameras']={k:'after_'+v for k,v in a['cameras'].items()}
 for s in shots['scenes'].values():
  for st in [s.get('stage'),*s.get('cuts',{}).values()]:
   if st:st['blender']=build[st['instance']]['blender']
 historic={}
 for e in states():
  assert e['status']=='pending' and not e.get('inspection')
  k=e['instance'];historic[k+'/'+e['card']]=e['views']
  e.update(blender=build[k]['blender'],layout=build[k]['layout'],views=dict.fromkeys(ar.VIEWS))
 (w/'excluded.json').write_bytes(encode(historic))
events=ar.photo_events(log)
originals={'4920f661db494754a669e74f9370f1a1','88e9687fa0674eb68dd0054dc4e9f8b3','2d40f4c7dc2f4b7c9706252e9eafbb4b','1ac47d0de9a143dbb027604735fdfb2e'}
for uid in originals:
 data=events[uid]
 if 'artifact_observed' in data:continue
 event=data['result'];p=Path(event['target'])
 assert p.is_relative_to(w.resolve()) and p.is_file() and event['response']['returncode']==0
 RequestLog(p).append(dict(provider='codex_imagegen',operation='image_gen',event='artifact_observed',time=datetime.now(timezone.utc).isoformat(),request_id=uid,target=str(p),file=RequestLog.file(p),note='本次复核实测本地原图摘要，保留原服务回执。'))
byfile={Path(d['result']['target']):uid for uid,d in events.items() if d.get('result',{}).get('response',{}).get('returncode')==0}
from revisions import dest,revision
new=0
for e in states():
 i=e['instance'];c=e['card']
 for label,stem in zip(ar.VIEWS,['front','reverse','side','wide','plan']):
  if (i,c,stem)==('yuhang','hall','side'):
   stem='side2'
   if (e['views'][label] or {}).get('id')=='hd114_yuhang_hall_side':e['views'][label]=None
  alt=revision(i,c,stem)
  if alt and e['views'][label] and not e['views'][label]['id'].endswith('_r2'):
   e['views'][label]=None;new+=1
  if e['views'][label]:continue
  f=w/i/dest(i,c,stem)/(stem+'.png')
  if not f.exists() or f.resolve() not in byfile:continue
  uid=byfile[f.resolve()]
  with Image.open(f) as im:width,height=im.size
  if width<1280 or height<720 or width<=height:continue
  parent=e['views']['正向']
  if stem!='front' and not parent:continue
  proof=dict(provider='codex_imagegen',operation='image_gen',requestId=uid,instance=i,view=label,width=width,height=height)
  e['views'][label]=asset('hd114_'+i+'_'+c+'_'+stem+('_r2' if alt else ''),f,'image','alternate',c,e['title']+' · '+label,[] if stem=='front' else [parent],photo=proof)
  new+=1
regobj=ar.Registry.model_validate(reg);sa.EpisodeAssets.model_validate(shots)
for item in regobj.assets:
 if item.photo:ar.verify_file(Path.cwd(),item)
total=sum(sum(bool(v) for v in e['views'].values()) for e in states())
count=sum(all(e['views'].values()) for e in states())
print('photo inputs',total,'new',new,'sets',count,flush=True)
if '--save' in sys.argv and (migrate or new):
 backup=w/'before';backup.mkdir(exist_ok=True);(backup/'.gitignore').write_text('*\n')
 for p,x in source.items():
  assert p.read_bytes()==x
  if not (backup/p.name).exists():(backup/p.name).write_bytes(x)
 changed={}
 try:
  for p,x in [(cat,reg),(doc,shots)]:
   if p==doc and not migrate:continue
   assert p.read_bytes()==source[p]
   changed[p]=encode(x);put(p,changed[p])
  ar.registry(owner.resolve());sa.load(doc.parents[1].resolve())
 except:
  for p,buf in changed.items():
   if p.read_bytes()==buf:put(p,source[p])
  raise

