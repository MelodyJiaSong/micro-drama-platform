from base import *
from tools import scene_assets as sa,asset_registry as ar
from urllib.parse import urlencode
r=ar.registry(d)
rows={};errors=[]
for e in d.glob('episodes/*/_internal/scene_assets.json'):
 q=sa.load(e.parents[1]);sa.check_coverage(e.parents[1],q)
 for k,sc in q.scenes.items():
  sa.check_sheet(e.parents[1],k,sc)
  for shot in sc.shots:
   try:
    key=sa.shot_space(r,sc,shot)
    _,b=sc.unit(shot.id);c=shot.environment.home
    url='/drama?'+urlencode(dict(drama=d.as_posix(),deck=r.environments[c].deck,id=c,instance=b.instance))
    rows[k+'_'+shot.id]=dict(space=key,instance=b.instance,card=c,camera=r.buildings[b.instance].cameras[c],href=url)
   except Exception as ex: errors.append((k,shot.id,str(ex)))
print(len(q.scenes),len(rows),len(errors),errors[:3])
save(w/'audit688.json',dict(rows=rows,errors=errors))
print(len(list((art/'_internal/stages/field688/routes').glob('*/*/trace.json'))))

