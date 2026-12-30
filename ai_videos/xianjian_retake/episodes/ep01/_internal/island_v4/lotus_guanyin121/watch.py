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
 x=v.evaluate('v=>v.currentTime');assert abs(x-85.833)<.15,x
 print('start',x,url,flush=True)
 v.evaluate('v=>{window.mv=v;v.muted=false;v.volume=.2;v.playbackRate=1;return v.play()}')
 for sec in (88.24,90.78,92.6,93.77,94.93,96.1):
  p.wait_for_function('t=>window.mv.currentTime>=t',arg=sec)
  v.screenshot(path=str(H/f'on{int(sec)}.jpg'),quality=87)
 p.wait_for_function('()=>window.mv.currentTime>97.8')
 e=v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
 print('end',e)
 allstats=[e]
 for index,at,windows in [(1,120.542,(120.84,121.5,122.56,123.11)),(2,147.833,(148.6,150.6,153.1,154.4,156.04,162.85))]:
  p.goto('http://127.0.0.1:8766'+meta['navigation'][index]['href'],wait_until='domcontentloaded')
  p.wait_for_function('()=>document.querySelector(".ep-paired")?.readyState>=2')
  p.wait_for_timeout(460)
  before=v.evaluate('v=>v.currentTime')
  assert abs(before-at)<.16,(before,at)
  v.evaluate('v=>{window.mv=v;v.muted=false;v.volume=.2;v.playbackRate=1;return v.play()}')
  for sec in windows:
   p.wait_for_function('t=>window.mv.currentTime>=t',arg=sec)
   v.screenshot(path=str(H/f'on{int(sec)}.jpg'),quality=87)
  allstats.append(v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]'))
 write(H/'watch.json',dict(sha=meta['sha256'],start=x,end=e,url=url,clips=allstats));print(allstats);b.close()
