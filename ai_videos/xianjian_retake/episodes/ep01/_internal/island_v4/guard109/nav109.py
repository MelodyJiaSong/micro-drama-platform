from base109 import *
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1536,'height':960})
 p.set_default_timeout(14000)
 err=[];p.on('pageerror',lambda e:err.append(str(e)[:185]))
 rec=[]
 for target,index,mode in [(out,31,''),(out,43,'&view=seedance'),(game,0,'')]:
  d=rd(target/'preview.json')
  shot=d['items'][index]
  url='http://127.0.0.1:8766/episode-preview?path='+rel(target)+'&v='+d['editVersion']+('&scene='+shot['chapter']+'&shot='+shot['shot'] if index else '')+mode
  p.goto(url,wait_until='domcontentloaded')
  p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
  p.wait_for_timeout(850)
  v=p.locator('.ep-player video').first;v.evaluate("v=>v.pause()")
  stamp=v.evaluate("v=>v.currentTime")
  print(url,p.locator('.ep-now-id').first.inner_text(),stamp,flush=True)
  p.screenshot(path=str(W/('nav-%d.jpg'%index)),quality=74)
  txt=p.locator('body').inner_text()
  print(txt[:340])
  assert abs(stamp-shot['t'])<1.5
  if mode:assert p.locator('.sd-select select').input_value()=='G10'
  if target==game:
   v.evaluate('async v=>{v.muted=true;await v.play()}')
   p.wait_for_function('()=>document.querySelector(".ep-player video").ended',timeout=22000)
   assert p.locator('.ep-seg').count()==6
  rec.append(dict(url=url,stamp=stamp,nav=[s for s in txt.splitlines() if '迎风反击' in s or '奋力暴击' in s]))
 print(err,flush=True);save(W/'nav.json',dict(checks=rec,errors=err))
 b.close()
