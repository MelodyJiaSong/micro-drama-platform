"""同步两套客栈实例的不可变文件，保留审核来源和现有镜头素材。候选发布与独立验收分开。"""
from pathlib import Path
import sys,json,hashlib,collections,re
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'episodes/ep01/_internal/input_completion'))
from base import *
from tools import asset_registry as ar,scene_assets as sa
from tools.service_request import RequestLog
R=art/'_internal/bed689';rev=sys.argv[1];m=R/rev
assert re.fullmatch('m[1-9][0-9]+',rev)
treepath=d/ar.SPACES;surveyfile=d/'_internal/environment_surveys.json';bookfile=art/'_internal/continuity.json'
tree=read(treepath);n=tree['nodes'];survey=read(surveyfile);book=read(bookfile)
cards=next(g['cards']for g in book['groups']if g['id']=='sets')
files={regpath:reg,treepath:tree,sel:doc,surveyfile:survey,bookfile:book}
initial={f:sha(f)for f in files}
assert all(read(f)==data for f,data in files.items())
def encode(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8')
def link(a):return {k:a[k]for k in ('id','version','sha256')}
added=[];removed=[]
def put(id,path,subject,title,kind,sources,status='candidate',**more):
 assert id not in assets,id
 row=dict(id=id,version='119',sha256=sha(path),title=title,subject=subject,kind=kind,category='背景',status=status,slot=kind if kind!='image' else 'alternate',path=path.as_posix(),sources=sources,**more)
 assets[id]=row;reg['assets'].append(row);added.append(id)
 return link(row)
def retire(old):
 a=assets[old['id']]
 assert a['status']in('source','candidate') and link(a)==old,old
 removed.append(a['id']);a['status']='retired'
def freeze(path,row):
 if not path.exists():save(path,row)
 assert read(path)==row,path
events=ar.photo_events(RequestLog((R/'photos/v3/front.png').resolve()).path)
requests={Path(v['request']['target']):i for i,v in events.items()if v.get('request',{}).get('target') and v.get('result',{}).get('response',{}).get('returncode')==0}
labels=['正向','反向','侧向','广角空间总览','俯视布局']
photos=read(m/'selection.json');envs=reg['environments']
mods=[];layout=read(m/'yuhang_layout.json')
specs={'bed':'用实机的主通道、两轴画、偏西红门、两排书架和旧格盘校准空间。书架朝案端齐平，架间 1.076 米。椅面前沿离桌面约 42 厘米。床脚与书案两处共四扇格窗均可外推。床边暗板下接柴房。','store':'门内回望为横向折廊。西北六档劈柴上铺短板，灰褐格纹物单独放在平地，西墙两组陶坛分别为八只和三只，东墙顺斜向步道退码。灰褐物用途未确定，攀爬为布景设计。'}
for card in ('bed','store'):
 e=envs[card];space='yuhang.'+card;title=e['title']
 assert e['instance']=='yuhang' and e['status']=='pending' and not e.get('inspection')
 row=next(r for r in cards if r['id']==card)
 views={}
 for label,src in zip(labels,photos[card],strict=True):
  file=R/src;old=e['views'][label]
  if assets[old['id']]['path']==file.as_posix():
   assert sha(file)==old['sha256']
   views[label]=old
  else:
   retire(old)
   with Image.open(file) as im:width,height=im.size
   info=dict(provider='codex_imagegen',operation='image_gen',requestId=requests[file.resolve()],instance='yuhang',view=label,width=width,height=height)
   views[label]=put(card+'690_'+file.stem,file,card,title+' · '+label,'image',[views['正向']] if views else [],'source',photo=info)
 if card=='bed':assert views['正向']==e['master']
 e.update(views=views,master=views['正向'],anchors=list(layout[card]['anchors']))
 n[space]['built']=specs[card]
 row.update(summary=n[space]['observed']+' '+specs[card],images=[dict(label=title+' · '+label,path=assets[q['id']]['path'])for label,q in views.items()])
 prev=n[space]['modules'];assert len(prev)==1 and prev[0]['id']==card+'_module689'
 retire(prev[0])
 mod=put(card+'_module690',m/(card+'_module689.blend'),space,title+' · 联动构件','geometry',[])
 n[space]['modules']=[mod];mods.append(mod)
site=read(R/'m9/site.json')
assert all(f['sha256']==sha(Path(f['path'])) for f in site['reference'])
assert all(frame==n[key]['placement']for key,frame in site['frames'].items())
projects=[];proofs=[]
for it,k in enumerate(('yuhang','yuhang_after')):
 b=reg['buildings'][k];previous=b['blender'];oldplan=b['layout']
 assert previous['id']=='inn689_'+k
 old=assets[previous['id']];oldmap=assets[oldplan['id']]
 # Both versions originate directly from the preserved 688 building and plan.
 base3d=next(x for x in old['sources']if x['id']=='inn688_'+k)
 basemap=next(x for x in oldmap['sources']if x['id']=='plan688_'+k)
 for src,filename in [(base3d,k+'_688.blend'),(basemap,'layout688.json')]:
  assert src['sha256']==sha(R.parent/'instances'/k/filename)
 title=b['title']+' · '+b['state']
 states={card:(envs[card]if envs[card]['instance']==k else envs[card]['variants'][k])for card in b['cameras']}
 masters=[]
 for target in states.values():
  if target['master']not in masters:masters.append(target['master'])
 blend=put('inn690_'+k,m/(k+'_689.blend'),k,title,'geometry',[base3d,*masters,*mods])
 plan=put('plan690_'+k,m/(k+'_layout.json'),k,title+' · 布局','plan',[blend,basemap])
 projects.append(blend)
 retire(previous);retire(oldplan)
 b.update(blender=blend,layout=plan)
 spatial=n['yuhang']['states'][k]
 assert spatial['project']==spatial['lod']['LOD0']==previous
 retire(spatial['evidence'])
 levels={'LOD0':blend};ld=read(m/'lod'/(k+'.json'))
 assert ld['source']==blend['sha256']
 for entry in ld['levels']:
  i='LOD'+str(entry['level']);retire(spatial['lod'][i])
  lvl=put('lod690_'+k+'_'+i,m/'lod'/(k+'_'+i+'.glb'),k,title+' · '+i,'geometry',[blend])
  assert lvl['sha256']==entry['sha256']and entry['maxError']<.001
  levels[i]=lvl
 proof=put('lod690_'+k,m/'lod'/(k+'.json'),k,title+' · 轻量模型回读','plan',list(levels.values()))
 spatial.update(project=blend,lod=levels,evidence=proof)
 extent=read(m/(k+'_extent.json'));prior=site['buildings'][it]
 assert previous['sha256']==prior['blender']
 assert all(extent[q]==prior[q] for q in ('site','main','yard','threshold','jamb'))
 assert extent['blender']==blend['sha256']
 site['buildings'][it]=extent
 checks=read(m/(k+'_measure.json'));sweep=read(m/(k+'_clearance.json'));details=read(m/(k+'_details.json'))
 assert blend['sha256']==checks['project']==sweep['project']==details['project']and checks['layout']==plan['sha256']
 assert not (checks['narrow'] or checks['store']['narrow'] or checks['issues'] or sweep['contactErrors'] or sweep['examples']or details['intersections'])
 assert sorted(x[2]for x in checks['library']if x[1])==sorted(x['sha256']for x in mods)
 for suffix,text in [('measure','走位与开合'),('clearance','攀爬净空'),('details','端点、座距和开窗')]:
  if suffix!='details':retire(link(assets[suffix+'689_'+k]))
  proofs.append(put(suffix+'690_'+k,m/(k+'_'+suffix+'.json'),k,title+' · '+text,'plan',[blend,plan,*mods]))
 for c,env in states.items():
  assert env['blender']==previous and env['layout']==oldplan and not env.get('inspection')
  env.update(blender=blend,layout=plan)
  key=k+'/'+c
  if key in survey:
   assert survey[key]['hash']==previous['sha256']
   survey[key]['hash']=blend['sha256']
   if c in specs:survey[key]['note']=n['yuhang.'+c]['observed']+' '+specs[c]
freeze(m/'site.json',site)
p=next(p for p in tree['passages'] if p['start']=='yuhang.bed'and p['end']=='yuhang.store')
retire(p['evidence']);data=read(R/'m9/hatch_alignment.json')
assert all(data[k]==v for k,v in p.items() if k!='evidence')
assert site['opening']==[round(a+b,6)for a,b in zip(data['origin'],site['blenderToWorld'])]
data.update(projects=projects,checks=proofs)
freeze(m/'hatch_alignment.json',data)
p['evidence']=put('through690',m/'hatch_alignment.json','yuhang','逍遥卧房至柴房 · 竖向开口','plan',[*projects,*proofs])
for sc in scenes.values():
 for use in [sc['stage'],*sc.get('cuts',{}).values()]:
  if use['instance']in ('yuhang','yuhang_after'):
   assert use['blender']['id']=='inn689_'+use['instance']
   use['blender']=reg['buildings'][use['instance']]['blender']
r=ar.Registry.model_validate(reg);q=sa.EpisodeAssets.model_validate(doc)
r._spatial=ar.SpatialCatalog.model_validate(tree);r._space_ids=r._spatial.validate_assets(r)
for a in r.assets:
 if a.id in added:ar.verify_file(root,a)
coverage=[sa.shot_space(r,sc,shot)for sc in q.scenes.values()for shot in sc.shots]
assert len(coverage)==885 and all(coverage) and coverage.count('yuhang.bed')==42 and 'yuhang.store'not in coverage
assert all(initial[f]==sha(f)for f in files)
print('VERIFY',len(scenes),len(coverage),'assets',len(added),'retire',len(removed))
print(collections.Counter(k for k in coverage if k.startswith('yuhang.')))
if '--apply'in sys.argv:
 backup=R/('before_'+rev)
 backup.mkdir(exist_ok=False);(backup/'.gitignore').write_text('*\n','utf8')
 for f in files:(backup/f.name).write_bytes(f.read_bytes())
 swapped=[]
 def atomic(f,v):
  t=f.with_name(f.name+'.swap690')
  with t.open('xb')as out:out.write(v)
  t.replace(f)
 try:
  for f,data in files.items():
   assert sha(f)==initial[f],f
   atomic(f,encode(data));swapped.append(f)
  loaded=ar.registry(d);fresh=sa.load(ep)
  for key,sc in fresh.scenes.items():
   sa.check_sheet(ep,key,sc)
   for shot in sc.shots:sa.shot_space(loaded,sc,shot)
  save(backup/'files.json',{f.as_posix():[initial[f],sha(f)] for f in files})
  print('COMMITTED TO DISK',len(files))
 except BaseException:
  for f in reversed(swapped):
   if f.read_bytes()==encode(files[f]):atomic(f,(backup/f.name).read_bytes())
  raise
