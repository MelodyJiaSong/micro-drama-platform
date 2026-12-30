from base import *
from tools.asset_registry import Registry,verify_file,fingerprint
import zipfile,shutil,re
from PIL import Image,ImageStat
hq=Path('C:/workspace/XianjianLookReview')
D=art/'_internal/buildings'
log=(hq/'build.log').read_text('utf8')
prev=sha(regpath)
reg['assets']=[a for a in reg['assets'] if not a['id'].startswith('look02_')]
for k,b in reg['buildings'].items():
 folder=D/'look'/k
 cards=b['cameras']
 assert 'BUILD_OK '+k in log and all('BUILD_CAM '+n+' ' in log for n in cards)
 assert sha(folder/(k+'.fbx'))==sha(hq/'Assets'/k/(k+'.fbx'))
 archive=folder/(k+'.zip')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
  for parent in [hq/'Assets'/k,hq/'Packages',hq/'ProjectSettings']:
   for f in sorted(parent.rglob('*')):
    if f.is_file():
     if f.name=='EditorBuildSettings.asset':
      content=re.sub(r'  - enabled: 1\n    path: Assets/(?!'+k+r'/)[^\n]+\n    guid: [^\n]+\n','',f.read_text())
      z.writestr(f.relative_to(hq).as_posix(),content)
     else:z.write(f,f.relative_to(hq))
  for f in ('Assets/'+k+'.meta','Assets/Editor.meta','Assets/Editor/BuildingViewer.cs','Assets/Editor/BuildingViewer.cs.meta'):z.write(hq/f,f)
 with zipfile.ZipFile(archive) as z:
  assert not z.testzip() and f'Assets/{k}/{k}.unity' in z.namelist()
  assert z.read('ProjectSettings/EditorBuildSettings.asset').count(b'path: Assets/')==1
 def add(role,file,kind,subject,sources):
  link=dict(id='look02_'+subject+'_'+role,version='02',sha256=sha(file))
  if kind=='image':
   with Image.open(file) as im: assert min(ImageStat.Stat(im.convert('RGB')).stddev)>6
  reg['assets'].append(dict(**link,category='背景',subject=subject,slot='geometry' if kind=='geometry' else 'source',kind=kind,status='candidate',title=b['title']+' · '+subject+' · '+role,path=file.as_posix(),sources=sources))
  return link
 refs=[reg['environments'][c]['master'] for c in cards]
 b.update(blender=add('blend',folder/(k+'.blend'),'geometry',k,refs),unity=add('archive',archive,'archive',k,refs),overview=add('overview',folder/'overview.png','image',k,refs),renders={})
 for c in cards:
  v=reg['environments'][c];v['blender']=b['blender'];v['limitations']='多机位材质试拍，造像背面、房间连接与外壳含推定，未作实测校准。'
 for c in ('palace palacereverse palaceincense hallway' if k=='shuiyue' else 'hall inn loft').split():
  assert 'VERIFIED '+c+' ' in log
  target=folder/(c+'_unity.png');shutil.copyfile(hq/(c+'.png'),target)
  master=[reg['environments'][c]['master']]
  b['renders'][c]=dict(before=add('before',D/k/(c+'.png'),'image',c,master),blender=add('cycles',folder/(c+'.png'),'image',c,master+[b['blender']]),unity=add('unity',target,'image',c,master+[b['unity']]))
r=Registry.model_validate(reg)
for a in r.assets:
 if a.id.startswith('look02_'):verify_file(root,a)
assert sha(regpath)==prev
save(regpath,reg)
p=d/'_internal/asset_acceptance.json';report=read(p)
report['environments']=[dict(id=k,title=v.title,complete=False,fingerprint=fingerprint(v),gaps=v.gaps()) for k,v in r.environments.items()]
save(p,report)
print(len(r.assets))

