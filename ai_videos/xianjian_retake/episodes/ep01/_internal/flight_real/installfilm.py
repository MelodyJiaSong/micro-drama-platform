from present import *
import re
def use():
 movie_page=read(main)
 d=sha(movie)
 assert d==movie_page['sha256']==sha(release/movie.name)
 assert read(stage/'speechcheck.json')['movie']==d==read(stage/'qc.json')['sha']
 assert 'look.jpg' not in str(read(todo/'abyss_review_s1.json'))
 assert read(todo/'abyss_review_s1.json')['items'][0]['image']==movie_page['items'][0]['image']
 docs=read(todo/'docs.json')
 results=read(z/'offline/results.json')
 assert results['zip']==sha(z/'offline/s1-twin-preview.zip')
 snap(tape/'s1-twin-preview.zip')
 def copyinto(f,dest):
  snap(dest)
  temp=dest.with_suffix('.'+uuid.uuid4().hex+'.tmp')
  shutil.copy2(f,temp);temp.replace(dest)
 for p in [cc,nav,bp,reg]:
  staged=read(todo/p.name)
  if p in [cc,nav]:
   live=read(p)
   for ent in live['sceneCuts']:
    if ent['id']=='s1':assert ent['path'] in (rel(release),rel(ep/'previews/s1_abyss_cut'))
   if p==nav:
    live['frameThumbs'].update({key:v for key,v in staged['frameThumbs'].items()if key.startswith('s1/')})
   if p==cc:
    cards={c['id']:c for g in staged['groups']for c in g['cards']}
    for g in live['groups']:
     for c in g['cards']:
      key=c['id']
      if key not in cards:continue
      for rr in c.get('shots',[]):
       if rr.get('scene')=='s1':
        hit=next((x for x in cards[key].get('shots',[])if x.get('scene')=='s1'and x['shot']==rr['shot']),None)
        if hit:rr.update(title=hit['title'],image=hit['image'])
      if key in ('wedge','hatch'):c['sources']=cards[key]['sources']
      if key=='c1':c['images']=cards[key]['images']
   for cut in live['sceneCuts']:
    if cut['id']=='s1':cut.update(title=navtitle,path=rel(release))
   compact(p,live)
  elif p==bp:
   now=read(bp)
   assert [j['id']for j in now['scenes'][0]['shots']]==[j['id']for j in staged['scenes'][0]['shots']]
   now['scenes'][0]=staged['scenes'][0];now['notes'][0]=staged['notes'][0]
   compact(bp,now)
  else:
   live=read(p);live['review'].update(staged['review']);compact(p,live)
 for f,txt in docs.items():
  dest=root/f
  snap(dest)
  if dest==drama/'README.md':
   old=dest.read_text('utf8')
   new=old.replace('## 第一场 · 石林追影','## 第一场 · 水帘追影').replace('本轮只审梦境 A、B 两镜，尚未开始新一轮正式生成。','A、B 动作已确认并完成正式拍摄。首轮直接用获准白模，补拍沿用动作和机位，去掉容易被照搬成实物的预演布条、树冠和岩面。').replace('previews/s1_abyss_cut)','previews/s1_waterfall_cut)')
   txt=new
  dest.write_text(txt,'utf8')
 copyinto(todo/'opening-motion.zip',tape/'opening-motion.zip')
 copyinto(z/'offline/s1-twin-preview.zip',tape/'s1-twin-preview.zip')
 for n in ['abyss_review_s1','abyss_review_s1_s6','abyss_photo_review']:
  copyinto(todo/(n+'.json'),ep/'previews'/n/'audio_preview.json')
 w=z.parent/'motion_abyss'
 fp=w/'review.json';review=read(fp)
 review.update(state='submitted_edited_for_director',next='等导演审看剪辑，未锁片。',cut=rel(release),technical_pass=rel(t/'videos.json'))
 save(fp,review)
 fp=drama/'_internal/motion_reviews.json';r=read(fp)
 info=r['reviews'][0]
 info.update(technical_pass=rel(t/'videos.json'),edit=rel(release),film_approved=False,submitted_additional=[dict(key=k,id=read(t/'ledger'/(k+'.json'))['sid'])for k in read(t/'scope.json')['primary']])
 save(fp,r)
 print('published',stamp(),rel(release),d)
if __name__=='__main__':use()
