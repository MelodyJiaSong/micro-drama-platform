from b_pictures import *
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome');p=b.new_page(viewport={'width':1422,'height':980});p.set_default_timeout(8000)
 issues=[]
 p.on('pageerror',lambda e:issues.append(str(e)[:120]))
 base='http://127.0.0.1:8766'
 def goto(part):
  p.goto(base+part,wait_until='domcontentloaded')
 goto('/evals/dataset/TC-0036')
 p.wait_for_function("()=>document.querySelectorAll('.case-prompt').length===2")
 p.evaluate("()=>document.querySelectorAll('details').forEach(x=>x.open=true)")
 words=p.locator('body').inner_text()
 for t in ['TC-0036','补拍提示词漏掉关键反应','送货员','撞上','推车','车轮','打滑','表演','应拒绝','应接受','问题在哪里','评分标准']:assert t in words,t
 print('case 12, nav',p.locator('a[href="/evals/dataset/TC-0036"]').count())
 assert p.locator('.case-prompt').count()==2 and '捏闸'not in p.locator('.case-prompt').first.inner_text()and '捏闸'in p.locator('.case-prompt').last.inner_text()
 goto('/episode-preview?path='+rel(review)+'&audio=1')
 p.wait_for_function("()=>document.querySelector('audio')?.duration>130")
 print('player',p.locator('.ep-timeline button').count())
 for t,expect in [(29.2,'turn0'),(30.3,'turn1'),(32.35,'turn2'),(39,'st2.jpg'),(44,'st3.jpg'),(46.8,'st4.jpg'),(49.1,'st5.jpg')]:
  p.locator('audio').first.evaluate('async (a,t)=>{a.muted=true;a.currentTime=t;await a.play()}',t)
  p.wait_for_function('s=>[...document.images].some(i=>i.src.includes(s)&&i.naturalWidth>0&&i.getBoundingClientRect().width>300)',arg=expect,timeout=3800)
  p.locator('audio').first.evaluate('a=>a.pause()')
  print('preview',expect,flush=True)
 for suf,word in [('&deck=board&scene=s1','绕柱避石'),('&deck=cast&id=c1','前版中性正脸')]:
  goto('/drama?drama=ai_videos/xianjian_retake'+suf)
  p.wait_for_function('w=>document.body.innerText.includes(w)',arg=word)
  print('nav',suf,word)
 print('issues',issues)
 assert not issues
 b.close()
