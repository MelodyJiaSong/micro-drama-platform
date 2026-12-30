from base import *
from tools.asset_registry import Registry,verify_file
import zipfile
ub=Path("C:/workspace/XianjianBuildings")
D=art/'_internal/buildings'
group={'shuiyue':('水月宫','palace palacereverse palaceincense hallway clearwell poolside pill pillclose vow stonegate morning'),'yuhang':('余杭客栈','inn hall loft kitchen lower annex west middle bed sickbed')}
reg['assets']=[a for a in reg['assets'] if '/environment_lab/' not in a['path'] and not a['id'].startswith('building_')]
reg['buildings']={}
for v in reg['environments'].values():
 v.pop('comparison',None)
 v.update(status='pending',simulation='待建',blender=None,limitations='尚未登记共享空间工程。')
for k,(title,names) in group.items():
 fs=D/k; cards=names.split()
 log=(ub/'build.log').read_text('utf8')
 assert 'BUILD_OK '+k in log and all('BUILD_CAM '+n+' ' in log for n in cards)
 archive=fs/(k+'.zip')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
  for parent in [ub/'Assets'/k,ub/'Packages',ub/'ProjectSettings']:
   for f in sorted(parent.rglob('*')):
    if f.is_file():z.write(f,f.relative_to(ub))
  z.write(ub/'Assets'/(k+'.meta'),'Assets/'+k+'.meta')
 with zipfile.ZipFile(archive) as z:assert not z.testzip() and f'Assets/{k}/{k}.unity' in z.namelist()
 def create(f,kind):
  link=dict(id='building_'+k+'_'+kind,version='01',sha256=sha(f))
  reg['assets'].append(dict(**link,category='背景',subject=k,slot='geometry' if kind=='geometry' else 'source',kind=kind,status='candidate',title=title+' · '+kind,path=f.as_posix(),sources=[reg['environments'][a]['master'] for a in cards]))
  return link
 b=reg['buildings'][k]=dict(title=title,cameras={n:n for n in cards},blender=create(fs/(k+'.blend'),'geometry'),unity=create(archive,'archive'),overview=create(fs/'overview.png','image'))
 for n in cards:reg['environments'][n].update(blender=b['blender'],simulation='粗模',limitations='房间连接及外壳为推定，陈设、光照与材质待校准。')
r=Registry.model_validate(reg)
for a in r.assets:
 if a.id.startswith('building_') or any(e.master.id==a.id for e in r.environments.values()):verify_file(root,a)
assert 'environment_lab/' not in json.dumps(reg)
save(regpath,reg)
print(len(r.environments),len(r.assets),len(r.buildings))
