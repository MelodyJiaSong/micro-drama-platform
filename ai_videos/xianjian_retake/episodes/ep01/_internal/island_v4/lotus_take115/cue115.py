from select115 import *
out=scene
from playwright.sync_api import sync_playwright
d=read(out/'preview.json')
url=read(W/'web_35.json')['url']+'&scene=s37&shot=st27'
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1380,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)[:80]))
 p.goto(url,wait_until='domcontentloaded');p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 v=p.locator('.ep-player video').first;p.wait_for_timeout(530)
 get=lambda:v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
 pre=get()
 v.evaluate('async v=>{v.muted=true;v.playbackRate=1;await v.play()}')
 p.wait_for_function('()=>document.querySelector(".ep-player video").currentTime>186.6')
 p.screenshot(path=str(W/'lastcue.jpg'),quality=82)
 p.wait_for_function('()=>document.querySelector(".ep-player video").currentTime>204.75')
 post=get()
 print('normal speed',pre,post,errors)
 save(W/'cue.json',dict(src=d['sha256'],before=pre,after=post,errors=errors))
 b.close()

