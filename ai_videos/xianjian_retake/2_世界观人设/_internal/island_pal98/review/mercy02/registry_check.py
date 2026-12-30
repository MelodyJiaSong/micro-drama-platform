from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n',encoding='utf-8',newline='\n')
kitpath=root/'kits/v2'/f"{os.environ['KIT_NAME']}.json"
sys.path.insert(0,str(Path.cwd()))
from tools import asset_registry as ar,environment_review as er
from PIL import Image
import datetime
k=read(kitpath)
r={'time':datetime.datetime.now().astimezone().isoformat(),'validation':{},'pointers':[],'errors':[]}
def add_test(key,func):
 try:func()
 except Exception as exc:
  r['errors'].append([key,str(exc)[:300]])
  r['validation'][key]=False
 else:r['validation'][key]=True
regpath=proj/'_internal/asset_registry.json'
spacepath=proj/'_internal/environment_spaces.json'
surveypath=proj/'_internal/environment_surveys.json'
reg=ar.Registry.model_validate_json(regpath.read_bytes())
tree=ar.SpatialCatalog.model_validate_json(spacepath.read_bytes())
assert reg.drama==tree.drama==proj.name
r['validation']['Registry.model_validate_json']=True
r['validation']['SpatialCatalog.model_validate_json']=True
add_test('SpatialCatalog.validate_assets',lambda:tree.validate_assets(reg))
r['schema']={}
for n,m in [('drama-assets',ar.Registry),('environment-spaces',ar.SpatialCatalog),('environment-review',er.Study)]:
 path=Path('tools/schemas')/(n+'.schema.json')
 s=read(path)
 sc=m.model_json_schema()
 r['schema'][n]={'name':s.get('title'),'sha256':sha(path),'required':s.get('required'),'defs':list(s.get('$defs',{})),'matching_model':all(s.get(key)==val for key,val in sc.items()),'differences':[key for key in sc if s.get(key)!=sc[key]]}
t={a.id:a for a in reg.assets}
state=reg.environments['mercy']
B=reg.buildings['mercy']
node=tree.nodes['mercy']
versions=node.states['mercy']
projection={'environment':state.model_dump(mode='json'),'building':B.model_dump(mode='json'),'node':node.model_dump(mode='json'),'survey':read(surveypath)['mercy/mercy']}
r['mercy']=projection
r['independent_source_fingerprint']=hashlib.sha256(json.dumps(projection,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
r['spatial_fingerprint']=er.spatial_fingerprint(tree,'mercy')
r['references']={n:rel(p)for n,p in [('registry',regpath),('spaces',spacepath),('surveys',surveypath)]}
r['navigation']=[]
at='mercy'
while at:
 value=tree.nodes[at]
 r['navigation'].append([at,value.title,value.kind,value.placement.model_dump() if value.placement else None])
 at=value.parent
r['spatial_gaps']=tree.gaps('mercy','mercy')
r['release_gaps']=state.release_gaps(t)
r['adjacent']=[p.model_dump()for p in tree.passages if 'mercy' in (p.start,p.end)]
r['v2_not_release']=state.status
r['review_pending']=state.inspection is None
r['fingerprint']=ar.fingerprint(state)
r['collection']=node.collections['mercy']in read(mine/'inventory.json')['collections']
r['valid_master']=state.master==state.views['正向']
r['valid_project']=B.blender==state.blender==versions.project==versions.lod.LOD0 and B.layout==state.layout and B.cameras.get('mercy')=='mercy_front'
assert r['valid_master'] and r['valid_project']
checked={}
def verify(link):
 if link is None or link.id in checked:return
 a=t[link.id]
 assert (a.version,a.sha256)==(link.version,link.sha256)
 row={'id':a.id,'version':a.version,'kind':a.kind,'status':a.status,'path':a.path,'sha256':a.sha256,'sources':[q.id for q in a.sources]}
 if a.photo:row['photo']=a.photo.model_dump()
 checked[link.id]=row
 add_test('file_and_receipt:'+a.id,lambda:ar.verify_file(Path.cwd(),a))
 if a.photo:add_test('photo_pixels:'+a.id,lambda:ar.verify_photo_pixels(Path(a.path),Path(a.path).stat(),a.sha256,a.photo.width,a.photo.height))
 row['file_bytes']=Path(a.path).stat().st_size if Path(a.path).is_file() else None
 for x in a.sources:verify(x)
 if a.photo:verify(a.photo.basis)
for x in [state.blender,state.layout,versions.evidence,*state.views.values(),*(v for n,v in versions.lod)]:verify(x)
r['pointers']=list(checked.values())
add_test('check_spatial_files',lambda:er.check_spatial_files(proj,t,tree,'mercy',state))
r['lod']=[]
levels=read(k['levels']['path'])
for key,z in levels['levels'].items():
 item=t[getattr(versions.lod,'LOD'+key).id]
 r['lod'].append([key,item.path,item.sha256,z['bytes'],item.sha256==z['sha256'] and z['file']==item.path and checked[item.id]['file_bytes']==z['bytes'],z['groups'].get('maze.mercy'),z['groups'].get('blocking.mercy')])
r['survey_match']=projection['survey']['hash']==k['project']['sha256']
r['survey_files']=[(a['label'],a['sha256']==sha(a['path']))for a in projection['survey']['files']]
r['view_kit']={name:(v.sha256==k['cameras']['mercy']['views'][name]['sha256'] and t[v.id].path==k['cameras']['mercy']['views'][name]['path'])for name,v in state.views.items()}
r['kit_relations']={key:sha(k[key]['path'])==k[key]['sha256']for key in ['layout','technical','levels']}
e=read(k['measurements']['evaluation']['path'])
r['technical_project']=read(k['technical']['path'])['project']==levels['project']==e['project']==k['project']['sha256']
r['survey_measurements']=e['mercy']['grid']==k['measurements']['survey']['sha256'] and e['mercy']['checkpoint']==k['checkpoint'] and e['layout']==k['layout']['sha256'] and e['mesh']==k['technical']['sha256']
for route in (1,2):
 path=mine/f'route{route}/walk.json'
 add_test('route'+str(route),lambda:er.check_walk(proj,er.File(path=rel(path),sha256=sha(path))))
if '--compare' in sys.argv:
 prev=read(mine/'registry.json')
 print('unchanged projection',prev['independent_source_fingerprint']==r['independent_source_fingerprint'],prev['pointers']==r['pointers'])
 assert prev['independent_source_fingerprint']==r['independent_source_fingerprint'] and prev['pointers']==r['pointers']
else:write('registry.json',r)
print('v2',r['v2_not_release'],r['spatial_gaps'],r['release_gaps'])
print('checks',len(r['validation']),len(checked),r['errors'],r['view_kit'],r['survey_match'],r['collection'],r['technical_project'],r['survey_measurements'],r['spatial_fingerprint'])
print('LOD',r['lod'])
print('schemas',[(n,sec['name'],sec['differences'])for n,sec in r['schema'].items()])
print('survey',r['survey_files'])

