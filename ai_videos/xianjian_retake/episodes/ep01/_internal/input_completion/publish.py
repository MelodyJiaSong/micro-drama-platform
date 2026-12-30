from script import *
from cue import adjust
from tools.visual_usage import VisualUsage
from tools.preview_handoff import check
mapping=read(w/'mapping.json')
policy_path=ep/'_internal/reference_use.json'
use={'plate':('场景主图','取本机位的空景、材质与透视，保留固定物位置，曝光按光线栏。'),
'overhead':('机位俯视图','上北下南，彩色标志对应图例中的人物，尖角为面向，红色为相机及视野；只取空间关系，标志、图例和字均不入画。'),
'blocking':('带景位置图','在同一背景上只取第零秒的位置、尺度、朝向与遮挡，几何标记不入画，颜色与服饰无关。'),
'card':('整张定妆卡','仅一位角色，多角度与特写均为同一个人。取定妆、发型、体态与服装；表情从左到右开心、悲伤、愤怒。不要复制底色、站姿或拼版。'),
'voice':('人物声样','只取本人音色、年龄与发声位置，不复述声样内容，严格按台词逐字说。')}
def group(k,pick,r,t,q,rows):
 props=[assets[x['id']] for x in pick['references'] if assets[x['id']]['slot']=='prop']
 if props:r['props']=[a['title'] for a in props]
 if r['key']=='s37_st5':r['detail']=r['detail'].split('借用本批')[0]
 if r['key']=='s37_st25':r['detail']=r['detail'].replace('白光为后期合成。','白光只照亮相邻石面。')
 spec,contacts=describe(r,t)
 ids=mapping[k][r['id']];geo=assets[ids[-1]];refs=[];counts=collections.Counter()
 def attach(key):
  asset=assets[key];slot=asset['slot'];kind=asset['kind'];name=asset.get('character');path=Path(asset['path'])
  counts[kind]+=1;role,usage=use[slot] if slot!='prop' else ('道具 · '+asset['title'],asset['title']+'只参照器形、尺寸比例、材质和磨损，示例背景不入画。只在动作需要时出现，不遮挡人物面部。')
  refs.append(dict(asset=key,assetVersion=asset['version'],slot=slot,kind=kind,character=name,path=asset['path'],name=path.name,sha256=asset['sha256'],bytes=path.stat().st_size,tag='@'+KINDS[kind]+str(counts[kind]),role=role+' · '+(name or r['place']),usage=(name or '')+usage,referenceUse='generation-reference',purpose=PURPOSE[slot],emotions=['开心','悲伤','愤怒'] if slot=='card' else []))
 for key in ids[:3]:attach(key)
 for actor in r['actors']:attach(packs[actor['pid']]['card']['id'])
 for prop in props:attach(prop['id'])
 for name in r['speakers']:attach(packs[pick['characterPackages'][name]]['voice']['id'])
 prefix,bodies,suffix=render(spec,Uploads(inputs=refs))
 file=q/(spec.id+'.txt');file.write_bytes('\n'.join([prefix,*bodies,suffix]).encode())
 local=Path(geo['path']).parent/(r['id']+'.png')
 overhead=dict(path=local.as_posix(),name=local.name,kind='image',bytes=local.stat().st_size,sha256=sha(local),tag='俯视核对',referenceUse='preview-only',role='俯视图 · 仅本地核对')
 staging=dict(key=r['key'],camera=r['id'].upper(),view=refs[2]['tag'],positions=spec.shots[0].positions,contacts=contacts,changes=transitions.get(r['key'],{}))
 shot=dict(item=r['num'],text=bodies[0],part=r['part'],characterPackages=pick['characterPackages'],overhead=overhead,staging=staging,inputViews=dict(zip(['plate','camera','figures'],[f['sha256'] for f in refs])))
 same=[s for s in rows if s['source']==r['source']]
 master=dict(tag=refs[0]['tag'],view=r['id'],views={s['id']:assets[mapping[k][s['id']][0]]['sha256'] for s in same},anchors=sorted({v for s in same for v in s['anchors']}),layoutSha256=geo['sha256'])
 space=dict(place=k+'_'+assets[ids[0]]['sources'][0]['sha256'][:14],layout=geo['path'],sha256=geo['sha256'],mode='image',master=master)
 return dict(id=spec.id,title=r['title'],seconds=spec.seconds,inputs=refs,shots=[shot],prefix=prefix,suffix=suffix,promptSpec=spec.model_dump(),promptPath=file.as_posix(),promptSha256=sha(file),space=space)
def publish(k):
 sc=scenes[k];sid=k.split('_')[-1]
 binding=ep/'_internal/scene_reviews'/k/'shot_inputs.json'
 if binding.exists() and 'refresh' not in sys.argv:
  if k not in read(w/'revised.json'):return 'bound'
  prior=read(Path(read(binding)['source']))
  if prior['seedance']['groups'][0]['space']['sha256']==assets[next(iter(mapping[k].values()))[-1]]['sha256']:return 'bound'
 if any(a['unresolved'] for a in sc['shots']):return 'unresolved'
 if any(packs[pid]['status']!='current' for a in sc['shots'] for pid in a['characterPackages'].values()):return 'waiting'
 q=ep/'previews'/('inputs_'+k);q.mkdir(exist_ok=True)
 rows=read(Path(assets[next(iter(mapping[k].values()))[-1]]['path']).parent/'projection.json');sync=w/'sync'/k;timeline=read(sync/'timeline.json');audio=sync/'source.wav'
 items=[];gs=[]
 for r,pick,t in zip(rows,sc['shots'],timeline,strict=True):
  adjust(r)
  assert r['id']==pick['id']==t['shot'] and {a['name']:a['pid'] for a in r['actors']}.items()<=pick['characterPackages'].items()
  g=group(k,pick,r,t,q,rows);gs.append(g)
  items.append(dict(shot=r['id'],chapter=sid,title=r['title'],key=r['key'],t=t['t'],end=t['end'],image=g['inputs'][2]['path'],subtitle=r['subtitle'],detail=r['detail']))
 h=sha(audio);plan=dict(schemaVersion=VERSION,model='Seedance 2.5',format='16:9 · 720p',cutSha256=h,groups=gs)
 data=dict(title=sc['title'],part=sc['part'],audio=audio.as_posix(),sha256=h,duration=timeline[-1]['end'],items=items,chapters=[dict(id=sid,title=sc['title'],t=0)],seedance=plan)
 file=q/'audio_preview.json';view=VisualUsage(root,file.resolve(),data)
 old=sha(policy_path);policy=read(policy_path)
 for _,f in view.uploads:
  if f['kind']!='image':continue
  assert f['sha256'] not in policy['review'],f['path']
  roles=policy['allowed'].setdefault(f['sha256'],[])
  if f['purpose'] not in roles:roles.append(f['purpose'])
  view.files[f['path']].update(referenceUse='generation-reference',purpose=f['purpose'])
 for name,entry in view.files.items():
  if entry['referenceUse']=='preview-only':
   assert entry['sha256'] not in policy['allowed']
   policy['review'].setdefault(entry['sha256'],name)
 plan['visualUsage']=view.files;require_compiled(plan)
 check(data,root,spatial=True,require_schema=True)
 assert old==sha(policy_path)
 save(policy_path,policy)
 VisualUsage(root,file.resolve(),data).check()
 save(file,data)
 save(binding,dict(source=file.as_posix(),sha256=sha(file),requireAssets=True,requireSchema=True,requireSpatialInputs=True))
 return 'new'
if __name__=='__main__':
 stats=collections.Counter()
 for k in mapping:
  if len(sys.argv)>1 and k not in sys.argv and 'all' not in sys.argv:continue
  try:
   state=publish(k);stats[state]+=1
   if state=='new':print(k,state,flush=True)
  except Exception as ex:
   if 'all' not in sys.argv:raise
   print(k,repr(ex)[:220],flush=True);stats['err']+=1
 print(stats)

