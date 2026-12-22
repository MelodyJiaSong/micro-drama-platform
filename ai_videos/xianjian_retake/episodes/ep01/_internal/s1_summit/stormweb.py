from stormscript import *
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome');p=b.new_page(viewport={'width':1422,'height':980});p.set_default_timeout(9500)
 issues=[]
 p.on('pageerror',lambda e:issues.append(str(e)[:120]))
 url='http://127.0.0.1:8766'
 def goto(part):
  p.goto(url+part,wait_until='domcontentloaded')
 goto('/evals/dataset/TC-0037')
 p.wait_for_function("()=>document.querySelectorAll('.case-prompt').length===2")
 p.evaluate("()=>document.querySelectorAll('details').forEach(x=>x.open=true)")
 words=p.locator('body').inner_text()
 print(words[-1380:],flush=True)
 for t in ['TC-0037','他明明能停下','送货员','撞上','推车','问题在哪里','评分标准','刹车','观众']:assert t in words,t
 assert p.locator('a[href="/evals/dataset/TC-0037"]').count()>0
 assert 'TC-0036'not in words
 assert p.locator('.case-prompt').count()==2 and '10米'in p.locator('.case-prompt').first.inner_text()and '2米'in p.locator('.case-prompt').last.inner_text()
 if len(sys.argv)==1:
  b.close();sys.exit(0)
 for new in mapping.values():
  goto('/episode-preview?path='+rel(ep/'previews'/new)+'&audio=1')
  p.wait_for_function("()=>document.querySelector('audio')?.duration>130")
  count=p.locator('.ep-timeline button').count()
  audio=p.locator('audio').first
  print('player',new,count,audio.evaluate('a=>[a.currentSrc,a.duration]'),flush=True)
  assert new in audio.evaluate("a=>a.currentSrc")
  stamps=[(11.42,'emerge.png'),(19.52,'strike.png'),(29.2,'turn0'),(30.3,'turn1'),(32.35,'turn2'),(39,'st2.jpg'),(44,'st3.jpg'),(46.8,'st4.jpg'),(49.1,'st5.jpg'),(105.65,take['stop'].name),(108.2,take['reply'].name)]
  for t,expect in (stamps if new=='storm_review_s1' else [stamps[0],stamps[-1]]):
   audio.evaluate('async (a,t)=>{a.muted=true;a.currentTime=t;await a.play()}',t)
   p.wait_for_function('s=>[...document.images].some(i=>i.src.includes(s)&&i.naturalWidth>0&&i.getBoundingClientRect().width>300)',arg=expect,timeout=4500)
   audio.evaluate('a=>a.pause()')
   print('preview',expect,flush=True)
 for suf,word in [('&deck=board&scene=s1','两击封路'),('&deck=cast&id=c40','黑角'),('&deck=cast&id=c1','前版中性正脸')]:
  goto('/drama?drama=ai_videos/xianjian_retake'+suf)
  p.wait_for_function('w=>document.body.innerText.includes(w)',arg=word)
  print('nav',suf,word,flush=True)
  if 'board'in suf:
   p.locator('.dr-shot[aria-label*="第 1 场 st24 "]').first.click()
   p.wait_for_function("()=>document.querySelector('.dr-detail')?.innerText.includes('罗刹鬼婆定妆')")
   body=p.locator('body').inner_text()
   print('detail',p.locator('.dr-detail').inner_text()[:152])
   p.locator('.dr-shot[aria-label*="第 1 场 st16 "]').first.click()
   p.wait_for_function("()=>document.querySelector('.dr-detail')?.innerText.includes('选角近照')")
   print('st16',p.locator('.dr-detail').inner_text()[:177])
   print('links',p.locator('a').evaluate_all('arr=>arr.map(a=>a.href).filter(x=>x.includes("storm_")).slice(0,4)'))
   assert '锅铲抢了先'in body and '罗刹鬼婆定妆'in body
   print('nav targets',p.locator('a[href*="storm_review_s1"]').count(),p.locator('a[href*="storm_photo_review"]').count(),flush=True)
 print('issues',issues)
 assert not issues
 b.close()

