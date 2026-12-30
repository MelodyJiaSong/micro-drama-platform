from pathlib import Path
import sys,json,hashlib
x=Path(sys.argv[1]); dr=x.parents[2]; parent=x/'review'
a=parent/'clearwell02'; b=parent/'cutwell02'
def load(p):return json.loads(Path(p).read_bytes())
ca,cb=[load(x/f'kits/v2/{i}_clearwell.json') for i in ['shuiyue','shuiyue_cut']]
from tools.asset_registry import SpatialCatalog,Registry
from PIL import Image
from collections import Counter
def refs(v):
 if isinstance(v,dict):
  if v.keys()>={'path','sha256'}:yield v
  else:
   for j in v.values():yield from refs(j)
def sha(p):
 with Path(p).open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
reg=load(dr/'_internal/asset_registry.json')
space=load(dr/'_internal/environment_spaces.json')
sv=load(dr/'_internal/environment_surveys.json')
errors={}
for model,src,name in [(Registry,reg,'drama-assets'),(SpatialCatalog,space,'environment-spaces')]:
 try:model.model_validate_json(json.dumps(src,ensure_ascii=False));errors[name]=[]
 except Exception as e:errors[name]=str(e)[:600]
 print(model.__name__,errors[name],'same_schema',load(Path('tools/schemas')/(name+'.schema.json'))==model.model_json_schema())
for d,kit in [(a,ca),(b,cb)]:
 inst=kit['instance'];site=reg['buildings'][inst];state=space['nodes']['shuiyue']['states'][inst]
 records={r['id']:r for r in reg['assets']}
 files=[]
 for z in refs(kit):
  p=Path(z['path']);r={**z,'exists':p.is_file(),'equal':p.is_file() and sha(p)==z['sha256']}
  if p.suffix in ['.jpg','.png']:
   with Image.open(p) as im:r['pixels']=im.size;im.verify()
  files.append(r)
 photo={};more={}
 for c,views in kit['cameras'].items():
  env=reg['environments'][c]
  if inst!='shuiyue':env=env['variants'][inst]
  assert env['blender']==state['project']==site['blender'] and env['layout']==site['layout']
  assert env['master']==env['views']['正向']
  for label,member in views['views'].items():
   r=records[env['views'][label]['id']]
   assert all(r[k]==env['views'][label][k] for k in ('sha256','version'))
   assert r['path']==member['path'] and r['sha256']==member['sha256']
   q=r['photo']; assert q['provider']=='codex_imagegen' and q['instance']==inst and q['view']==label and q['requestId']
   assert [q['width'],q['height']]==list(next(f['pixels']for f in files if f['path']==r['path']))
   photo[c+'/'+label]=r
  more[c]={i:v for i,v in env.items() if i!='variants'}
 aux={}
 for k,i in dict(**state['lod'],layout=site['layout']).items():
  if not i:continue
  r=records[i['id']]
  aux[k]=[r['path'],i['sha256'],sha(r['path'])==i['sha256']==r['sha256']]
 details=load(kit['levels']['path'])
 v=dict(instance=inst,space=space['nodes']['shuiyue.clearwell'],state=state,project=site,technical=load(kit['technical']['path'])['project'],inventory=files,photos=photo,assets=more,errors=errors,aux=aux,issues=details.get('issues'),survey={k:r for k,r in sv.items() if k.startswith(inst+'/') and k.split('/')[1] in kit['cameras']})
 (d/'schema.json').write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf-8')
 print(d.name,len(files),'missing',[(f['path'],f['equal']) for f in files if not f['equal']],'unique',len(set(f['sha256'] for f in files)),'img',Counter(f.get('pixels') for f in files),'registry',len(photo),'aux',[(k,r[2]) for k,r in aux.items()],'surveys',list(v['survey']),'lod',v['issues'],'evidence',str(state.get('evidence'))[:250])

