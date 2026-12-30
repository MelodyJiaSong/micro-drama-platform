from core import *
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 page=b.new_page(viewport={"width":1536,"height":928})
 page.goto(read(H/'browser.json')['url'],wait_until="domcontentloaded")
 page.wait_for_function('()=>document.querySelector(".ep-paired")?.readyState>=2')
 player=page.locator('.ep-player video').first
 player.evaluate("v=>{v.currentTime=176;v.playbackRate=1;v.muted=true;return v.play()}")
 page.wait_for_timeout(560)
 code="v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]"
 start=player.evaluate(code)
 page.wait_for_function('()=>document.querySelector(".ep-paired").currentTime>=194')
 end=player.evaluate(code);print(start,end)
 write(H/'realtime.json',dict(start=start,end=end))
 b.close()