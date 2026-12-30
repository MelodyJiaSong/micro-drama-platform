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
report=read(w/'levels.json')
for site,z in reg['buildings'].items():
 if z['site'] in ('yuhang','shuiyue') or report[site]['sha256']==z['blender']['sha256']:continue
 merged=site in ('yuhang','shuiyue');out=w/'levels'/site
 project=out/(site+'.blend') if merged else source(site,'blender')
 b.ops.wm.open_mainfile(filepath=str(project))
 for key,bb in reg['buildings'].items():
  if bb['site']!=site:continue
  s=b.data.scenes[key] if merged else b.context.scene
  coords=read(out/'after.json' if key!=site else source(key,'layout'))
  bad=[]
  for card,base in bb['cameras'].items():
   cameras=[('after_' if key!=site else '')+base]+[v['camera'] for v in coords[card]['views'].values()]
   for name in cameras:
    if not s.objects.get(name) or s.objects[name].type!='CAMERA':bad.append((card,name,'camera'))
   for name,*xyz in coords[card]['anchors'].values():
    if not s.objects.get(name) or (s.objects[name].location-Vector(xyz)).length>.002:bad.append((card,name,'anchor'))
  report[key]=dict(level=site,scene=s.name,sha256=hashlib.file_digest(project.open('rb'),'sha256').hexdigest(),cards=bb['cameras'],errors=bad)
  print('CHECK',key,s.name,len(bb['cameras']),len(bad),bad[:2],flush=True)
  (w/'levels.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')

