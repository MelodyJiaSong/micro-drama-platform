from b_pictures import *
candidate=read(dest/'candidate.json')['content']['scenes'][0]
board=read(dest/'board.json')
book=baseline(cc);links=baseline(nav)
rows=board['scenes'][0]['shots'];hidx={h['id']:h for h in rows}
def probe_case():
 test=root/'ai_videos/_internal/eval_cases/action-omission/run.py'
 diagnose=runpy.run_path(str(test))['diagnose'];result={}
 for k in ('ep1_s1_g3','ep1_s1_st25'):
  t=(pack(k)/'prompt.txt').read_text(encoding='utf8')
  negative=t.replace(react+'。','')
  outcome=[diagnose(x,read(dest/'lock.json'))for x in [t,negative,negative+'\n备注：'+react+'。',negative+'\n表演：'+react+'。']]
  assert outcome==['retained','omitted','omitted','misplaced-or-repeated'],outcome
  assert boots in t and '悬空滑板' not in t
  result[k]=dict(prompt=sha(pack(k)/'prompt.txt'),outcome=outcome)
 for j in candidate['shots']+candidate['groups']:
  key0=j['id'];directory=pack(key0);m=read(directory/'manifest.json')
  assert shot_pack.state(directory,j)=='ok',key0
  mistakes=guard.inspect_pack(root,ep,directory,m)
  assert not mistakes,(key0,mistakes)
  assert not any(q['sha256']==sha(neutral)for q in m['refs'])
  if key0!='ep1_s1_st24':assert any(q['sha256']==sha(look) for q in m['refs'])
 save(dest/'recheck.json',dict(at=stamp(),case='TC-0036',grader=sha(test),checks=result,reference_count=32,original_movie_unchanged=sha(film/'s1_summit_cut.mp4')==read(film/'preview.json')['sha256'],status='prompt_review',footage_review_pending=['双靴离剑时刻','弯后才见落石并主动闪避','床前站位、卧姿与撑起过程','微笑和眯眼的五官与X48对比']))
 print(result,flush=True)
def commit():
 policy=read(reg)
 mapping={'summit_review_s1':'bend_review_s1','summit_review_s1_s6':'bend_review_s1_s6','summit_photo_review':'bend_photo_review'}
 thumb={}
 def fresh(frame,t):
  f=imgs/frame
  policy['review'][sha(f)]=rel(f)
  assert sha(f)not in policy['allowed']
  return dict(t=t,original=rel(f),image=rel(f),referenceUse='review-only')
 for old,new in mapping.items():
  page=read(ep/'previews'/old/'audio_preview.json')
  page['tagline']='S1 修订稿 · 岩洞用俯视图看路线，起床用上版看位置。沿用试剪声音，静帧仅供审看。'
  page['notes']=[dict(title='本轮审看',items=['约 00:29 进洞。看清前脚和后脚，绕柱后才见落石。约 00:38 回到客栈，侧卧梦话接婶婶低头反问。','X48 B 近照是下轮面部参考。旧片只用于比较表演和机位。'])]
  if new=='bend_review_s1':page['title']='S1 · 木头剑 · 绕柱避石与梦醒'
  for cue in page['cues']:
   if cue.get('chapter')=='s1' and cue.get('shot')=='st4':cue['shot']='st5'
  for item in page['items'][:25]:
   shotid=item['shot'];h=hidx[shotid];n=hnum(h)
   if n in (25,2,3,4,5,6,14):
    item.update(title=shotid+' · '+h['point'],detail=h['action'],note=h['camera'])
   if n==25:
    item['frames']=[fresh(f'turn{i}.png',t) for i,t in enumerate([item['t'],29.94,31.05])]+item['frames'][2:]
   if n in bed:item['frames'][0]=fresh(shotid+'.jpg',item['t'])
   if n==25 or n in bed:
    pic=item['frames'][0];item['image']=pic['image']
    h['image']=dict(path=pic['original'],mtime=(root/pic['original']).stat().st_mtime_ns//1000000)
    h['inserts']=[dict(path=f['original'],at=round(f['t']-item['t'],3),label='仅供审看') for f in item['frames'][1:]]
    thumb[shotid]=h['image']
    assert all(item['t']<=f['t']<item['end'] for f in item['frames'])
  save(ep/'previews'/new/'audio_preview.json',page)
 for h in rows:
  for meta in h['generationPacks']:
   folder=pack(meta['key']);m=read(folder/'manifest.json')
   meta['images']=[dict(path=rel(folder/q['upload']),tag=q['tag'],name=q['key'].split('_',1)[-1],role=q['role'],mtime=(folder/q['upload']).stat().st_mtime_ns//1000000)for q in m['refs']if q['kind']=='image']
 for d in [book,links]:
  for item in d['scenePreviews']:
   name=Path(item['path']).name
   if name in mapping:item['path']=rel(ep/'previews'/mapping[name])
   if item['id']=='s1':item['title']='S1 · 木头剑 · 绕柱避石与梦醒'
 for sceneid,pic in thumb.items():links['frameThumbs']['s1/'+sceneid]=pic
 for group in book['groups']:
  for crd in group['cards']:
   for x in crd.get('shots',[]):
    if x.get('scene')=='s1' and x.get('shot')in thumb:x['image']=thumb[x['shot']]['path']
 c=get(book,'c1')
 c['images']=[dict(path=rel(p),label=s)for p,s in [(look,'X48 B · 面部参考'),(turn,'X48 B · 服装与身形'),(chosen,'X48 · 笑眼对照'),(neutral,'前版正脸 · 已停用')]]
 c['evidence']='第一场修订稿用 B 版近照定脸，三视图只管衣着和体型。笑起来要保留原照的眼尾、酒窝和下颌宽度。上一轮中性正脸仅供回看。'
 c['studies']['note']='上排为 X48 原照、选定的 B 版近照、前版中性正脸。下排为旧试剪的表演。本次补拍稿已改用上排中间一张，真人分镜和表情组仅供审看。'
 for pic in c['studies']['groups'][0]['pictures']:
  if '拍摄用图'in pic['label']:pic['label']='前版中性正脸 · 已停用'
 book['preview']=rel(ep/'previews/bend_photo_review')
 board['version']='bend_photo_review'
 board['notes'][0]='第一场修订稿。洞内俯视路线与上版卧姿仅供审看。生成用图单列，X48 B 近照定脸。'
 board['links'][0]['href']='/episode-preview?path='+book['preview']+'&audio=1'
 for f in (bp,cc,nav):assert sha(f)==sha(dest/'before'/f.name)
 assert board['scenes'][1:]==read(bp)['scenes'][1:]
 save(reg,policy)
 for f,d in [(bp,board),(cc,book),(nav,links)]:compact(f,d)
 save(dest/'decision.json',dict(asset=rel(look),face=sha(look),body=sha(turn),scope='ep01/s1',previous=rel(neutral),reviewOnly=[rel(chosen),rel(neutral)],approved='可以用X48 B',retake='prepared_only'))
 print('updated',len(thumb))
if __name__=='__main__':probe_case();commit()
