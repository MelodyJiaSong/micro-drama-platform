"""同步两套客栈实例的不可变文件，保留审核来源和现有镜头素材。候选发布与独立验收分开。"""
from pathlib import Path
import sys,json,hashlib,collections,re
from PIL import Image
from catalog698 import *
from tools import asset_registry as ar
from tools.service_request import RequestLog
R=art/'_internal/bed689';rev=sys.argv[1];m=R/rev
assert re.fullmatch('m[1-9][0-9]+',rev)
treepath=d/ar.SPACES;surveyfile=d/'_internal/environment_surveys.json';bookfile=art/'_internal/continuity.json'
tree=read(treepath);n=tree['nodes'];survey=read(surveyfile);book=read(bookfile)
cards=next(g['cards']for g in book['groups']if g['id']=='sets')
files={regpath:reg,treepath:tree,surveyfile:survey,bookfile:book}
initial={f:sha(f)for f in files}
assert all(read(f)==data for f,data in files.items())
from patchInn698 import compile_delta,replace_exact,hx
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
 # Distinguish full site, building and long-range proxy. Require geometry
 # read-back including both roof slopes in every exported level.
 levels={'LOD0':blend};ld=read(m/'production_lod'/(k+'.json'))
 assert ld['source']==blend['sha256']
 for entry in ld['levels']:
  i='LOD'+str(entry['level']);retire(spatial['lod'][i])
  lvl=put('lod690_'+k+'_'+i,m/'production_lod'/(k+'_'+i+'.glb'),k,title+' · '+i,'geometry',[blend])
  assert lvl['sha256']==entry['sha256']and entry['maxError']<.001
  assert len(entry['roofSamples'])==80 and 6.95<min(entry['roofSamples'])<=max(entry['roofSamples'])<10.47
  levels[i]=lvl
 proof=put('lod690_'+k,m/'production_lod'/(k+'.json'),k,title+' · 轻量模型回读','plan',list(levels.values()))
 spatial.update(project=blend,lod=levels,evidence=proof)
 extent=read(m/(k+'_fabric.json'));prior=site['buildings'][it]
 assert extent['main']!=extent['yard'] and -14.5 < extent['main'][0][1] < -13.1 and extent['yard'][0][1]<-60
 for level in ld['levels']:
  if level['level']==2:continue
  assert max(abs(h-j) for e,f in zip(level['bounds'],extent['main']) for h,j in zip(e,f))<.55,level['bounds']
 assert all(7<=x<10.5 for x in ld['levels'][2]['roofSamples'])
 assert previous['sha256']==prior['blender']
 assert extent['site']==prior['site'] and extent['threshold']==[3.4,-12.5,0.]
 assert extent['blender']==blend['sha256']
 site['buildings'][it]=extent
 checks=read(m/(k+'_measure.json'));sweep=read(m/(k+'_clearance.json'));details=read(m/(k+'_details.json'))
 assert blend['sha256']==checks['project']==sweep['project']==details['project']and checks['layout']==plan['sha256']
 assert not (checks['narrow'] or checks['store']['narrow'] or checks['issues'] or sweep['contactErrors'] or sweep['examples']or details['intersections'])
 assert sorted(x[2]for x in checks['library']if x[1])==sorted(x['sha256']for x in mods)
 for suffix,text in [('measure','走位与开合'),('clearance','竖向开口与落脚净空'),('details','端点、座距和开窗')]:
  if suffix!='details':retire(link(assets[suffix+'689_'+k]))
  proofs.append(put(suffix+'690_'+k,m/(k+'_'+suffix+'.json'),k,title+' · '+text,'plan',[blend,plan,*mods]))
 walked=read(m/(k+'_through.json'))
 assert walked['project']==blend['sha256']and walked['layout']==plan['sha256']
 proofs.append(put('bounds698_'+k,m/(k+'_envelopes.json'),k,title+' · 主楼与场地边界逐组测量','plan',[blend,plan]))
 proofs.append(put('fixtures698_'+k,m/(k+'_anchors.json'),k,title+' · 锚点与实物几何坐标','plan',[blend,plan]))
 proofs.append(put('threshold691_'+k,m/(k+'_through.json'),k,title+' · 门槛与跨层通路','plan',[blend,plan,*mods]))
 maps=read(m/(k+'_layout.json'))
 calibration={
   'inn':'主楼、庭前井台、晾晒处和巷道均在同一工程内。巷尾以外仅供远景，未推定整个镇子的可行范围。',
   'hall':'逐格复走后按实测入口、前后门和三处茶席校准。楼梯、柜台后方与砖廊使用等身净空复测。',
   'loft':'三间房自西向东与梯头相连。实机以事件在楼层间切换，实体梯段为整楼设计。核对跨门、持盘和落脚点。',
   'lower':'西端补景。游戏复测范围止于相邻厨房。房间内部按实体布景复测，门外接砖廊。',
   'annex':'梯后补景。游戏复测范围止于相邻大堂。房间内部按实体布景复测，门外接梯侧。',
   'sickbed':'按实机门位、卧床、花盆和桌椅关系布置。枕高、床幔和床头方向为写实设计。静态卧姿只验证空间关系。',
   'kitchen':'对照实机的步道、灶台和器物。两组灶、侧板和碗架的尺寸为布景设定。已复测端盘、转身、过槛与探手。',
   'west':'从北廊西端入内。两组窗、立柜、落地棕竹和床区按相对位置校准。靠床开窗为布景设计。',
   'middle':'对照实机门位、桌椅与床的相对位置。复测双向进出、几处转身和袖口经过椅背的最小间隔。'}
 if k=='yuhang_after':
  calibration={x:v+' 变景保留整楼结构，中席倒凳、翻杯和茶水按此实例登记。' for x,v in calibration.items()}
 for c,env in states.items():
  assert c in maps
  env.update(anchors=list(maps[c]['anchors']),materials=maps[c]['materials'])
  if c in calibration:
   env.update(simulation='已校准',limitations=calibration[c]+' 尺寸按布景估算，未验证动态承重。')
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
from spatial729 import apply_site
site_ref=apply_site(tree,site,m,R,read,sha,put,freeze,projects,proofs,survey,cards)
p=next(p for p in tree['passages'] if p['start']=='yuhang.bed'and p['end']=='yuhang.store')
retire(p['evidence']);data=read(R/'m9/hatch_alignment.json')
assert all(data[k]==v for k,v in p.items() if k!='evidence')
assert site['opening']==[round(a+b,6)for a,b in zip(data['origin'],site['blenderToWorld'])]
data.update(projects=projects,checks=proofs,alignment=site_ref)
freeze(m/'hatch_alignment.json',data)
p['evidence']=put('through690',m/'hatch_alignment.json','yuhang','逍遥卧房至柴房 · 竖向开口','plan',[*projects,*proofs,site_ref])
guard(files,treepath,surveyfile,bookfile)
assert len({f.name for f in files})==len(files)
r=ar.Registry.model_validate(reg)
r._spatial=ar.SpatialCatalog.model_validate(tree);r._space_ids=r._spatial.validate_assets(r)
for a in r.assets:
 if a.id in added:ar.verify_file(root,a)
assert all(initial[f]==sha(f)for f in files)
assert len(files)==4 and set(photos)==CARDS
edits={f:compile_delta(f.read_bytes(),data) for f,data in files.items()}
assert all(initial[f]==e['old']and e['patches']>0 for f,(_,e) in edits.items())
print('FIELD PATCHES',{f.name:(q['patches'],q['replacedCharacters'])for f,(_,q) in edits.items()})
print('VERIFY',len(photos),'rooms',len(projects),'instances',len(added),'assets',len(removed),'retired')
if '--apply'in sys.argv:
 backup=R/('before_'+rev)
 backup.mkdir(exist_ok=False);(backup/'.gitignore').write_text('*\n','utf8')
 for f in files:(backup/f.name).write_bytes(f.read_bytes())
 save(backup/'changes.json',dict(added=sorted(added),retired=sorted(removed)))
 swapped=[]
 save(backup/'fields.json',{f.name:q for f,(_,q)in edits.items()})
 assert all(sha(backup/f.name)==initial[f]==sha(f)for f in files)
 try:
  for f,data in files.items():
   assert sha(f)==initial[f],f
   assert all(sha(q)==(edits[q][1]['new'] if q in swapped else initial[q])for q in files)
   replace_exact(f,initial[f],edits[f][0]);swapped.append(f)
  assert all(sha(q)==edits[q][1]['new']for q in files)
  loaded=ar.registry(d)
  assert all(loaded.environments[c].blender.sha256==r.environments[c].blender.sha256 for c in CARDS)
  save(backup/'files.json',{f.as_posix():[initial[f],sha(f)] for f in files})
  print('COMMITTED TO DISK',len(files))
 except BaseException:
  for f in reversed(swapped):
   if sha(f)==edits[f][1]['new']:replace_exact(f,edits[f][1]['new'],(backup/f.name).read_bytes())
  raise
