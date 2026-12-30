from common111 import *
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8766/episode-preview?path='
with sync_playwright()as h:
 b=h.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1500,'height':980});p.set_default_timeout(17000)
 err=[];p.on('pageerror',lambda e:err.append(str(e)[:150]))
 film='film'in sys.argv
 links={};long='watch'in sys.argv
 for folder,scene,shot,t in ([('ep03_spell_game111','s2','st1',7.8),('ep03_grove_final111','s33','st2',84.708),('ep03_grove_final111','s33','st12',97)] if film else [('ep03_lotus_game110','s3','st1',59.6),('ep03_lotus110','s37','st27',381.916667),('ep03_lotus110','s34','st6',39.5833)]):
  a='lotus110' in folder;f=E/'previews'/folder;d=read(f/('audio_preview.json'if a else 'preview.json'))
  u=base+rel(f)+('&audio=1'if a else '')+'&v='+d['editVersion']+'&scene='+scene+'&shot='+shot
  if '_game' in folder:u=u.split('&scene=')[0]
  p.goto(u,wait_until='domcontentloaded');p.wait_for_function('()=>document.querySelector(".ep-player video,.sr-stage audio")?.readyState>=2')
  p.wait_for_timeout(820);v=p.locator('.ep-player video,.sr-stage audio').first
  selected=p.locator('[aria-selected=true][data-path]').all_text_contents()
  if '_game' in folder:
   idx=next(i for i,x in enumerate(d['items']) if x['chapter']==scene and x['shot']==shot)
   assert abs(v.evaluate("v=>v.currentTime"))<.12
   if p.locator('.ep-seg').count()==len(d['items']):p.locator('.ep-seg').nth(idx).click()
   else:v.evaluate('(v,t)=>v.currentTime=t',t)
   v.evaluate('v=>v.pause()')
  stats=v.evaluate('v=>[v.currentTime,v.duration,v.paused]');print(folder,scene,shot,t,stats,selected,flush=True)
  links[u]=[stats,selected]
  assert abs(t-stats[0])<1.5 and abs(stats[1]-d['duration'])<.12
  if not a and not film:
   v.evaluate("async v=>{v.currentTime=0;v.muted=true;v.playbackRate=3;await v.play()}")
   p.wait_for_function('()=>document.querySelector(".ep-player video").ended',timeout=42000)
 save(W/('film-links.json' if film else 'story-links.json'),dict(at=now(),links=links,errors=err))
 if long:
  v.evaluate("""async v=>{window.missing=[];window.pics=[];v.muted=true;v.currentTime=0;v.playbackRate=2;v.addEventListener("timeupdate",()=>{let i=document.querySelector(".sr-picture img");if(!i?.naturalWidth||!i.complete) window.missing.push(v.currentTime);else if(!window.pics.includes(i.alt))window.pics.push(i.alt)});await v.play()}""")
  p.wait_for_function('()=>document.querySelector(".sr-stage audio").ended',timeout=270000)
  hits=p.evaluate('()=>[window.missing,window.pics]')
  save(W/'watched.json',dict(at=now(),duration=v.evaluate('v=>v.currentTime'),pages=hits,errors=err,version=d['editVersion']))
  print('played',len(hits[1]),len(hits[0]),err,flush=True)
 b.close()
