import json, hashlib, pathlib, sys, os
from pathlib import Path
d=Path('ai_videos/xianjian_retake')
a=d/'2_世界观人设'
x=a/'_internal'/'island_pal98'
c=x/'review'/'court02'
p=x/'review'/'pond02'
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def get(path): return json.loads(Path(path).read_bytes())
def put(path,s):
 assert any(path.resolve().is_relative_to(t.resolve()) for t in (c,p)) and not (path.parent/'receipt.json').exists()
 with path.open('x',encoding='utf8',newline='\n') as f: f.write(s if isinstance(s,str) else json.dumps(s,ensure_ascii=False,indent=2)+'\n')
kc=x/'kits/v2/lotus_courtyard_basin08.json'
kp=x/'kits/v2/lotus_lotuslake_basin08.json'
def refs(data):
 if isinstance(data,dict):
  if 'path' in data and 'sha256' in data: yield data
  else:
   for v in data.values(): yield from refs(v)
 elif isinstance(data,list):
  for v in data:yield from refs(v)
def jtxt(v):return json.dumps(v,ensure_ascii=False)
b=x/'basin08'
regfile=d/'_internal/asset_registry.json'
spfile=d/'_internal/environment_spaces.json'
surfile=d/'_internal/environment_surveys.json'
sys.path.insert(0,str(Path.cwd()))
from tools import asset_registry as ar
schemas={}
for s,m in [('drama-assets',ar.Registry),('environment-spaces',ar.SpatialCatalog)]:
 f=Path('tools/schemas')/(s+'.schema.json')
 value=get(f)
 schemas[s]=dict(path=f.as_posix(),sha=sha(f),spec=value.pop('$schema'),matches_model=value==m.model_json_schema(),required=value['required'])
reg=ar.Registry.model_validate_json(regfile.read_bytes())
tree=ar.SpatialCatalog.model_validate_json(spfile.read_bytes())
areas=tree.validate_assets(reg)
assert reg.drama==tree.drama==d.name
print(schemas,flush=True)
table={a.id:a for a in reg.assets}
state=tree.nodes['lotus'].states['lotus']; building=reg.buildings['lotus']
connection=next(x for x in tree.passages if x.start=='lotus.courtyard' and x.end=='lotus.lotuslake')
lod=get(b/'lod/lotus/inspection.json')
sur=get(surfile);lay=get(b/'lotus_map.json')
memo={}
def trace(link,records,photo_sources=True):
 if link.id in records:return
 item=table[link.id]
 assert (item.version,item.sha256)==(link.version,link.sha256)
 if link.id not in memo:
  try:
   ar.verify_file(Path.cwd(),item)
   memo[link.id]=True
  except Exception as e:memo[link.id]=str(e)
 rec={'file':item.path,'version':item.version,'sha256':item.sha256,'format':item.kind,'status':item.status,'file_check':memo[link.id],'sources':[q.id for q in item.sources]}
 records[link.id]=rec
 if item.photo:
  rec['receipt']=item.photo.model_dump(exclude_none=True)
  if photo_sources:
   for q in item.sources:trace(q,records)
for t,k in [(c,kc),(p,kp)]:
 kit=get(k);unit=kit['space'];area=unit.split('.')[1];records={}
 spatial=tree.nodes[unit]
 assert areas['lotus',area]==unit and spatial.parent=='lotus'
 result=dict(schema=schemas,validator='tools/asset_registry.py',validator_sha256=sha('tools/asset_registry.py'),asset_schema=reg.schemaVersion,space_schema=tree.schemaVersion,matching_hierarchy=True,drama=reg.drama,approved_for_release=False,site=tree.nodes['lotus'].model_dump(),node=spatial.model_dump(),building=building.model_dump(),spatial_gaps=tree.gaps(unit,'lotus'),passage=connection.model_dump(),measure=get(table[connection.evidence.id].path),photo_views={},record_check=records,checkpoints={},levels={},errors=[])
 for q in [building.blender,building.layout,state.evidence,connection.evidence]:trace(q,records)
 for i in range(4):
  q=getattr(state.lod,'LOD'+str(i));m=lod['levels'][str(i)];trace(q,records)
  result['levels'][str(i)]={'matches':m['file']==table[q.id].path and m['sha256']==q.sha256 and m['scene']==building.scene and m['bytes']==Path(m['file']).stat().st_size,'meshes':m['meshes'],'vertices':m['vertices'],'project_match':lod['project']==building.blender.sha256,'geometry':q.id}
 for nick,ref in kit['cameras'].items():
  entry=reg.environments[nick]
  assert entry.area==area and entry.blender==building.blender and entry.layout==building.layout and entry.instance=='lotus'
  assert entry.master==entry.views['正向'] and entry.card==nick and building.cameras[nick]==lay[nick]['views']['default']['camera']
  assert entry.anchors==list(lay[nick]['anchors']) and entry.materials==lay[nick]['materials'] and lay[nick]['room']==area
  result['photo_views'][nick]=dict(card=entry.model_dump(exclude_none=True),gaps=entry.gaps(),anchor_match=True,urls=ref['url'])
  for angle,q in entry.views.items():
   trace(q,records)
   assert table[q.id].path==ref['views'][angle]['path'] and q.sha256==ref['views'][angle]['sha256']
  pane=sur['lotus/'+nick]
  assert pane['hash']==building.blender.sha256
  original=[*ref['comparisons'].values(),*kit['details'].values()]
  assert all(any(row['path']==q['path'] and row['sha256']==q['sha256'] for row in pane['files']) for q in original)
  result['photo_views'][nick]['survey_files']=[dict(**row,verified=sha(row['path'])==row['sha256']) for row in pane['files']]
 test=get(kit['measurements']['evaluation']['path']); survey=get(kit['measurements']['survey']['path'])
 result['source']={'project':test['project']==building.blender.sha256==kit['project']['sha256'],'layout':test['layout']==building.layout.sha256==kit['layout']['sha256'],'technical':test['mesh']==kit['technical']['sha256'],'survey':test[area]['grid']==kit['measurements']['survey']['sha256'],'save':test[area]['checkpoint']==kit['checkpoint']==get(t/'ticket.json')['checkpoint'],'save_hash':survey['sha']==kit['checkpoint']['sha256'],'engine':survey['engine']==get(t/'ticket.json')['engine']['sha256'],'map':test[area]['map']==survey['map']==20}
 points={tuple(pt['uv']) for i in [1,2] for pt in get(t/f'route{i}/walk.json') if pt['map']==20}
 result['checkpoints']={'survey_points':len(survey['seen']),'walked_in_20':len(points),'matches':len(points.intersection(map(tuple,survey['seen']))),'not_listed':sorted(points.difference(map(tuple,survey['seen'])))}
 if 'southBank' in test[area]:
  q=test[area]['southBank']; result['southBank']={'sha':sha(q['path'])==q['sha256'],'path':q['path'],'map':get(q['path'])['map']}
 for key,row in records.items():
  if row['file_check'] is not True:result['errors'].append([key,row['file_check']])
 print(t.name,len(records),result['levels'],result['source'],result['spatial_gaps'],result['checkpoints'],result.get('southBank'),result['errors'],flush=True)
 put(t/'registration.json',result)
