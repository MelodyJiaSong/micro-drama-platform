from base53 import *
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page();p.goto(read(W/'delivery.json')['urls'][0],wait_until='domcontentloaded')
 p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 v=p.locator('.ep-player video').first
 v.evaluate('''async v=>{window.cov=[];v.addEventListener('timeupdate',()=>window.cov.push(v.currentTime));v.muted=true;v.playbackRate=2.5;await v.play()}''')
 p.wait_for_function('()=>document.querySelector(".ep-player video").ended',timeout=115000)
 d=read(E/'previews/ep01_inn053/preview.json');cov=p.evaluate('window.cov')
 missed=[x['key']for x in d['items'] if not any(x['t']<=z<x['end']for z in cov)]
 stats=v.evaluate('v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
 print(stats,missed);save(W/'raw-final.json',dict(sha=d['sha256'],missed=missed,stats=stats,muted=True))
 b.close()
