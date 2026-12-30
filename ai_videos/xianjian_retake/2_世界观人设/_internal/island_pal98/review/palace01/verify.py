import json,sys,hashlib
from pathlib import Path
from tools import asset_registry as ar

p=Path('ai_videos/xianjian_retake')
base=Path(sys.argv[1])
r=ar.Registry.model_validate_json((p/ar.CATALOG).read_bytes())
s=ar.SpatialCatalog.model_validate_json((p/ar.SPACES).read_bytes())
s.validate_assets(r)
print('Pydantic Registry, SpatialCatalog & validate_assets ok')
for rule,model in [('drama-assets',ar.Registry),('environment-spaces',ar.SpatialCatalog)]:
 d=json.loads(Path('tools/schemas/'+rule+'.schema.json').read_bytes())
 spec=model.model_json_schema()
 print(rule,'schema exact',d==spec,sorted(set(d)^set(spec)))
assets={v.id:v for v in r.assets}
for instance,worker in [('shuiyue','palace01'),('shuiyue_after','afterpalace01')]:
 d=base/'review'/worker
 k=json.loads((base/'kits'/(instance+'_palace.json')).read_bytes())
 with (d/'registry.txt').open('w',encoding='utf8')as f:
  def save(*a):print(*a,file=f,flush=True);print(*a,flush=True)
  save(instance,r.buildings[instance].model_dump_json()[:480])
  def check(reference):
   v=assets[reference.id];assert v.sha256==reference.sha256 and v.version==reference.version
   ar.verify_file(Path.cwd(),v)
   return v
  seen=set()
  def photo(reference):
   if reference.id in seen:return
   a=check(reference)
   save('核对',a.id,a.path,[(s.id)for s in a.sources])
   seen.add(reference.id)
   for s2 in a.sources:photo(s2)
  for name,c in k['cameras'].items():
   card=r.environments[name].select(instance)
   save(name,card.status,card.simulation,card.limitations)
   for field,source in [(card.blender,k['project']),(card.layout,k['layout'])]:
    a=check(field);assert a.path==source['path'] and a.sha256==source['sha256']
   for ang,v in card.views.items():
    assert c['views'][ang]['path']==assets[v.id].path and v.sha256==c['views'][ang]['sha256']
    photo(v)
  for i,t in json.loads(Path(k['levels']['path']).read_bytes())['levels'].items():
   path=Path(t['file'])
   save('LOD',i,path.name,path.stat().st_size,hashlib.file_digest(path.open('rb'),'sha256').hexdigest()==t['sha256'])
  save('完成',len(seen))