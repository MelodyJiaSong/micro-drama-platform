from montage import *
from concurrent.futures import ThreadPoolExecutor
from sluice_views import current,stampf
from tools import reference_use
ed=read(stage/'edl.json')
duration=ed['duration']
digest=sha(movie)
audit=read(stage/'qc.json')
primary=[read(t/'ledger'/(u+'.json')) for u in selected]
assert all(r['status']=='stored' and r['path'] in ed['sources'] and r['prompt']==read(pack(r['key'])/'manifest.json')['prompt_sha256'] for r in primary)
assert audit['sha']==digest and audit['peak']<=-1 and not(audit['freeze'] or audit['black'] or audit['silence'])
title='S1 · 木头剑 · 水帘追影 · 起跑新版'
version=release.name; name=movie.name
view=work/('stride_screen_'+digest[:12]+'.json')
first=read(t/'approval.json')
todo=t/'staged';todo.mkdir(exist_ok=True)
def backup(f):
 target=t/'handoff'/f.relative_to(drama)
 if not target.is_file():
  target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,target)
 return target
def locked():
 assert view.is_file()
 x=read(view)
 assert digest in read(root/x['evidence'])['question'] and sha(root/x['evidence'])==x['source']
 assert read(stage/'speechcheck.json')['movie']==digest
 editor=read(stage/'decisions.json')
 assert editor['movie']==digest and editor['director_review']
 return editor
def snapshot():
 package.mkdir(exist_ok=True,parents=True)
 thumbs=package/'frames';thumbs.mkdir(exist_ok=True)
 if (release/'preview.json').is_file():assert read(release/'preview.json')['sha256']==digest
 if not (release/name).exists() or sha(release/name)!=digest:shutil.copy2(movie,release/name)
 assert sha(release/name)==digest
 for item in ['edl.json','mix.json','qc.log','qc.json','zh.srt']:shutil.copy2(stage/item,package/item)
 items=copy.deepcopy(ed['marks'])
 def card(i):
  m=items[i];end=items[i+1]['t'] if i+1<len(items)else duration
  assert m['t']<=m['photoAt']<end
  cue='　'.join(x for l,r,x in ed['subs']if m['t']<=l+.2*(r-l)<end)
  pic=thumbs/(m['shot']+'.webp')
  ffcmd('-y','-ss',round(m['photoAt'],4),'-i',movie,'-map','0:v','-frames:v','1','-quality',93,pic)
  assert pic.stat().st_size>1500
  m.update(end=end,badge=('%.2f 秒'%(end-m['t'])),subtitle=cue,image=rel(pic),note=m['detail'])
 with ThreadPoolExecutor(4)as pool:list(pool.map(card,range(len(items))))
 page=read(previous/'preview.json')
 page.update(title=title,tagline='第一场 · Seedance 720p · 开场两镜重拍 · 导演审看',video=rel(release/name),duration=duration,items=items,version=version,sha256=digest)
 page['links'][0].update(label='上一版 · 水帘追影',href='/episode-preview?path='+rel(previous))
 page['notes']=page['notes'][1:2]
 save(todo/'preview.json',page)
def stage_stills():
 main=read(todo/'preview.json');assert main['sha256']==digest
 photos={m['shot']:m for m in main['items']}
 rows=read(bp);book=read(cc);navi=read(nav);rules=read(reg)
 for f in photos.values():
  path=root/f['image'];h=sha(path)
  assert h not in rules['allowed'];rules['review'][h]=rel(path)
 for doc in [book,navi]:
  item=next(i for i in doc['sceneCuts']if i['id']=='s1')
  assert item['path']in [rel(previous),rel(release)]
  item.update(title=title,path=rel(release))
 groupings={};shots=['st1','st23','st24','st25']
 for m in main['items']:
  if m['shot']=='st2':break
  if m['shot']in shots:key=m['shot'];groupings[key]=[]
  groupings[key].append(m)
 assert list(groupings)==shots
 for shot in rows['scenes'][0]['shots']:
  k=shot['id']
  if k not in shots:continue
  pic=stampf(root/photos[k]['image'])
  shot.update(image=pic,reviewOnly=True)
  for group in shot['generationPacks']:
   group['images']=current(group['key'],group['kind'])['images']
  navi['frameThumbs']['s1/'+k]=pic
  for g in book['groups']:
   for card in g['cards']:
    for pose in card.get('shots',[]):
     if pose.get('scene')=='s1'and pose['shot']==k:pose.update(image=pic['path'],title=k+' · '+shot['point'])
 for path,d in [(cc,book),(bp,rows),(nav,navi),(reg,rules)]:
  backup(path);compact(todo/path.name,d)
 for folder in folders:
  src=folder/'audio_preview.json';page=read(backup(src))
  if folder==entry:page['title']=title
  page['tagline']='开场两镜已重拍，故事板画面只供审看。正片在「5_剪辑」。'
  page['motionStudy']['approved']=True
  page['motionStudy']['description']='本版已用于拍摄。连播含游戏原声。跑步、手臂两条对照为半速，左旧右新。小球仅标记手的位置。'
  for note in page['notes']:
   note['items']=['开场已换为此次实拍截图，卧房沿用上版。白模与故事板的时间以各自播放条为准。' if '故事板静帧沿用' in a else a for a in note['items']]
  seen=[]
  for item in page['items']:
   k=item.get('shot')
   if item.get('chapter')!='s1'or k not in shots:continue
   seen.append(k);events=groupings[k];start=events[0]['t'];dt=events[-1]['end']-start
   frames=[dict(t=round(item['t']+(item['end']-item['t'])*(m['t']-start)/dt,5),image=m['image'],original=m['image'],referenceUse='review-only')for m in events]
   item.update(image=frames[0]['image'],frames=frames,note='本轮实拍截图，仅供审看。'+item['detail'])
   for group in item['referencePacks']:
    group['label']='崖边与追击 · A' if k!='st25'else '洞中与落地 · B'
    live=current(group['key'],group['kind'])
    assert [sha(root/i['path'])for i in group['images']]==[sha(root/i['path'])for i in live['images']]
  assert seen==shots
  compact(todo/(folder.name+'.json'),page)
 print('staged',len(photos),'stills',stamp(),flush=True)
def deliver():
 editor=locked()
 page=read(todo/'preview.json');assert digest==page['sha256']==sha(release/name)
 page['notes'].insert(0,dict(title='开场重拍 · 重点审看',items=editor['notes']))
 page['notes'].append(dict(title='审看说明',items=editor['limitations']))
 for k in ['decisions.json','speechcheck.json']:shutil.copy2(stage/k,package/k)
 save(release/'preview.json',page)
 save(package/'delivery.json',dict(status='pending_director_review',duration=duration,version=version,scope='ep01/s1',sha256=digest,edl_sha256=sha(package/'edl.json'),picture_sources=list(ed['sources']),preflight=rel(t/'ready.json'),producer=rel(s/'montage.py'),audit=rel(t/'ledger'),successful=len(primary),reported_credits=sum(u['credits']for u in primary),failed=[],prior=rel(work/'stride_live_04.json'),additional_review=rel(view),known=editor['limitations']))
 assert read(t/'offline/results.json')['zip']==sha(t/'offline/s1-twin-preview.zip')
 for f in [cc,nav,bp,reg,*(folder/'audio_preview.json' for folder in folders)]:
  replacement=todo/(f.parent.name+'.json' if f.name=='audio_preview.json'else f.name)
  assert sha(f)in[sha(backup(f)),sha(replacement)],f
 for f in [cc,nav,bp,reg,*(folder/'audio_preview.json' for folder in folders)]:
  replacement=todo/(f.parent.name+'.json' if f.name=='audio_preview.json'else f.name)
  compact(f,read(replacement))
 u=entry/'s1-twin-preview.zip';backup(u);temp=u.with_suffix('.staged.zip')
 shutil.copy2(t/'offline/s1-twin-preview.zip',temp);temp.replace(u)
 state=read(active);r=state['reviews'][0];assert r['approval']==rel(t/'approval.json')
 r.update(status='submitted',submitted=True,approved=True,tasks=[dict(key=row['key'],id=row['sid'],credits=row['credits'],take=row['path'],sha256=row['sha'])for row in primary],edit=rel(release/'preview.json'),film_approved=False)
 save(active,state)
 rv=read(s/'review.json');rv.update(r);save(s/'review.json',rv)
 brief=dest/'开场动作与实拍.md';backup(brief)
 brief.write_text(brief.read_text('utf8').replace('第四版待审','第四版已确认').replace('新版待审，旧版剪辑保持原样。','新版已用于拍摄。旧版剪辑保留。'),'utf8')
 brief=dest/'preview.json';backup(brief)
 item=read(brief);item['tagline']='本版动作已获确认，用于开场两镜。连播保留游戏原声，半速对照在同步预览。'
 for it in item['items']:it.pop('flag',None)
 save(brief,item)
 for f in [drama/'README.md',ep/'README.md']:
  backup(f)
  doc=f.read_text('utf8').replace('第一场 · 开场动作白模 · 待审','第一场 · 开场动作白模 · 已确认').replace('开场第四版白模待审。','第四版白模已确认，开场两条已重拍。').replace('上一版实拍剪辑保留在「5_剪辑」。','「5_剪辑」可看新版，旧版仍可对照。')
  doc=doc.replace('previews/s1_waterfall_cut)','previews/s1_stride_cut)')
  if f==ep/'README.md' and rel(release)not in doc:doc=doc.replace('## 当前分集审看','## 当前分集审看\n\n[第一场 · 起跑新版 · 导演审看](http://127.0.0.1:8766/episode-preview?path='+rel(release)+')')
  f.write_text(doc,'utf8')
 print('delivered',rel(release),stamp())
if __name__=='__main__':
 if 'prep' in sys.argv:snapshot();stage_stills()
 if 'go' in sys.argv:deliver()

