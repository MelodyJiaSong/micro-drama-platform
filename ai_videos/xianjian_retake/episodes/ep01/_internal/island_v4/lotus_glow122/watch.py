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
 x=v.evaluate('v=>v.currentTime');assert abs(x-130.70833)<.15,x
 print('start',x,url,flush=True)
 v.evaluate('v=>{window.mv=v;v.muted=false;v.volume=.2;v.playbackRate=1;return v.play()}')
 for sec in (131.03,131.4,131.9,132.67,135.61):
  p.wait_for_function('t=>window.mv.currentTime>=t',arg=sec)
  v.screenshot(path=str(H/f'on{int(sec)}.jpg'),quality=87)
 p.wait_for_function('()=>window.mv.currentTime>136.46')
 e=v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
 print('end',e)
 allstats=[e]
 for index,at,windows in [(1,136.70833,(137.22,138.32,139.93,141.37,144.54)),(2,145.541667,(145.87,146.93,148.72,150.51,152.61,155.03)),(3,85.8333,(86.67,88.37,90.75,92.55))]:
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
