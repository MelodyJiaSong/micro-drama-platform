from playwright.sync_api import sync_playwright
from pathlib import Path
import json,hashlib
P=Path('ai_videos/xianjian_retake/episodes/ep01/previews')
F=P/'ep01_hall080';T=P/'ep01_hall082_cut';L=P/'ep01_hall082_pair'
read=lambda p:json.loads(p.read_bytes())
base='http://127.0.0.1:8766'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 pg=browser.new_page(viewport={'width':1440,'height':1000});pg.set_default_timeout(30000)
 def open_movie(folder,extra=''):
  doc=read(folder/'preview.json')
  assert sha(doc['video'])==doc['sha256']
  url=f"{base}/episode-preview?path={folder.as_posix()}&v={doc['sha256'][:12]}"+extra
  assert pg.goto(url,wait_until='domcontentloaded').ok
  pg.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=1")
  v=pg.locator('.ep-player video').first
  assert doc['video'] in v.evaluate('v=>decodeURIComponent(v.currentSrc)')
  pg.wait_for_timeout(450)
  print(url,v.evaluate("v=>[v.duration,v.currentTime,v.error]"),flush=True)
  assert abs(v.evaluate('v=>v.duration')-doc['duration'])<.06
  v.evaluate("v=>v.muted=true")
  return doc,v
 def nav(doc,v,chosen):
  buttons=pg.locator('.ep-timeline .ep-seg')
  assert buttons.count()==len(doc['items'])
  for k in chosen:
   item=doc['items'][k];btn=buttons.nth(k);btn.click()
   v.evaluate('v=>v.pause()');pg.wait_for_timeout(110)
   t=v.evaluate('v=>v.currentTime')
   assert 'ep-on' in btn.get_attribute('class') and abs(item['t']-t)<.32,(k,t,item['t'])
   print(btn.get_attribute('title'),t,flush=True)
 def play_to(v,t,stop):
  v.evaluate('(el,t)=>{el.currentTime=t;return el.play()}',t)
  pg.wait_for_function("t=>document.querySelector('.ep-player video').currentTime>=t",arg=stop,timeout=50000)
  assert v.evaluate('el=>!el.error')
 if 'edit' in __import__('sys').argv:
  doc,v=open_movie(T)
  assert v.evaluate('v=>v.currentTime')<.2
  nav(doc,v,[0,47,49,52,53,54,69,78,96,105,114])
  play_to(v,343,345.5)
  pg.wait_for_function("()=>document.querySelector('.ep-player video').ended")
  doc,v=open_movie(T,'&scene=s2&shot=st7')
  assert abs(v.evaluate("v=>v.currentTime")-143.9167)<.2
  play_to(v,133,149)
  doc,v=open_movie(L)
  nav(doc,v,[0,3,4])
  btn=pg.locator('.sd-switch button');btn.last.click();pg.wait_for_timeout(350)
  assert v.evaluate('v=>v.paused')
  g=doc['seedance']['groups'][0]
  assert g['shots'][-1]['text'] in pg.locator('.sd-pane').text_content()
  for ref in g['inputs']:
   res=pg.request.get(base+"/api/media?path="+ref["path"])
   assert res.ok and hashlib.sha256(res.body()).hexdigest()==ref['sha256']
  play_to(v,0,1)
  btn.first.click();pg.wait_for_timeout(350)
  assert v.evaluate("v=>v.currentTime>1 && !v.paused")
  pg.wait_for_function("()=>document.querySelector('.ep-player video').ended")
 if 'audio' in __import__('sys').argv:
  notes=read(T/'audio_preview.json');assert sha(notes['audio'])==notes['sha256']
  url=f"{base}/episode-preview?path={T.as_posix()}&v={notes['sha256'][:12]}&audio=1&scene=s2&shot=st7"
  assert pg.goto(url,wait_until='domcontentloaded').ok
  pg.wait_for_function("()=>document.querySelector('.ep-player audio')?.readyState>=1")
  a=pg.locator('.ep-player audio').first
  pg.wait_for_timeout(600)
  print(url,a.evaluate("a=>[a.duration,a.currentTime,a.error]"),flush=True)
  assert abs(a.evaluate('a=>a.currentTime')-143.9167)<.23
  assert abs(a.evaluate('a=>a.duration')-345.625)<.07
  pg.wait_for_function('()=>document.querySelector(".ep-audio-frame img")?.naturalWidth>0')
  a.evaluate("a=>{a.muted=true;return a.play()}")
  pg.wait_for_function("()=>document.querySelector('.ep-player audio').currentTime>146.8")
  assert a.evaluate("a=>!a.error")
  a.evaluate('a=>a.pause()')
  nav(notes,a,[0,49,53,114])
 if 'scene' in __import__('sys').argv:
  for route in ['/video-review/episodes/xianjian_retake/ep01','/video-review/scenes/xianjian_retake/ep01/s2']:
   assert pg.goto(base+route,wait_until='domcontentloaded').ok
   print(route,pg.locator('body').inner_text()[:390],flush=True)
  doc,v=open_movie(F)
  play_to(v,0,8.8)
  pg.wait_for_function("()=>document.querySelector('.ep-player video').ended")
 browser.close()
 print('OK',flush=True)