from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools import asset_registry as ar
from collections import Counter
w=Path(__file__).resolve().parent
owner=w.parents[2]
r=ar.registry(owner)
raw=json.loads((owner/ar.CATALOG).read_bytes())
tab={a.id:a for a in r.assets}
seen=set((w/'viewed.txt').read_text().splitlines())
proof=json.loads((w/'active_levels.json').read_bytes())
for k,b in r.buildings.items():
 assert proof[k]['sha256']==b.blender.sha256 and not proof[k]['errors'] and proof[k]['cards']==b.cameras and proof[k]['scene']==b.scene,k
 ar.verify_file(Path.cwd(),tab[b.blender.id])
photos=[];groups=[];missing=[];unseen=[]
for base in raw['environments'].values():
 for e in [base,*base.get('variants',{}).values()]:
  k=e['instance']+'/'+e['card']
  if k not in seen:unseen.append(k)
  groups.append(k)
  for view,x in e['views'].items():
   if not x:missing.append([k,view]);continue
   a=tab[x['id']]
   photos.append(a)
events=ar.photo_events(owner/'_internal/request_log.md')
sources={}
for uid,d in events.items():
 p=Path(d.get('request',{}).get('target',''))
 if p.is_relative_to(w):
  sources[str(p.relative_to(w))]=uid
remade=[]
for key,why in json.loads((w/'revisions.json').read_bytes()).items():
 i,c,v=key.split('/')
 prev=sources.get(str(Path(key+'.png')))
 nex=sources.get(str(Path(i,c+'_r2',v+'.png')))
 if not prev:continue
 remade.append(dict(view=key,previous=prev,replacement=nex,reason=why if (w/(key+'.png')).exists() else '原进程已结束，服务检查会话与生成目录未返回图，原请求恢复接口无有效产物。'+why))
out=dict(sites=len(set(b.site for b in r.buildings.values())),instances=len(proof),cards=len(raw['environments']),groups=len(groups),unseen=unseen,missing=missing,photos=len(photos),unique=len(set(a.sha256 for a in photos)),native=Counter(str(a.photo.width)+'x'+str(a.photo.height) for a in photos),text_only=sum(not a.sources for a in photos),statuses=Counter(a.status for a in photos))
print(out)
out.update(revisions=remade,registry=ar.digest(owner/ar.CATALOG),active=[dict(id=a.id,request=a.photo.requestId,sha256=a.sha256) for a in photos])
(w/'review114.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')

