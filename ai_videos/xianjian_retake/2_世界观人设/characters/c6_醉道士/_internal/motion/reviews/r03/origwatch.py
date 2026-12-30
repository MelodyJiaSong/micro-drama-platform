from pathlib import Path
import datetime, time, json, sys, hashlib
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
base=root.parents[1]/"replay"/"baseline"
with sync_playwright() as p:
    chrome=p.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking','--disable-sync','--disable-features=MediaRouter','--disable-component-update','--mute-audio','--autoplay-policy=no-user-gesture-required'])
    page=chrome.new_page(viewport={"width":1280,"height":800})
    page.route('http*://**',lambda route: route.abort())
    for name in sys.argv[1:]:
        src=base/name/'play.mp4'
        start=0
        print(name,start,flush=True)
        page.goto(src.as_uri(),wait_until='load',timeout=40000)
        t0=time.perf_counter()
        data=page.evaluate("""async (start) => {
          const v=document.querySelector('video'); v.muted=true; v.pause();v.currentTime=start;v.playbackRate=1;
          const t=performance.now();
          return await new Promise((resolve,reject)=>{
             v.onended=()=>resolve({s:v.currentTime,duration:v.duration,rate:v.playbackRate,elapsed:(performance.now()-t)/1000,frames:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames})
             v.onerror=()=>reject(String(v.error?.message))
             v.play().catch(reject)
          })}""",start)
        data.update(start=start,filename=src.relative_to(base).as_posix(),sha256=hashlib.sha256(src.read_bytes()).hexdigest(),finished=datetime.datetime.now().astimezone().isoformat())
        print(data,flush=True)
        with (root/'origwatch.jsonl').open('a',encoding='utf8') as f: print(json.dumps(data),file=f)
    chrome.close()
