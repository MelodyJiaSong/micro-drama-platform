from core import *
from playwright.sync_api import sync_playwright
d=read(U/'preview.json')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1260,'height':900})
 p.goto('http://127.0.0.1:8766'+d['navigation'][0]['href'],wait_until='domcontentloaded')
 p.wait_for_function('()=>document.querySelector(".ep-paired")?.readyState>=3')
 v=p.locator('.ep-player video').first;p.wait_for_timeout(430)
 print('t',v.evaluate('v=>v.currentTime'),flush=True)
 v.evaluate("""v=>{window.v=v;v.volume=.2;v.playbackRate=1;v.muted=false;window.track=[];function cb(t,d){window.track.push(d.mediaTime);if(d.mediaTime<156)v.requestVideoFrameCallback(cb)}v.requestVideoFrameCallback(cb);return v.play()}""")
 p.wait_for_function('()=>window.v.currentTime>156.2',timeout=39000)
 v.evaluate("v=>v.pause()")
 metrics=v.evaluate("v=>[v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]")
 print('done',metrics,flush=True)
 frames=p.evaluate('window.track')
 coverage=[x['key'] for x in d['items']if 130<x['t']<156 and not any(x['t']<=f<x['end']for f in frames)]
 nav=p.locator('[aria-selected=true][data-path]').all_text_contents()
 write(H/'replay.json',dict(sha=d['sha256'],metrics=metrics,missing=coverage,nav=nav))
 assert not coverage and any('循光踏阵' in q for q in nav)
 b.close()
