from base import *
from tools import scene_assets,asset_registry
from PIL import Image
import urllib.request as u
A=asset_registry.registry(d);q=scene_assets.load(ep)
homes=read(d/'_internal/environment_surveys.json');h=set();rcount=0
for k,b in A.buildings.items():
 for name in b.cameras:
  home=homes[k+'/'+name];assert home['hash']==b.blender.sha256
  for x in home['files']:
   assert sha(Path(x['path']))==x['sha256']
   with Image.open(x['path']) as im:im.verify()
  for pin in A.environments[name].select(k).views.values():
   f=Path(assets[pin.id]['path']);assert sha(f)==pin.sha256 and pin.sha256 not in h
   h.add(pin.sha256)
   with Image.open(f) as im:im.verify()
for s in q.scenes.values():
 for st in s.shots:
  _,b=s.unit(st.id)
  assert b.blender==A.environments[st.environment.home].select(b.instance).blender
  rcount+=1
print('verified',len(homes),len(h),rcount,flush=True)
for a in A.assets:
 if a.id.startswith('snow685_'):asset_registry.verify_file(root,a)
for key in ['env-b3c7b81189c9','pill','drealm','loft','palace']:
 r=json.load(u.urlopen('http://127.0.0.1:8766/api/environment-home?drama=xianjian_retake&card='+key))
 for o in r['projects'].values():
  assert all(i['fileState']=='ready' for i in [o['blender'],o['layout'],*o['views'].values(),*o['survey']['files'].values()])
 print('live',key,flush=True)

