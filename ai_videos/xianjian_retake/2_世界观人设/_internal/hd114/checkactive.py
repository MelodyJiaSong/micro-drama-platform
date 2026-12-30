import json,hashlib,bpy as b
from pathlib import Path
from mathutils import Vector
w=Path(__file__).resolve().parent
owner=w.parents[2]
reg=json.loads((owner/'_internal/asset_registry.json').read_bytes())
tab={x['id']:x for x in reg['assets']}
def path(link):
 p=Path(tab[link['id']]['path']).absolute()
 assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==link['sha256']
 return p
def source(k,t):return path(reg['buildings'][k][t])
def read(p):return json.loads(p.read_bytes())
report={}
for key,bb in reg['buildings'].items():
 project=source(key,'blender')
 b.ops.wm.open_mainfile(filepath=str(project))
 s=b.data.scenes[bb['scene']]
 coords=read(source(key,'layout'))
 bad=[]
 for card,base in bb['cameras'].items():
  cameras=[base]+[v['camera'] for v in coords[card]['views'].values()]
  for name in cameras:
   if not s.objects.get(name) or s.objects[name].type!='CAMERA':bad.append((card,name,'camera'))
  for name,*xyz in coords[card]['anchors'].values():
   if not s.objects.get(name) or (s.objects[name].location-Vector(xyz)).length>.002:bad.append((card,name,'anchor'))
 report[key]=dict(level=bb['site'],scene=s.name,sha256=bb['blender']['sha256'],cards=bb['cameras'],errors=bad)
 print('CHECK',key,s.name,len(bb['cameras']),len(bad),bad[:2],flush=True)
 (w/'active_levels.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
