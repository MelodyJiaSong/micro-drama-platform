from core import *
from playwright.sync_api import sync_playwright
meta=read(U/'preview.json')
url='http://127.0.0.1:8766'+meta['navigation'][0]['href']
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1460,'height':970});p.goto(url,wait_until='domcontentloaded')
 p.wait_for_function('()=>document.querySelector(".ep-paired")?.readyState>=2')
 v=p.locator('.ep-player video').first
 p.wait_for_timeout(490)
 x=v.evaluate('v=>v.currentTime');assert abs(x-57.33)<.15,x
 print('start',x,url,flush=True)
 v.evaluate('v=>{window.mv=v;v.muted=true;v.playbackRate=1;return v.play()}')
 for sec in (61.68,63.24,69.742,72.19):
  p.wait_for_function('t=>window.mv.currentTime>=t',arg=sec)
  v.screenshot(path=str(H/f'on{int(sec)}.jpg'),quality=87)
 p.wait_for_function('()=>window.mv.currentTime>73.27')
 e=v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
 print('end',e)
 write(H/'watch.json',dict(sha=meta['sha256'],start=x,end=e,url=url));b.close()
