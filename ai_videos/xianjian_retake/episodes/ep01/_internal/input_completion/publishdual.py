from inventory import *
from tools.asset_registry import Registry,verify_file,fingerprint
from tools.scene_assets import validate_dual_files
from zipfile import ZipFile,ZIP_STORED
from PIL import Image,ImageStat
import shutil
lab=Path('C:/workspace/XianjianEnvironmentLab')
directory=art/'_internal/environment_lab'
data=read(directory/'index.json')['rows']
cont=art/'_internal/continuity.json'
original=sha(regpath),sha(cont)
book=read(cont)
cards={c['id']:c for g in book['groups'] if g.get('kind')=='background' for c in g['cards']}
assert set(cards)=={r['id'] for r in data}
cam="X +0.18 · Y +0.20 · Z +0.025 → (0,8,0) · HFOV 67.38° · 1280×720"
def link(a):return {k:a[k] for k in ('id','version','sha256')}
def record(f,slot,kind,suffix,sources):
 id='lab_'+key+'_'+suffix
 a=dict(id=id,subject=key,title=r['title']+' · '+suffix,category='背景',variant='lab01',status='candidate',slot=slot,kind=kind,path=f.as_posix(),version='01',sha256=sha(f),sources=sources)
 if id in assets:assert a==assets[id]
 else:assets[id]=a;reg['assets'].append(a)
 return link(a)
count=0;incomplete=[]
for r in data:
 key=r['id'];c=cards[key];folder=directory/key;proj=lab/'Assets/Matched'/key
 dst=folder/'unity.zip';master=Path(r['src']).relative_to(root)
 assert sha(master)==r['sha256']==sha(proj/'master.png')
 if not dst.exists():
  with ZipFile(dst,'w',compression=ZIP_STORED) as bundle:
   for f in [*proj.iterdir(),lab/'ProjectSettings/ProjectVersion.txt',lab/'Packages/manifest.json',lab/'ProjectSettings/ProjectSettings.asset',lab/'Assets/Editor/Lab.cs']:
    bundle.write(f,f.relative_to(lab).as_posix())
 with ZipFile(dst) as packed:
  assert packed.testzip() is None and any(p.endswith('/Set.unity') for p in packed.namelist())
 mf=folder/'unity.json'
 save(mf,dict(master=r['sha256'],archive=sha(dst),camera=cam,meshSha256=sha(folder/'mesh.f32'),editor='6000.7.1f1',scene='Assets/Matched/'+key+'/Set.unity'))
 if key not in reg['environments']:
  m=record(master,'alternate','image','master',[])
  reg['environments'][key]=dict(card=key,deck=r['deck'],title=c['name'],master=m,status='pending',materials=[],anchors=[],views={},blender=None,simulation='待建',limitations='缺少实测')
  c['images'].sort(key=lambda x:x['path']!=master.as_posix())
 env=reg['environments'][key]
 assert env['master']['sha256']==r['sha256'] and c['images'][0]['path']==master.as_posix()
 studio=(folder/'oblique.png').exists() and (folder/'cycles.png').exists()
 bfile=folder/('studio.blend' if studio else 'surface.blend')
 img=folder/('cycles.png' if studio else 'blender.png')
 inspect=folder/('oblique.png' if studio else 'inspection.png')
 if not (bfile.exists() and img.exists() and inspect.exists()):incomplete.append(key);continue
 for f in (img,inspect,folder/'unity2.png'):
  with Image.open(f) as pic:
   assert pic.size==((800,450) if f==inspect else (1280,720))
   assert max(ImageStat.Stat(pic).stddev)>3,(key,f)
 source=[env['master']]
 def asset(file,slot,kind,role):return record(file,slot,kind,role,source)
 project=asset(bfile,'geometry','geometry','blender')
 if not env.get('blender'):env.update(simulation='粗模',limitations='单图估深，仅覆盖母图可见表面。尺度未实测，侧后方和遮挡区域未建模；斜视图仅供检查，不充当独立反打。',blender=project)
 env.update(comparison=dict(blenderProject=project,master=env['master'],blenderRender=asset(img,'alternate','image','cycles'),unityRender=asset(folder/'unity2.png','alternate','image','unity'),inspectionView=asset(inspect,'alternate','image','inspection'),unityProject=asset(mf,'plan','plan','unitydata'),meshSha256=sha(folder/'mesh.f32'),camera=cam,geometry='可见面估算',unityVersion='6000.7.1f1',blenderVersion='5.2.3'))
 count+=1
print('dual',count,'not ready',len(incomplete),incomplete[:4],flush=True)
validated=Registry.model_validate(reg)
table={a.id:a for a in validated.assets}
summary=dict(environments=[],characters=[],researchOnly=[])
for k,v in validated.environments.items():
 if v.comparison:
  pair=v.comparison
  for l in [v.master,v.blender,pair.blenderProject,pair.blenderRender,pair.unityRender,pair.inspectionView,pair.unityProject]:verify_file(root,table[l.id])
  validate_dual_files(root,table[pair.unityProject.id],pair)
 summary['environments'].append(dict(id=k,title=v.title,complete=not v.gaps() and v.status=='current',fingerprint=fingerprint(v),gaps=v.gaps()))
for p in validated.packages:
 for slot in ('portrait','views','expressions','card','voice'):
  a=table[getattr(p,slot).id];verify_file(root,a)
  if slot!='voice':
   with Image.open(a.path) as pic:pic.verify()
  else:assert Path(a.path).stat().st_size>1000
 summary['characters'].append(dict(id=p.id,name=p.character,complete=not p.gaps() and p.status=='current',fingerprint=fingerprint(p),gaps=p.gaps()))
for g in book['groups']:
 if g['id']=='npc120':
  for c in g['cards']:
   summary['researchOnly'].append(dict(id=c['id'],name=c['name'],complete=False,reason='游戏原页，未按身份绑定制作包'))
print('characters',len(summary['characters']),'environment',len(summary['environments']),'research',len(summary['researchOnly']),flush=True)
if 'write' in sys.argv:
 assert not incomplete
 assert original==(sha(regpath),sha(cont))
 for f in (cont,regpath):
  b=w/'before_dual'/f.name
  if not b.exists():save(b,read(f))
 save(cont,book);save(regpath,reg);save(d/'_internal/asset_acceptance.json',summary)

