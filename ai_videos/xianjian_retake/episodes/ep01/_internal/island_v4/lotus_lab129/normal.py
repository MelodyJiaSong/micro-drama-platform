from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'lotus_take128'))
from units import *
from playwright.sync_api import sync_playwright
L=I/'lotus_lab129';N=E/'previews/ep03_lotus_lab129'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'])
 p=b.new_page(viewport={'width':1300,'height':910})
 p.goto(read(L/'browser.json')['url'],wait_until='domcontentloaded')
 p.wait_for_function("()=>document.querySelector('.ep-paired')?.readyState>=2",timeout=50000)
 v=p.locator('.ep-player video').first
 v.evaluate("v=>{v.muted=true;window.v=v;window.times=[];v.addEventListener('timeupdate',()=>times.push(v.currentTime));v.playbackRate=1;v.currentTime=0;return v.play()}")
 p.wait_for_function("()=>window.v.ended",timeout=260000)
 q=p.evaluate("()=>({end:v.currentTime,frames:v.getVideoPlaybackQuality().totalVideoFrames,drops:v.getVideoPlaybackQuality().droppedVideoFrames,times:times})")
 q['missing']=[i+1 for i,a in enumerate(read(N/'preview.json')['items'])if not any(a['t']<=x<a['end'] for x in q['times'])]
 q.pop('times');print(q);write(L/'normal.json',q)
 b.close()