from pathlib import Path
import datetime,time,sys,json
r=Path(__file__).resolve().parent;m=r.parents[1];c=m.parents[1]
sys.path.insert(0,str(m))
from playcheck import playback,browser,sha,sync_playwright,link
p=c/'actions'/'a624'/'ref'/'unity'/'v006'/'color.mp4'
with sync_playwright() as api:
 chrome=browser(api)
 try:
  page=chrome.new_page(viewport=dict(width=1280,height=800))
  try:
   info=playback(page,p)
   (r/'a624_color.played.json').write_text(json.dumps(info,indent=2))
   print(info['duration'],info['total'],info['dropped'],info['wall'],flush=True)
  except Exception as e:
   print(type(e).__name__,str(e)[:160],flush=True)
   page.goto(p.as_uri(),timeout=60000)
   page.evaluate("async()=>{let v=document.querySelector('video');v.muted=true;v.currentTime=0;v.playbackRate=1;await v.play()}")
   page.wait_for_function("()=>document.querySelector('video').ended",polling=100,timeout=60000)
   info=page.evaluate("()=>{let v=document.querySelector('video'),q=v.getVideoPlaybackQuality();return {duration:v.duration,total:q.totalVideoFrames,dropped:q.droppedVideoFrames,rate:v.playbackRate,time:v.currentTime,ended:v.ended}}")
   info['sha256']=sha(p)
   (r/'a624_color.local.json').write_text(json.dumps(info,indent=2))
   print(info,flush=True)
 finally:chrome.close()
