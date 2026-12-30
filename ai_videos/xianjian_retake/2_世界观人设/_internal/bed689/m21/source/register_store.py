"""Promote the accepted store reference set together, never splice an old view."""
from pathlib import Path
import sys, json
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'episodes/ep01/_internal/input_completion'))
from base import *
from tools import asset_registry as ar
from tools.service_request import RequestLog
r=art/'_internal/bed689'
bookfile=art/'_internal/continuity.json'
book=read(bookfile)
cards=next(g['cards']for g in book['groups']if g['id']=='sets')
row=next(a for a in cards if a['id']=='store')
current=reg['environments']['store']
old=current['master']
assert old['id']=='ref689_store_front' and not current.get('inspection')
initial={k:sha(k)for k in (regpath,bookfile,sel)}
assert reg==read(regpath) and book==read(bookfile)
events=ar.photo_events(RequestLog((r/'photos/store6/front.png').resolve()).path)
requests={Path(v['request']['target']):i for i,v in events.items()if v.get('request',{}).get('target')and v.get('result',{}).get('response',{}).get('returncode')==0}
photos=read(r/'chosen_store.json')
labels=['正向','反向','侧向','广角空间总览','俯视布局']
views={};images=[]
for label,s in zip(labels,photos,strict=True):
 path=r/s
 with Image.open(path)as im:width,height=im.size
 request=requests[path.resolve()]
 info=dict(provider='codex_imagegen',operation='image_gen',requestId=request,instance='yuhang',view=label,width=width,height=height)
 proof=dict(id='store690_'+path.stem,version='118',sha256=sha(path))
 entry=dict(proof,title=row['name']+' · '+label,subject='store',kind='image',category='背景',status='source',slot='alternate',path=path.as_posix(),sources=[views['正向']]if views else [],photo=info)
 ar.verify_file(root,ar.Asset.model_validate(entry))
 assert entry['id']not in assets
 views[label]=proof;reg['assets'].append(entry)
 images.append(dict(label=entry['title'],path=entry['path']))
for ref in current['views'].values():
 oldasset=assets[ref['id']]
 assert oldasset['subject']=='store' and ref['id'].startswith('ref689_store_')
 oldasset['status']='retired'
project=assets[current['blender']['id']]
assert project['id']=='inn689_yuhang' and project['status']=='candidate'
assert project['sources'].count(old)==1
project['sources'][project['sources'].index(old)]=views['正向']
current.update(views=views,master=views['正向'])
row['images']=images
assert all(q.get('environment',{}).get('home')!='store'for sc in scenes.values()for q in sc['shots'])
parsed=ar.Registry.model_validate(reg)
ar.SpatialCatalog.model_validate(read(d/ar.SPACES)).validate_assets(parsed)
print('Validated',[(q['id'],q['sha256'][:9])for q in views.values()])
if '--apply'in sys.argv:
 import yaml
 latest=r/sys.argv[-1]
 audit=read(latest/'audit.json')
 report=(latest/'independent.md').read_text('utf8')
 hdr=yaml.safe_load(report.split('---')[1])
 assert hdr['verdict']=='PASS' and not hdr['blockers']and audit['identity']=='yuhang.store'and audit['report']==sha(latest/'independent.md')
 assert {q['sha256'] for q in views.values()} <= {q['sha256'] for q in audit['inputs']}
 for f in (regpath,bookfile):
  save(r/'before_m9'/('before_store_'+f.name),read(f))
 assert all(sha(f)==initial[f]for f in initial)
 save(bookfile,book)
 save(regpath,reg)
 print('Updated store references',sha(regpath)[:10])
