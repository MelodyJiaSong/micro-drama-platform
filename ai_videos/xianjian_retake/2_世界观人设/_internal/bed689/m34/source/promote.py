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
photo_index={Path(a['path']).resolve():a for a in assets.values() if a.get('photo')}
expected={ (R/src).resolve():(card,name) for card,seq in photos.items()for src,name in zip(seq,labels,strict=True)}
primaries={'bed':'v3','store':'store6','sickbed':'sick4'}
superseded={}
slot_names=dict(zip(['front','reverse','side','wide','plan'],labels))
def origin(path,card):
 path=path.resolve()
 if path in photo_index:
  row=photo_index[path]
  assert row['status'] in ('source','candidate') and row['sha256']==sha(path)
  ar.verify_file(root,ar.Asset.model_validate(row))
  if row['subject']!=card:
   assert row['id']=='hd114_yuhang_hall_front'and card=='store'
   # Source-only witness of visible space through the door. No inspection/sign-off is implied.
   row['status']='source'
  return link(row)
 assert path.is_relative_to((R/'photos').resolve())
 key=requests[path];refs=events[key]['request']['request']['references']
 links=[origin(Path(u['path']),card)for u in refs]
 assert [q['sha256']for q in links]==[u['sha256']for u in refs]
 name=slot_names[path.stem];selected=path in expected
 if selected:assert expected[path]==(card,name)
 with Image.open(path)as im:width,height=im.size
 info=dict(provider='codex_imagegen',operation='image_gen',requestId=key,instance='yuhang',view=name,width=width,height=height)
 if links:
  baseline=origin(R/'photos'/primaries.get(card,card+'1')/'front.png',card)
  if links!=[baseline]or name=='正向':info['basis']=baseline
 id=card+'690_'+(''if selected else path.parent.name+'_')+path.stem
 ptr=put(id,path.relative_to(root.resolve()),card,envs[card]['title']+' · '+(''if selected else '改稿来源 · ')+name,'image',links,'source',photo=info)
 photo_index[path]=assets[id]
 return ptr
specs={'bed':'用实机的主通道、两轴画、偏西红门、两排书架和旧格盘校准空间。书架朝案端齐平，架间 1.076 米。椅面前沿离桌面约 42 厘米。床后为连续木墙，第一组窗框在床尾向东约 31 厘米。床脚及书案两组格窗共四扇，均可外推。床边暗板下接柴房。','store':'从南门看出去是大堂北席和黑陶壶。西边是李大娘卧房和上楼木梯。西北六档劈柴上铺短板，灰褐格纹物单独放在平地，西墙两组陶坛分别为八只和三只，东墙顺斜向步道退码。灰褐物用途未确定，攀爬为布景设计。'}
for card in photos:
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
   views[label]=origin(file,card)
   superseded[old['id']]=old
 # The image-generation basis is immutable audit evidence. The editable environment
 # pointer must always point at the currently selected front, not that early draft.
 e['master']=views['正向']
 e.update(views=views,anchors=list(layout[card]['anchors']))
 if card in specs:n[space]['built']=specs[card]
 if card in specs:row['summary']=n[space]['observed']+' '+n[space]['built']
 row.update(images=[dict(label=title+' · '+label,path=assets[q['id']]['path'])for label,q in views.items()])
 if card not in ('bed','store'):continue
 prev=n[space]['modules'];assert len(prev)==1 and prev[0]['id']==card+'_module689'
 retire(prev[0])
 mod=put(card+'_module690',m/(card+'_module689.blend'),space,title+' · 联动构件','geometry',[])
 n[space]['modules']=[mod];mods.append(mod)

# A state image always starts with the exact same angle in the current base set.
# The per-state front receipt supplies the second source for the remaining views.
variants=read(m/'variants.json')
assert set(variants)=={'yuhang_after'}
for instance,group in variants.items():
 assert set(group)==set(reg['buildings'][instance]['cameras'])
 for card,seq in group.items():
  home=envs[card];alt=home['variants'][instance]
  assert home['instance']=='yuhang' and alt['status']=='pending' and not alt.get('inspection')
  chosen={(R/src).resolve():name for name,src in zip(labels,seq,strict=True)}
  assert len(chosen)==5
  ref0=(R/'photos'/(card+'After1')/'front.png').resolve()
  producing=set()
  def after_origin(path):
   path=path.resolve()
   assert path.is_relative_to((R/'photos').resolve()) and path not in producing
   assert re.fullmatch(card+'After[1-9][0-9]*',path.parent.name),path
   if path in photo_index:
    row=photo_index[path]
    assert row['photo']['instance']==instance and row['subject']==card and row['sha256']==sha(path)
    return link(row)
   producing.add(path)
   name=slot_names[path.stem];key=requests[path];refs=events[key]['request']['request']['references']
   assert name==chosen.get(path,name)
   base=home['views'][name];asset=assets[base['id']]
   assert refs and Path(refs[0]['path']).resolve()==Path(asset['path']).resolve() and refs[0]['sha256']==base['sha256']
   links=[base]+[after_origin(Path(t['path']))for t in refs[1:]]
   assert [q['sha256']for q in links]==[u['sha256']for u in refs]
   with Image.open(path)as im:width,height=im.size
   info=dict(provider='codex_imagegen',operation='image_gen',requestId=key,instance=instance,view=name,
    width=width,height=height,stateSource=base)
   if path==ref0:
    assert name=='正向'and len(links)==1
   else:
    rootpic=after_origin(ref0)
    assert len(links)>=2 and all(q==rootpic or assets[q['id']]['photo'].get('basis')==rootpic for q in links[1:])
    info['basis']=rootpic
   code=card+'_after694_'+(''if path in chosen else path.parent.name+'_')+path.stem
   ptr=put(code,path.relative_to(root.resolve()),card,home['title']+' · 事后 · '+(''if path in chosen else '改稿来源 · ')+name,
           'image',links,'source',photo=info)
   photo_index[path]=assets[code];producing.remove(path)
   return ptr
  refs_by_angle={name:after_origin(path)for path,name in chosen.items()}
  for old in alt['views'].values():superseded[old['id']]=old
  alt.update(views=refs_by_angle,master=refs_by_angle['正向'])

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
 assert extent['site']==prior['site'] and extent['threshold']==[3.4,-12.5,0.]
 assert extent['blender']==blend['sha256']
 site['buildings'][it]=extent
 checks=read(m/(k+'_measure.json'));sweep=read(m/(k+'_clearance.json'));details=read(m/(k+'_details.json'))
 assert blend['sha256']==checks['project']==sweep['project']==details['project']and checks['layout']==plan['sha256']
 assert not (checks['narrow'] or checks['store']['narrow'] or checks['issues'] or sweep['contactErrors'] or sweep['examples']or details['intersections'])
 assert sorted(x[2]for x in checks['library']if x[1])==sorted(x['sha256']for x in mods)
 for suffix,text in [('measure','走位与开合'),('clearance','攀爬净空'),('details','端点、座距和开窗')]:
  if suffix!='details':retire(link(assets[suffix+'689_'+k]))
  proofs.append(put(suffix+'690_'+k,m/(k+'_'+suffix+'.json'),k,title+' · '+text,'plan',[blend,plan,*mods]))
 walked=read(m/(k+'_through.json'))
 assert walked['project']==blend['sha256']and walked['layout']==plan['sha256']
 proofs.append(put('threshold691_'+k,m/(k+'_through.json'),k,title+' · 门槛与跨层通路','plan',[blend,plan,*mods]))
 maps=read(m/(k+'_layout.json'))
 for c,env in states.items():
  assert c in maps
  env.update(anchors=list(maps[c]['anchors']),materials=maps[c]['materials'])
  assert env['blender']==previous and env['layout']==oldplan and not env.get('inspection')
  env.update(blender=blend,layout=plan)
  key=k+'/'+c
  if key in survey:
   assert survey[key]['hash']==previous['sha256']
   survey[key]['hash']=blend['sha256']
   if c in specs:survey[key]['note']=n['yuhang.'+c]['observed']+' '+specs[c]
# Keep pinned historical masters, active view roots, plus sources of still referenced images.
# Retire dependent revisions first, then unreferenced originals. Never remove historical files.
pinned={u['id']for home in envs.values() for target in [home,*home.get('variants',{}).values()]for u in [target['master'],*target['views'].values()]}
while True:
 parents={s['id']for a in assets.values()if a['status']!='retired'for s in a['sources']}
 dropped=set(superseded)-pinned-parents
 if not dropped:break
 for code in sorted(dropped):retire(superseded.pop(code))
from spatial691 import apply_site
site_ref=apply_site(tree,site,m,R,read,sha,put,freeze,projects,proofs,survey,cards)
p=next(p for p in tree['passages'] if p['start']=='yuhang.bed'and p['end']=='yuhang.store')
retire(p['evidence']);data=read(R/'m9/hatch_alignment.json')
assert all(data[k]==v for k,v in p.items() if k!='evidence')
assert site['opening']==[round(a+b,6)for a,b in zip(data['origin'],site['blenderToWorld'])]
data.update(projects=projects,checks=proofs,alignment=site_ref)
freeze(m/'hatch_alignment.json',data)
p['evidence']=put('through690',m/'hatch_alignment.json','yuhang','逍遥卧房至柴房 · 竖向开口','plan',[*projects,*proofs,site_ref])
for sc in scenes.values():
 for use in [sc['stage'],*sc.get('cuts',{}).values()]:
  if use['instance']in ('yuhang','yuhang_after'):
   assert use['blender']['id']=='inn689_'+use['instance']
   use['blender']=reg['buildings'][use['instance']]['blender']
# Only change editable asset selectors. No historical take, derived plate or input
# reference is rebound to a different source. A stale derivative remains blocked.
folder=ep/'_internal/scene_shots'
indexfile=folder/'series.json'
index=read(indexfile);initial[indexfile]=sha(indexfile)
bykey={q['part']+'_'+q['id']:q for q in index['scenes']}
changes=[];live=[]
for key,scene in scenes.items():
 if not any(r['instance']in ('yuhang','yuhang_after') for r in [scene['stage'],*scene.get('cuts',{}).values()]):continue
 path=folder/scene['sheet']
 assert path.resolve().is_relative_to(folder.resolve()) and sha(path)==scene['sha256']
 sheet=read(path);refs=sa.board_references(sheet);touched=False;stage=scene['stage']
 for item in scene['shots']:
  sid=item['id'];stage=scene.get('cuts',{}).get(sid,stage)
  use=item['environment'];card=use['home']
  if stage['instance']not in ('yuhang','yuhang_after') or card not in photos:continue
  state=envs[card] if stage['instance']=='yuhang'else envs[card]['variants'][stage['instance']]
  assert not use.get('production') and state['instance']==stage['instance']
  if use['master']!=state['master']:
   live.append((key,sid,card,use['master']['id'],state['master']['id']))
   use['master']=state['master']
  if sid not in refs:continue
  dest=assets[state['master']['id']]['path']
  if refs[sid]['path']==dest:continue
  assert not sheet.get('takes') and len(sheet['variants'])==1
  board=sheet['variants'][0];assert board['id']=='board' and not board['adopted']and not board['reviewed']
  changes.append((key,sid,refs[sid]['path'],dest))
  refs[sid].update(name=state['title'],path=dest);touched=True
 if touched:
  assert key in bykey and sha(path)==scene['sha256']
  initial[path]=scene['sha256']
  board['backgrounds']=sa.board_backgrounds(refs)
  sheet['revision']=sa.sheet_revision(sheet);bykey[key]['revision']=sheet['revision']
  scene['sha256']=hashlib.sha256(encode(sheet)).hexdigest();files[path]=sheet
if changes:files[indexfile]=index
print('CURRENT',len(live),'selectors',len(changes),'editable board refs',len(files)-5,'changed pages with index')
assert len({f.name for f in files})==len(files)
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
 save(backup/'changes.json',dict(changes=changes,selectors=live))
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
