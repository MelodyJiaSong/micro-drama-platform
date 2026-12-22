from publish3 import *
def verify(n):
 mov=movie(n);h=sha(mov);qc=read(stg(n)/'qc.json')
 assert h==qc['sha'] and qc['frames_ok'] and qc['sources_ok'] and not any(qc[k]for k in ['black','freeze','silence'])
 cold=work/(('welcome_viewer_'if n else 'episode_midnight_')+h[:10]+'.json')
 audit=read(cold);assert '通过'in audit['conclusion']and '不通过' not in audit['conclusion'],audit['conclusion']
 assert audit['source']==sha(root/audit['evidence'])
 for p,u in read(root/audit['evidence'])['refs'].items():assert sha(root/p)==u
 x=read(q/(name(n)+'.json'));assert sha(root/x['video'])==h
 a=read(stg(n)/'speech.json');assert a['sha']==h and a['ratio']>.93,a
 u=(src2 if n else src01)/'review_inn3.zip'
 if n:assert sha(u)==read(q/'offline'/u.parent.name/'results.json')['zip'] and zipfile.ZipFile(u).testzip()is None
 return cold,x
def deliver():
 world=read(cc);navi=read(nav);policy=read(reg);book=read(bp)
 out={}
 for n in [2,0]:
  cold,v=verify(n);folder=preview(n)
  v['notes'].append(dict(title='第二场 · 视线待复核',items=['本版保留原镜。按第二场独立时间，00:14 李大娘还看着客人就喊了逍遥，00:36.25 领头转向镜头。相关人物补拍暂停。']))
  v['links'].append(dict(label='第二场 · 视线逐帧对照',href='/api/media?path='+rel(preview(2)/'_internal/eyelines.jpg')))
  out[folder/'preview.json']=v
  out[folder/'_internal/delivery.json']=dict(status='pending_director_review',open_issues=['s2_st6 · 称呼与转头错拍','s2_st14 · 朝镜头递钱'],generation_hold='涉及苗人角色的生成暂停',title=v['title'],duration=v['duration'],sha256=v['sha256'],preflight=rel(q/'seated/ready.json' if not n else q/'seated/production_checklist.md'),earlier=rel(q/'seated/scope.json'),independent=rel(cold),speech=rel(stg(n)/'speech.json'),scope='ep01/s2'if n else 'ep01/s1-s6',authorization=auth,credits=(0 if n else read(q/'seated/ledger/ep1_s6_g1.json')['credits'])+sum(read(f)['credits']for f in (q/'ledger').glob('*.json')if not n or '_s2_' in f.name),cuts=rel(folder/'_internal/edl.json'),check=rel(folder/'_internal/qc.json'),audio='同期声、游戏原声、既有服务配乐。本次只作内部审看。')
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
  tmp=f.with_suffix('.midnight.tmp');compact(tmp,o);assert read(tmp)==o;tmp.replace(f)
 for f in [drama/'README.md',ep/'README.md']:
  backup(f);txt=f.read_text('utf8').replace('previews/s2_inn_cut)','previews/'+inn+')')
  url='http://127.0.0.1:8766/episode-preview?path='+rel(preview(0))
  if url not in txt:
   after='## 当前分集审看'if '## 当前分集审看'in txt else txt.splitlines()[0]
   txt=txt.replace(after,after+'\n\n[第一集 · 三更之约 · 720p 导演审看]('+url+')',1)
  sec=round(read(q/(full+'.json'))['duration'])
  txt=txt.replace('| S1–S6 | 05:44 |',f'| S1–S6 | {sec//60:02}:{sec%60:02} |')
  f.write_text(txt,'utf8')
 save(q/'release.json',dict(at=stamp(),receipts={rel(f):sha(f)for f in out},internal=True))
 print('delivered')
if __name__=='__main__':deliver()
