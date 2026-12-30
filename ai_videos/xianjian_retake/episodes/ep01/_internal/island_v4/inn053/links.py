from base53 import *
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 b=pw.chromium.launch(channel="chrome",headless=True)
 pages=[]
 for url in read(W/'delivery.json')['urls'][:2]:
  p=b.new_page(viewport=dict(width=1200,height=900))
  p.goto(url,wait_until='domcontentloaded')
  p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
  v=p.locator('.ep-player video').first
  v.evaluate('''async v=>{window.sample=[];v.addEventListener('timeupdate',()=>window.sample.push(v.currentTime));v.muted=true;v.playbackRate=3;v.currentTime=0;await v.play()}''')
  pages.append((p,v))
 for j in range(36):
  time.sleep(6)
  stats=[v.evaluate('v=>[v.currentTime,v.duration,v.paused,v.playbackRate,v.ended,v.readyState,v.error?.message]')for _,v in pages]
  print(now(),stats,flush=True)
  if all(x[4]for x in stats):break
  for (p,v),s in zip(pages,stats):
   if not s[4]and s[2]:v.evaluate('v=>v.play()')
 save(W/'links-test.json',dict(results=stats,times=[p.evaluate('window.sample')for p,_ in pages]))
 b.close()
