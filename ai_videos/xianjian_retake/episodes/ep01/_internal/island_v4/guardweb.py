from guardpublish import *
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8766';a={**rd(W/'published.json'),**rd(ed/'link.json')};G=E/'previews/ep03_grove_playback';short=E/'previews/game_arc_03';a['duel']='/episode-preview?path='+rel(short);b=rd(Z/'preview.json')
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
  assert play[0]>.2 and abs(play[1]-b['duration'])<.06 and play[2]>0,play
  print(play,flush=True)
  btn=p.locator('.ep-timeline button')
  assert btn.count()==len(b['items']) and p.locator('.ep-scene-timeline button').count()==4
  for i,row in enumerate(b['items']):
   btn.nth(i).evaluate('e=>e.click()');v.evaluate('v=>v.pause()')
   p.wait_for_function("""([t,i])=>{let v=document.querySelector('.ep-player video');return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-t)<.2&&document.querySelectorAll('.ep-timeline button')[i]?.getAttribute('aria-current')==='step'}""",arg=[row['t'],i])
  v.evaluate("""async v=>{v.currentTime=v.duration-.65;await v.play()}""")
  p.wait_for_function("()=>document.querySelector('.ep-player video')?.ended")
  p.screenshot(path=str(ed/'page.jpg'),type='jpeg')
  print('master complete',btn.count(),flush=True)
  p.locator('.ep-links a').filter(has_text='分段白模').first.click()
  p.wait_for_function("()=>document.querySelector('.sr-motion video')?.readyState>=2")
  for key,meta in [('duel',rd(short/'preview.json')),('game',rd(G/'preview.json'))]:
   p.goto(base+a[key],wait_until='domcontentloaded')
   p.wait_for_function("f=>{let v=document.querySelector('.ep-player video');return v?.readyState>=2&&decodeURIComponent(v.currentSrc).includes(f)}",arg=meta['video'])
   stats=p.locator('.ep-player video').first.evaluate("async v=>{v.muted=true;await v.play();await new Promise(r=>setTimeout(r,520));v.pause();return [v.currentTime,v.duration,v.webkitAudioDecodedByteCount]}")
   print(key,stats,flush=True)
   assert stats[0]>.1 and abs(stats[1]-meta['duration'])<.08 and (key=='game' or stats[2]>0)
  assert not err,err
  wr(ed/'browser.json',dict(master=play,shots=len(b['items']),timeline=True,refs=True,video=a['hash']))
  print('DONE',flush=True)
 except:
  print(err,p.url,p.locator('body').inner_text()[-170:],flush=True);print([s for s in p.locator('body').inner_text().splitlines()if '林中突围'in s or '到荷池'in s or '林战'in s][:20],flush=True);p.screenshot(path=str(ed/'check.jpg'));raise
 finally:brow.close()

