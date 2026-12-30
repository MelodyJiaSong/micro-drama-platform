from pathlib import Path
import json,time
from playwright.sync_api import sync_playwright
I=Path(__file__).resolve().parent;E=I.parent;url='http://127.0.0.1:8766/episode-preview?path='+E.relative_to(I.parents[4]).as_posix()+'/previews/'
results={}
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 for k in ['film_v1','board_v1']:
  page=b.new_page();page.goto(url+k);v=page.locator('.ep-player video').first
  v.evaluate('v=>{v.currentTime=108.5;return v.play()}')
  t=time.perf_counter();a=v.evaluate('v=>v.currentTime')
  page.wait_for_timeout(7200);data=v.evaluate('v=>[v.currentTime,v.playbackRate,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames,v.videoWidth]');data.extend([data[0]-a,time.perf_counter()-t]);results[k]=data;print(k,data,flush=True);page.close()
 b.close()
(I/'v2/clock.json').write_text(json.dumps(results),'utf8')