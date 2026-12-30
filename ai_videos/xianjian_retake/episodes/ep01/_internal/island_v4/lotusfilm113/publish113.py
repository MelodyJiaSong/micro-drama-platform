from common113 import *
from tools.preview_handoff import check
from copy import deepcopy
plan=read(W/'plan.json')
old=W/'review112';old.mkdir(exist_ok=True)
version=sha(W/'plan.json')[:12];root=prev/'_internal'/version
root.mkdir(exist_ok=True,parents=True)
batch=deepcopy(plan['groups'])
for g in batch:
 folder=root/'seedance'/g['id'];(folder/'upload').mkdir(parents=True,exist_ok=True)
 for ref in g['inputs']:
  new=folder/'upload'/Path(ref['path']).name
  if not new.is_file():shutil.copyfile(ref['path'],new)
  assert sha(new)==ref['sha256']
  ref['path']=rel(new);del ref['source']
 path=folder/'prompt.txt'
 if not path.is_file():shutil.copyfile(g['promptPath'],path)
 assert sha(path)==g['promptSha256'];g['promptPath']=rel(path)
targets={}
for home in [prev,route]:
 folder=old/home.name;folder.mkdir(exist_ok=True)
 for nm in ['preview.json','audio_preview.json']:
  dest=home/nm
  if not (folder/nm).exists():
   assert read(dest)['editVersion']=='1e2945645f42'
   shutil.copyfile(dest,folder/nm)
  doc=read(folder/nm)
  assert doc['editVersion']=='1e2945645f42'
  assert read(dest)['editVersion']in['1e2945645f42',version]
  doc['editVersion']=version
  if 'audio' in doc:
   fn=root/Path(doc['audio']).name
   if not fn.exists():shutil.copyfile(doc['audio'],fn)
   assert sha(fn)==doc['sha256'];doc['audio']=rel(fn)
  for row,new in zip(doc['items'],plan['items'],strict=True):
   assert (row['t'],row['end'])==(new['t'],new['end'])
   for k in ['note','detail']:
    row[k]=(row[k].rsplit('  ｜  ',1)[0]+'  ｜  'if home==route else '')+new[k]
  doc['seedance']['groups']=batch
  doc['notes'].append(dict(title='拍摄修订',items=['第17镜用俯视交代八角台和四块灰砖，后面回想时能认出起点。四、五尊之间分步拍换叶，第六尊在窄堤尽头。','分镜图保留为审看草图。切换到「Seedance 镜头与参考」可核对正式拍摄指令与原件，含断柄落地和桃林石刻。']))
  if nm=='preview.json':print(check(doc))
  targets[dest]=doc
assert sha(old/prev.name/'preview.json')==plan['reviewHash'] and sha(old/prev.name/'audio_preview.json')==plan['audioPreviewHash']
for dest,doc in targets.items():save(dest,doc)
save(W/'projection.json',dict(plan=sha(W/'plan.json'),version=version,updated={rel(d):sha(d)for d in targets}))
print(version)
