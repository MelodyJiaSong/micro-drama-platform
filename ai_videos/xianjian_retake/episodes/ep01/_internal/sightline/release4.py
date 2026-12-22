from publish4 import *
def verify(n):
 mov=movie(n);h=sha(mov);qc=read(stg(n)/'qc.json')
 assert h==qc['sha'] and qc['frames_ok'] and qc['sources_ok'] and not any(qc[k]for k in ['black','freeze','silence'])
 cold=work/(('sightline_frame_'if n else 'episode_sightline_')+h[:10]+'.json')
 audit=read(cold);assert '通过'in audit['conclusion']and '不通过' not in audit['conclusion'],audit['conclusion']
 assert audit['source']==sha(root/audit['evidence'])
 for p,u in read(root/audit['evidence'])['refs'].items():assert sha(root/p)==u
 x=read(q/(name(n)+'.json'));assert sha(root/x['video'])==h
 a=read(stg(n)/'speech.json');assert a['sha']==h and a['ratio']>.93,a
 u=(src2 if n else src01)/'review_inn4.zip'
 if n:assert sha(u)==read(q/'offline'/u.parent.name/'results.json')['zip'] and zipfile.ZipFile(u).testzip()is None
 return cold,x
def deliver():
 world=read(cc);navi=read(nav);policy=read(reg);book=read(bp)
 out={}
 for n in [2,0]:
  cold,v=verify(n);folder=preview(n)
  v['links'].append(dict(label='第二场视线对比 · 上一版与本版',href='/api/media?path='+rel(preview(2)/'_internal/eyelines.jpg')))
  assert read(q/'matched.json')['now']==sha(movie(2)) and read(q/'matched.json')['picture']==sha(preview(2)/'_internal/eyelines.jpg')
  out[folder/'preview.json']=v
  log=read(q/'final_review.json')
  out[folder/'_internal/delivery.json']=dict(status='pending_director_review',open_issues=log['limitations'],review=rel(q/'final_review.json'),generation_hold='仅第二场两组各补拍一次，其他涉及苗人角色的生成仍暂停',title=v['title'],duration=v['duration'],sha256=v['sha256'],preflight=rel(q/'ready.json'),scope_record=rel(q/'scope.json'),independent=rel(cold),speech=rel(stg(n)/'speech.json'),scope='ep01/s2'if n else 'ep01/s1-s6',authorization=auth,credits_this_round=sum(read(f)['credits']for f in (q/'ledger').glob('*.json')),cuts=rel(folder/'_internal/edl.json'),check=rel(folder/'_internal/qc.json'),audio='同期声、游戏原声、既有服务配乐。本次只作内部审看。')
  for proj in (world,navi):
   item=next(x for x in proj['sceneCuts']if x['id']==('s2' if n else 's1-s6'))
   item.update(title=titles[n],path=rel(folder))
 for sid in ['s1-s6','s1-s47','s2','s3','s4','s5','s6']:
  folder=navitems[sid];o=read(dest/(folder.name+'.json'))
  out[folder/'audio_preview.json']=o
  if sid!='s1-s6':continue
  for i in o['items']:
   ch=i['chapter'];suf=i['shot']
   if ch=='s1':continue
   shot=next(a for a in book['scenes'][int(ch[1:])-1]['shots']if a['id']==suf)
   pic=still(root/i['image'])
   h=sha(root/pic['path']);assert h not in policy['allowed']
   policy['review'][h]=pic['path'];shot.update(image=pic,reviewOnly=True,point=i['title'].split(' · ')[-1],adaptation=i['detail'],action=i['detail'])
   for r in shot.get('generationPacks',[]):r['images']=packpics(r['key'])
   navi['frameThumbs'][ch+'/'+suf]=pic
   for g in world['groups']:
    for card in g['cards']:
     for x in card.get('shots',[]):
      if x.get('scene')==ch and x.get('shot')==suf:x.update(image=pic['path'],title=i['title'])
   other=read(dest/(navitems[ch].name+'.json'))
   y=next(b for b in other['items']if b['shot']==suf)
   assert sha(root/y['image'])==h and i['referencePacks']==y['referencePacks'],(ch,suf)
   assert all(sha(root/z['path'])not in policy['review']for group in i['referencePacks']for z in group['images'])
 for f,o in [(bp,book),(nav,navi),(cc,world),(reg,policy)]:out[f]=o
 for f,o in out.items():
  if f.exists():backup(f)
  tmp=f.with_suffix('.sightline.tmp');compact(tmp,o);assert read(tmp)==o;tmp.replace(f)
 for f in [drama/'README.md',ep/'README.md']:
  backup(f);txt=f.read_text('utf8').replace('ep01_midnight_cut',full).replace('previews/s2_welcome_cut)','previews/'+inn+')')
  url='http://127.0.0.1:8766/episode-preview?path='+rel(preview(0))
  if url not in txt:
   after='## 当前分集审看'if '## 当前分集审看'in txt else txt.splitlines()[0]
   txt=txt.replace(after,after+'\n\n[第一集 · 三更之约 · 720p 导演审看]('+url+')',1)
  sec=round(read(q/(full+'.json'))['duration'])
  txt=txt.replace('| S1–S6 | 05:48 |',f'| S1–S6 | {sec//60:02}:{sec%60:02} |')
  f.write_text(txt,'utf8')
 save(q/'release.json',dict(at=stamp(),receipts={rel(f):sha(f)for f in out},internal=True))
 print('delivered')
if __name__=='__main__':deliver()
