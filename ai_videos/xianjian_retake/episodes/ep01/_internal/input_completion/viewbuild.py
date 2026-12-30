from base import *
from PIL import Image
p=art/'_internal/buildings'/'look'
p.mkdir(exist_ok=True)
for k in 'palace palacereverse hallway palaceincense inn hall loft bed kitchen west stonegate'.split():
 f=Path(assets[reg['environments'][k]['master']['id']]['path'])
 im=Image.open(f)
 im.thumbnail((960,540));im.save(w/(k+'.jpg'),quality=92)
 print(k,f.name)
save(p/'refs.json',{k:str((root/assets[e['master']['id']]['path']).relative_to(root)) for k,e in reg['environments'].items() if any(k in b['cameras'] for b in reg['buildings'].values())})
