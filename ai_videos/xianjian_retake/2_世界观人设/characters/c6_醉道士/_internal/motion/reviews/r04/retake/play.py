from evidence import *
import sys,os,time,json,datetime,hashlib
from pathlib import Path
R=Path(__file__).parent.resolve()
def now():return datetime.datetime.now().astimezone().isoformat()
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=None
 for channel in ['msedge','chrome',None]:
  try:
   b=pw.chromium.launch(channel=channel,headless=True,args=['--mute-audio','--disable-background-networking','--disable-extensions','--disable-background-timer-throttling','--autoplay-policy=no-user-gesture-required'])
   break
  except Exception as e:print(str(e)[:140])
 assert b is not None
 page=b.new_page(viewport={'width':1280,'height':720})
 page.context.set_offline(True)
 for key,p in [(s.name[:5]+'_'+v,s/f'ref/unity/v008/{v}.mp4') for s in S for v in ['color','white']]:
  if (R/(key+'_play.json')).is_file() and js(R/(key+'_play.json'))['sha256']==sha(p):continue
  old(p,js(x/'inputs.json')[p.relative_to(c).as_posix()])
  start=now()
  page.goto(p.as_uri(),wait_until='domcontentloaded')
  d=page.evaluate("""async()=>{let v=document.querySelector('video'); v.muted=true;v.pause();v.playbackRate=1;v.currentTime=0; let times=[],a=performance.now();v.onerror=()=>{throw Error('decode error')}; function cb(now,meta){times.push([Math.round(now-a),meta.mediaTime,meta.presentedFrames]);v.requestVideoFrameCallback(cb)};v.requestVideoFrameCallback(cb);return new Promise(async(resolve,reject)=>{v.onended=()=>{let q=v.getVideoPlaybackQuality();resolve({elapsed:(performance.now()-a)/1000,duration:v.duration,rate:v.playbackRate,played:[v.played.start(0),v.played.end(0)],total:q.totalVideoFrames,dropped:q.droppedVideoFrames,times})};v.onerror=()=>reject(v.error.message);try{await v.play()}catch(e){reject(String(e))}})}""")
  d.update(start=start,end=now(),key=key,engine=channel,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
  (R/(key+'_play.json')).write_text(json.dumps(d),encoding='utf8')
  print({k:v for k,v in d.items() if k!='times'})
 b.close()
