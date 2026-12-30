from base import *
from tools.asset_registry import Registry,fingerprint
from tools.scene_assets import EpisodeAssets
import copy
A=d/'_internal/asset_acceptance.json';V=d/'_internal/environment_surveys.json'
files=[regpath,sel,A,V];before=list(map(sha,files))
proof=read(V);audit=read(A)
assert 'area' not in reg['environments']['palace']
areas=[
 ('主供殿','palace palacereverse palaceincense'),('清泉室','clearwell poolside'),('丹房','pill pillclose'),('宫门','stonegate morning'),
 ('长桥与莲池','lotuslake bridgeback lotusclose'),('桥头广场','courtyard stonepair'),('渡叶水道','mazeleaf leafboard leafride leafturn'),('石桩阵','mazepost lotusmaze'),('洞天花径','forest spark'),('鱼棚','fish shelf'),('酱摊','sauce jar'),('病室','map173'),('林家堡前厅与西厢','map120'),('客栈外观','inn'),('楼上回廊','loft'),('河口民居内室','shrine'),('后园','env-7f754d4f113e'),('擂台','ring'),('韩家药院','map160'),('玉佛寺大殿','map184'),('桥头山门','map176'),('石堤','wharf'),('码头','pier'),('甬道','hallway'),('侧室','vow'),('药铺','medicine'),('河岸民居','map150'),('林间与钓点','map165'),('墓室','map214'),('石阶','map208'),('莲池入口','mazestart'),('八角阵台','guardianward'),('树桩水畔','willow'),('洞口','map125'),('蛇妖洞府','map142'),('岔道','map129')]
for key,h in reg['environments'].items():
 h.update(area=key,areaTitle=h['title'])
 for title,ids in areas:
  if key in ids.split():h.update(area=ids.split()[0],areaTitle=title)
for k,b in reg['buildings'].items():
 if b['site'] not in ['shuiyue','yuhang']:continue
 old=assets[b['blender']['id']]
 f=art/'_internal/instances'/k/(k+'.blend')
 a=copy.deepcopy(old);a.update(subject=k,id='instance686_'+k,version='115',title=b['title']+' · '+b['state']+' · 实例工程',path=f.as_posix(),sha256=sha(f))
 a['sources']=[s for s in a['sources'] if assets[s['id']]['kind']!='geometry']+[copy.deepcopy(b['blender'])]
 reg['assets'].append(a)
 ref={n:a[n] for n in ('id','version','sha256')}
 layout=assets[b['layout']['id']]
 layout['sources']=[ref if z==b['blender'] else z for z in layout['sources']]
 b['blender']=ref
 for card in b['cameras']:
  e=reg['environments'][card];state=e if k==e['instance'] else e['variants'][k]
  state['blender']=ref
  row=proof.get(k+'/'+card)
  if row and any(s['sha256']==row['hash'] for s in old['sources']):row['hash']=ref['sha256']
for scene in doc['scenes'].values():
 for use in [scene['stage'],*scene.get('cuts',{}).values()]:
  use['blender']=reg['buildings'][use['instance']]['blender']
active={b['blender']['id'] for b in reg['buildings'].values()}
retired=[]
for a in reg['assets']:
 if a['kind']=='geometry' and a['path'].endswith('.blend') and a['status']=='candidate' and a['id'] not in active and a['category']=='背景':
  a['status']='retired';retired.append(a['id'])
r=Registry.model_validate(reg);q=EpisodeAssets.model_validate(doc)
for sc in q.scenes.values():
 for shot in sc.shots:
  _,b=sc.unit(shot.id)
  assert r.environments[shot.environment.home].select(b.instance).blender==b.blender
for item in audit['environments']:
 h=r.environments[item['id']];item.update(fingerprint=fingerprint(h),gaps=h.gaps(),complete=False)
 for v in item.get('variants',[]):
  s=h.select(v['instance']);v.update(fingerprint=fingerprint(s),gaps=s.gaps(),complete=False)
print('areas',len(set((h.instance,h.area) for h in r.environments.values())),len(retired),'retired',len(reg['assets']),sum(row['hash']!=r.buildings[k.split('/')[0]].blender.sha256 for k,row in proof.items()))
if before!=list(map(sha,files)):raise RuntimeError('changed')
for file,new in zip(files,[reg,doc,audit,proof]):
 save(w/('before686_'+file.name),read(file));save(file,new)

