from ovalstory import *
base='http://127.0.0.1:8766'
d=rd(U/'selection.json')
q=rd(Z/'audio_preview.json')
clip=q['motionStudy']['clips'][0]
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport=dict(width=1460,height=1035),accept_downloads=True)
 p.set_default_timeout(13000)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 report=dict(board=d['board'])
 try:
  p.goto(base+d['motion'],wait_until='domcontentloaded')
  p.wait_for_function("f=>{let v=document.querySelector('.sr-motion video');return v?.readyState>=2&&decodeURIComponent(v.currentSrc).includes(f)}",arg=clip['video'])
  mv=p.locator('.sr-motion video')
  stats=mv.evaluate("""async v=>{v.muted=true;await v.play();for(let j=0;j<60&&v.currentTime<.38;j++)await new Promise(r=>setTimeout(r,45));v.pause();return [v.currentTime,v.duration,v.webkitAudioDecodedByteCount,v.videoWidth,v.videoHeight]}""")
  assert stats[0]>.25 and stats[1]==42 and stats[2]>0 and stats[3:]==[1280,720],stats
  report['motion']=stats;print(stats,flush=True)
  tr=p.locator('.sr-motion-track button');assert tr.count()==len(clip['items'])==13
  for j,shot in enumerate(clip['items']):
   tr.nth(j).evaluate('b=>b.click()')
   p.wait_for_function("""t=>{let v=document.querySelector('.sr-motion video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-t)<.011}""",arg=shot['t'])
   if j==6:p.screenshot(path=str(U/'motion_page.jpg'))
  for sign in [1,-1]:
   p.get_by_role('button',name='下一帧' if sign>0 else '上一帧',exact=True).click()
   p.wait_for_function("t=>{let v=document.querySelector('.sr-motion video');return !v.seeking&&Math.abs(v.currentTime-t)<.008}",arg=shot['t']+(1/48 if sign>0 else 0))
  mv.evaluate("""async v=>{v.currentTime=v.duration-.33;await v.play()}""");p.wait_for_function("()=>document.querySelector('.sr-motion video').ended")
  report.update(seekPoints=13,step=True,ended=True)
  second=q['motionStudy']['clips'][1]
  p.locator('.sr-motion .sr-views button').nth(1).click()
  p.wait_for_function("f=>{let v=document.querySelector('.sr-motion video');return v?.readyState>=2&&decodeURIComponent(v.currentSrc).includes(f)}",arg=second['video'])
  stats=mv.evaluate('''async v=>{v.muted=true;await v.play();for(let j=0;j<60&&v.currentTime<.32;j++)await new Promise(r=>setTimeout(r,45));v.pause();return [v.currentTime,v.duration,v.webkitAudioDecodedByteCount,v.videoWidth,v.videoHeight]}''')
  assert stats[0]>.25 and stats[1]==42 and stats[2]>0 and stats[3:]==[1280,720],stats
  report['solo']=stats;print('solo',stats,flush=True)
  for j,shot in enumerate(second['items']):
   tr.nth(j).evaluate('b=>b.click()')
   p.wait_for_function('''t=>{let v=document.querySelector('.sr-motion video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-t)<.011}''',arg=shot['t'])
   if j==6:p.screenshot(path=str(U/'solo_page.jpg'))
  p.get_by_role('button',name='下一帧',exact=True).click()
  p.wait_for_function("t=>{let v=document.querySelector('.sr-motion video');return !v.seeking&&Math.abs(v.currentTime-t)<.008}",arg=shot['t']+1/48)
  mv.evaluate('''async v=>{v.currentTime=v.duration-.33;await v.play()}''');p.wait_for_function("()=>document.querySelector('.sr-motion video').ended")
  report.update(soloSeekPoints=13,soloEnded=True)
  for n in [2]:
   third=q['motionStudy']['clips'][n]
   p.locator('.sr-motion .sr-views button').nth(n).click()
   p.wait_for_function("f=>{let v=document.querySelector('.sr-motion video');return v?.readyState>=2&&decodeURIComponent(v.currentSrc).includes(f)}",arg=third['video'])
   for j,shot in enumerate(third['items']):
    tr.nth(j).evaluate('b=>b.click()')
    p.wait_for_function('''t=>{let v=document.querySelector('.sr-motion video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-t)<.012}''',arg=shot['t'])
    if j==11:p.screenshot(path=str(U/'flow48/online.jpg'))
   mv.evaluate('''async v=>{v.muted=true;v.currentTime=v.duration-.4;await v.play()}''');p.wait_for_function("()=>document.querySelector('.sr-motion video').ended")
   report['compare']=mv.evaluate('v=>[v.videoWidth,v.videoHeight,v.duration,v.webkitAudioDecodedByteCount]')
   assert report['compare'][:3]==[1648,796,42]and report['compare'][3]>0
   report.update(compareSeekPoints=13,compareEnded=True)
  p.get_by_role('button',name='故事板',exact=True).first.click()
  p.wait_for_function("()=>document.querySelector('.ep-player audio')?.readyState>=2")
  print('links',p.locator('a[download]').all_text_contents(),flush=True)
  for r in q['downloads']:
   x=p.locator('a').filter(has_text=r['label']).first
   with p.expect_download(timeout=45000)as down:x.click()
   assert not down.value.failure()and sha(down.value.path())==sha(Z/r['file'])
   report[r['file']]=x.evaluate('x=>x.href');print(x.evaluate('x=>x.href'),flush=True)
  p.get_by_role('button',name='Blender 动作版',exact=True).first.click()
  p.wait_for_function("()=>document.querySelector('.sr-motion video')?.readyState>=2")
  p.goto(base+d['refs'],wait_until='domcontentloaded')
  p.wait_for_function("()=>[...document.querySelectorAll('.sr-reference img')].some(e=>e.naturalWidth===1280&&e.naturalHeight===720&&decodeURIComponent(e.currentSrc).includes('wide_K01.png'))")
  p.goto(base+d['game'],wait_until='domcontentloaded')
  p.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=2")
  report.update(game=True,errors=errors)
  assert not errors,errors
  wr(U/'viewcheck.json',report);print('passed')
 finally:p.screenshot(path=str(U/'motion_end.jpg'));b.close()
