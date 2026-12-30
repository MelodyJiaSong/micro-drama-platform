from canopypublish import *
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8766';a=rd(W/'published.json');b=rd(Z/'preview.json');c=rd(Z/'audio_preview.json')
with sync_playwright()as pw:
 brow=pw.chromium.launch(channel='chrome',headless=True);p=brow.new_page(viewport={'width':1470,'height':940},accept_downloads=True)
 p.set_default_timeout(18000);err=[];passed=[]
 p.on('pageerror',lambda ex:err.append(str(ex)[:110]))
 p.on('response',lambda r:err.append(str(r.status)+' '+r.url[:152])if r.status>=400 and 'favicon'not in r.url and 'filming.json'not in r.url else None)
 try:
  p.goto(base+a['main'],wait_until='domcontentloaded')
  p.get_by_text(title,exact=True).last.wait_for(state='visible')
  p.wait_for_timeout(640)
  print('matches', [(a[:60]) for a in p.locator('[role=treeitem]').all_text_contents() if '突围' in a or '到荷池' in a][-5:],flush=True)
  p.locator('[role=treeitem]').filter(has=p.get_by_text(title,exact=True)).last.click()
  p.wait_for_function("f=>{let v=document.querySelector('.ep-player video');return v?.readyState>=2&&decodeURIComponent(v.currentSrc).includes(f)}",arg=b['video'])
  v=p.locator('.ep-player video').first;play=v.evaluate("""async v=>{v.muted=true;await v.play();for (let j=0;j<50&&v.currentTime<.36;j++)await new Promise(r=>setTimeout(r,75));v.pause();return [v.currentTime,v.duration,v.webkitAudioDecodedByteCount]}""")
  assert play[0]>.2 and play[1]==171 and play[2]>0,play
  print(play,flush=True)
  btn=p.locator('.ep-timeline button')
  assert btn.count()==len(b['items']) and p.locator('.ep-scene-timeline button').count()==7
  for i,row in enumerate(b['items']):
   btn.nth(i).evaluate('e=>e.click()');v.evaluate('v=>v.pause()')
   p.wait_for_function("""([t,i])=>{let v=document.querySelector('.ep-player video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-t)<.2&&document.querySelectorAll('.ep-timeline button')[i]?.getAttribute('aria-current')==='step'}""",arg=[row['t'],i])
  v.evaluate("""async v=>{v.currentTime=v.duration-.65;await v.play()}""")
  p.wait_for_function("()=>document.querySelector('.ep-player video')?.ended")
  p.screenshot(path=str(W/'page.jpg'),type='jpeg')
  print('master complete',btn.count(),flush=True)
  p.locator('.ep-links a').filter(has_text='分段白模').first.click()
  p.wait_for_function("()=>document.querySelector('.sr-motion video')?.readyState>=2")
  for ix,clip in enumerate(c['motionStudy']['clips']):
   p.locator('.sr-motion .sr-views button').nth(ix).click()
   p.wait_for_function("f=>{let v=document.querySelector('.sr-motion video');return v?.readyState>=2&&decodeURIComponent(v.currentSrc).includes(f)}",arg=clip['video'])
   mv=p.locator('.sr-motion video')
   d=mv.evaluate("""async v=>{v.muted=true;await v.play();for(let j=0;j<50&&v.currentTime<.3;j++)await new Promise(r=>setTimeout(r,50));v.pause();return [v.currentTime,v.duration]}""")
   assert d[0]>.15 and d[1]==clip['duration']
   tr=p.locator('.sr-motion-track button');assert tr.count()==len(clip['items'])
   for j,shot in enumerate(clip['items']):
    tr.nth(j).evaluate('b=>b.click()')
    p.wait_for_function("""t=>{let v=document.querySelector('.sr-motion video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-t)<.022}""",arg=shot['t'])
   for sign in [1,-1]:
    p.get_by_role('button',name='下一帧' if sign>0 else '上一帧',exact=True).click()
    p.wait_for_function("t=>{let v=document.querySelector('.sr-motion video');return !v.seeking&&Math.abs(v.currentTime-t)<.015}",arg=shot['t']+(1/24 if sign>0 else 0))
   if ix in [0,2,3,4,6]:p.screenshot(path=str(W/f'clip{ix}.jpg'))
   mv.evaluate("""async v=>{v.currentTime=v.duration-.33;await v.play()}""");p.wait_for_function("()=>document.querySelector('.sr-motion video').ended")
   passed.append([ix,clip['label'],d,clip['video'],tr.count()])
   print('clip',ix,d,tr.count(),flush=True)
  with p.expect_download(timeout=22000)as down:p.locator('.sr-motion-tools a').click()
  assert not down.value.failure()and sha(down.value.path())==a['zipHash']
  p.goto(base+a['clips'],wait_until='domcontentloaded')
  p.wait_for_function("()=>document.querySelector('.sr-motion video')?.readyState>=2")
  for key,meta in [('duel',rd(short/'preview.json')),('game',rd(G/'preview.json'))]:
   p.goto(base+a[key],wait_until='domcontentloaded')
   p.wait_for_function("f=>{let v=document.querySelector('.ep-player video');return v?.readyState>=2&&decodeURIComponent(v.currentSrc).includes(f)}",arg=meta['video'])
   stats=p.locator('.ep-player video').first.evaluate("async v=>{v.muted=true;await v.play();await new Promise(r=>setTimeout(r,520));v.pause();return [v.currentTime,v.duration,v.webkitAudioDecodedByteCount]}")
   print(key,stats,flush=True)
   assert stats[0]>.1 and abs(stats[1]-meta['duration'])<.08 and (key=='game' or stats[2]>0)
  assert not err,err
  wr(W/'browser.json',dict(master=play,frames=N,shots=len(b['items']),clips=passed,zip=a['zipHash'],video=a['hash']))
  print('DONE',flush=True)
 except:
  print(err,p.url,p.locator('body').inner_text()[-170:],flush=True);print([s for s in p.locator('body').inner_text().splitlines()if '林中突围'in s or '到荷池'in s or '林战'in s][:20],flush=True);p.screenshot(path=str(W/'check.jpg'));raise
 finally:brow.close()

