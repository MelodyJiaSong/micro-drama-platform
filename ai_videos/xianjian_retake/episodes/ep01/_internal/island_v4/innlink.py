from doorjoin import *
from tidepublish import url
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome',headless=True);pg=br.new_page(viewport={'width':1440,'height':900})
 pg.set_default_timeout(20000)
 results=[]
 for name in ['game_arc_01','ep01_threshold_cut','ep03_shore_and_grove','ep03_grove_playback']:
  p=one.parent/name;q=rd(p/'preview.json');assert (R/q['video']).exists()
  link='http://127.0.0.1:8766'+url(p)
  if name in ('ep01_threshold_cut','ep03_shore_and_grove'):link+='&v='+q['sha256'][:12]
  pg.goto(link,wait_until='domcontentloaded')
  pg.wait_for_function("""n=>document.querySelector('.ep-player video')?.readyState>=2 && decodeURIComponent(document.querySelector('.ep-player video').currentSrc).includes(n)""",arg=q['video'])
  v=pg.locator('.ep-player video').first
  times=v.evaluate("""async v=>{v.muted=true; await v.play();for(let i=0;i<50&&v.currentTime<.32;i++)await new Promise(r=>setTimeout(r,90));v.pause();return [v.currentTime,v.duration,v.webkitAudioDecodedByteCount]}""")
  assert times[0]>.10 and abs(times[1]-q['duration'])<.06 and times[2]>0
  keys=pg.locator('.ep-player .ep-timeline button').count()
  assert keys==len(q['items'])
  hits=pg.locator('[role=treeitem][aria-selected=true]').all_text_contents()
  results.append(dict(url=link,items=keys,play=times,tree=[s[:66]for s in hits][-2:]))
  print(name,times,keys,[s[:46]for s in hits][-2:],flush=True)
 save(I/'angles/native/public.json',results)
 br.close()
