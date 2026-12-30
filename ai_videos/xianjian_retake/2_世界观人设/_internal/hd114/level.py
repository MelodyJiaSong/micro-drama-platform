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
for site in ['yuhang','shuiyue']:
 out=w/'levels'/site;out.mkdir(parents=True,exist_ok=True)
 after=site+'_after'
 b.ops.wm.open_mainfile(filepath=str(source(after,'blender')))
 a=b.context.scene;a.name=after
 layouts=read(source(after,'layout'))
 for o in list(a.objects):
  o['old114']=o.name
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(out/'transfer.blend'),compress=True)
 b.ops.wm.open_mainfile(filepath=str(source(site,'blender')))
 s=b.context.scene;s.name=site
 with b.data.libraries.load(str(out/'transfer.blend'),link=False) as (frm,to):
  to.scenes=[after]
 a=b.data.scenes[after]
 names={}
 for o in a.objects:
  old=o['old114'];del o['old114']
  if o.type=='CAMERA':o.name='after_'+old
  names[old]=o.name
 for k,room in layouts.items():
  for v in room['anchors'].values():v[0]=names[v[0]]
  for v in room['views'].values():v['camera']=names[v['camera']]
 (out/'after.json').write_text(json.dumps(layouts,ensure_ascii=False,indent=1),'utf8')
 b.context.window.scene=s
 b.ops.wm.save_as_mainfile(filepath=str(out/(site+'.blend')),compress=True)
 (out/'transfer.blend').unlink()
for site,z in reg['buildings'].items():
 if site!=z['site']:continue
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

