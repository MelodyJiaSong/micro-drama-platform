from stormscript import *
def stamp_png(f):return dict(path=rel(f),mtime=f.stat().st_mtime_ns//1000000)
def shot_frame(f,t):
 return dict(t=t,original=rel(f),image=rel(f),referenceUse='review-only')
def commit():
 policy=read(reg)
 for f in [*take.values(),folder/'reply.png',folder/'stop.png',folder/'replyB.png',folder/'stopB.png']:
  if f.exists():
   assert sha(f)not in policy['allowed']
   policy['review'][sha(f)]=rel(f)
 for f in take.values():assert f.is_file()and sha(f)in policy['review']
 board=source(bp);book=source(cc);links=source(nav)
 first=board['scenes'][0]
 shot_details(first);rows=first['shots'];ix={j['id']:j for j in rows}
 ix['st24']['sourceLinks'].append(dict(label='罗刹鬼婆',url='/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c40'))
 ghost_name='罗刹鬼婆 · 人物卡'
 title='S1 · 木头剑 · 御剑与鬼婆'
 h=ix['st16']
 h['image']=stamp_png(take['stop'])
 for name,new in mapping.items():
  page=read(ep/'previews'/name/'audio_preview.json')
  target=ep/'previews'/new
  track=target/'_internal/sound.m4a'
  assert abs(float(probe(track)['streams'][0]['duration'])-page['duration'])<.06
  page['audio']=rel(track)
  if new=='storm_review_s1':page['title']=title
  page['tagline']='第一场修订稿 · 真人分镜配音预览。洞内三张俯视图用于看清飞行路线。'
  page['notes']=[dict(title='第一场审看',items=['开场用《两崖之间》铺底。00:11 鬼婆破云，转入游戏原声。00:19 第二击削断岩檐，水帘下还留着一条路。','01:45 婶婶举铲抢先，01:48 切到她肩后，看逍遥忍着笑回嘴。','人物定妆与分镜分开保存。预览中的表情和动作只供审看。'])]
  page['navigation'].insert(1,dict(label=ghost_name,href='/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c40'))
  for x in page['navigation']:
   if x['href'].endswith('deck=board'):x['href']+='&scene=s1'
  for x in page['cues']:
   if x.get('chapter')=='s1' and x.get('shot')=='st16':x['text']=h['dialogue'][0]['text']
  assert [i['shot'] for i in page['items'][:25]]==list(ix)
  for i in page['items'][:25]:
   k=i['shot'];shot=ix[k]
   if k not in ('st16','st24'):continue
   i.update(title=k+' · '+shot['point'],detail=shot['action'],note=shot['camera'])
   if k=='st16':
    i['frames']=[shot_frame(take['stop'],i['t']),shot_frame(take['reply'],108.33)]
    i['image']=i['frames'][0]['image']
   else:
    for suffix,replacement in [('st27.jpg','emerge'),('st31.jpg','strike')]:
     j=next(j for j,f in enumerate(i['frames']) if Path(f['original']).name==suffix)
     i['frames'][j]=shot_frame(take[replacement],i['frames'][j]['t'])
   inserts=[dict(path=f['original'],at=round(f['t']-i['t'],3),label='仅供审看') for f in i['frames'][1:]]
   if new!='storm_review_s1':assert inserts==shot['inserts']
   shot['inserts']=inserts
   assert all(i['t']<=f['t']<i['end'] and (root/f['image']).exists()and(root/f['original']).exists() for f in i['frames'])
  save(target/'audio_preview.json',page)
 for h in rows:
  for meta in h['generationPacks']:
   d=pack(meta['key']);m=read(d/'manifest.json')
   meta['images']=[dict(path=rel(d/q['upload']),tag=q['tag'],name=q['key'].split('_',1)[-1],role=q['role'],mtime=(d/q['upload']).stat().st_mtime_ns//1000000)for q in m['refs']if q['kind']=='image']
 for doc in [book,links]:
  for item in doc['scenePreviews']:
   name=Path(item['path']).name
   if name in mapping:item['path']=rel(ep/'previews'/mapping[name])
   if item['id']=='s1':item['title']=title
 links['frameThumbs']['s1/st16']=ix['st16']['image']
 c=get(book,'c40');c['summary']='银发高髻，黑角贴向脑后，灰白皮肤布满裂纹。盯住猎物时几乎不眨眼。'
 c['evidence']='游戏画面给出高髻和紫袍。黑角、浅金竖瞳和裂纹是这版梦境的造型设计。第一击试探脚下，第二击越过人，直接封路。鬼婆没有台词，洞中那声呼唤来自梦外的婶婶。'
 for pic in c['images']:pic['label']='旧版走位对照 · '+pic['label']
 c['images'].insert(0,dict(label='罗刹鬼婆定妆 · 生成参考',path=rel(ghost)))
 c['shots'].insert(0,dict(scene='s1',shot='st24',title='st24 · 两击封路',image=rel(take['emerge'])))
 for group in book['groups']:
  for card in group['cards']:
   for x in card.get('shots',[]):
    if x.get('scene')!='s1' or x.get('shot') not in ('st16','st24'):continue
    k=x['shot'];x['title']=k+' · '+ix[k]['point']
    if k=='st16':x['image']=rel(take['stop'])
 book['preview']=rel(ep/'previews/storm_photo_review')
 board['version']='storm_photo_review'
 board['notes'][0]='第一场从第一拍起配乐，鬼婆破云后切游戏原声。st16 从举铲中景切到回话近景。审看静帧和洞内路线图都不上传，生成参考另列。'
 board['links'][0]['href']='/episode-preview?path='+book['preview']+'&audio=1'
 for f in (cc,bp,nav):assert sha(f)==sha(base/f.name),f
 assert board['scenes'][1:]==read(bp)['scenes'][1:]
 assert book['sceneCuts']==read(cc)['sceneCuts'] and links['sceneCuts']==read(nav)['sceneCuts']
 save(reg,policy)
 for f,d in [(bp,board),(cc,book),(nav,links)]:compact(f,d)
 print('updated',len(mapping),'review pages')
if __name__=='__main__':commit()

