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
 browser=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'])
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
 import time
 y=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/hall082/edit')
 tracelog=y/'browser.jsonl'
 def report(msg):
  with tracelog.open('a',encoding='utf8') as f:f.write(json.dumps({'at':time.time(),'event':msg},ensure_ascii=False)+'\n')
  print(msg,flush=True)
 pg.on('pageerror',lambda e:report(str(e)[:200]))
 pg.on('framenavigated',lambda fr:report(fr.url[:150]))
 pg.on('requestfailed',lambda req:report([req.url[:150],req.failure]))
 pg.on('response',lambda res:report([res.status,res.url[:180],res.headers.get("content-range")]) if 'media?path' in res.url and 'mp4' in res.url else None)
 doc,v=open_movie(T)
 assert v.evaluate('v=>v.currentTime')<.2
 v.evaluate("""v=>{
   const x=window.proof={seen:[],maxTime:0,errors:[],waits:[],chapters:[]}
   v.muted=true
   v.addEventListener('error',()=>x.errors.push(v.error?.message))
   v.addEventListener('waiting',()=>x.waits.push(v.currentTime))
   window.pulse=window.setInterval(()=>{
    const btn=document.querySelector('.ep-timeline .ep-seg.ep-on')
    if (btn) {
      const n=Array.from(document.querySelectorAll('.ep-timeline .ep-seg')).indexOf(btn)
      if (n!==x.seen.at(-1)?.[0]) x.seen.push([n,v.currentTime,btn.title])
    }
    x.maxTime=Math.max(v.currentTime,x.maxTime)
   },30)
   v.playbackRate=2.25
   return v.play()
 }""")
 prev=-1
 for check in range(115):
  pg.wait_for_timeout(4500)
  state=v.evaluate("v=>[v.currentTime,v.duration,v.paused,v.ended,v.error?.code||0,v.readyState,v.networkState,v.buffered.length?v.buffered.end(v.buffered.length-1):0,v.playbackRate,window.proof?.seen?.length,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]")
  report(state)
  if state[3]:break
  assert not state[4],state
  if state[2] or state[0]==prev:
   report(v.evaluate("v=>[v.currentSrc,window.proof?.waits,v.buffered.length,document.visibilityState]"))
   if state[2]:break
   if check>=5 and state[0]==prev and state[5]>1:break
  prev=state[0]
 result=v.evaluate("v=>{clearInterval(window.pulse);return {...window.proof,rate:v.playbackRate,duration:v.duration,end:v.currentTime,error:v.error,quality:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames}}")
 result['source']=doc['sha256']
 result['absent']=sorted(set(range(len(doc['items'])))-{i[0] for i in result['seen']})
 print({k:v for k,v in result.items() if k!='seen'},flush=True)
 assert not result['errors'] and result['error'] is None and result['end']>=345.6
 Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/hall082/edit/playback.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 browser.close()