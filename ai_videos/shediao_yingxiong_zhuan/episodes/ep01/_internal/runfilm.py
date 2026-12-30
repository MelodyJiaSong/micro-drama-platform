from pathlib import Path
from playwright.sync_api import sync_playwright
import time,json
I=Path(__file__).resolve().parent;R=I.parents[4];E=I.parent
url='http://127.0.0.1:8766/episode-preview?path='+E.relative_to(R).as_posix()+'/previews/'
with sync_playwright()as p:
 b=p.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required']);t=b.new_page(viewport={'width':1600,'height':950});t.goto(url+'cine_v2');v=t.locator('.ep-player video').first
 t.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2');t.wait_for_timeout(1500)
 t0=time.time();v.evaluate("v=>{v.currentTime=0;v.playbackRate=1;return v.play()}")
 out=[]
 for j in [4,35,60,69,93,119,145,157,178]:
  t.wait_for_function('n=>document.querySelector(".ep-player video").currentTime>n',arg=j,timeout=48000)
  shot=t.locator('.ep-seg.ep-on').first.get_attribute('title')
  snapshot=v.evaluate('v=>[v.currentTime,v.playbackRate,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
  entry=[time.time()-t0,shot,*snapshot]
  out.append(entry);print(entry,flush=True)
 t.wait_for_function("()=>document.querySelector('.ep-player video').ended")
 out.append([time.time()-t0,v.evaluate('v=>[v.played.length,v.played.start(0),v.played.end(0),v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')])
 (I/'v2/runtime.json').write_text(json.dumps(out,ensure_ascii=False),'utf8')
 print(out[-1],flush=True);b.close()