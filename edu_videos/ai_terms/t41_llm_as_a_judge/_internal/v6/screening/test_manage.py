from playwright.sync_api import sync_playwright
from pathlib import Path
import json
base=Path(__file__).resolve().parents[3]
dest=base/'previews/atlas-v6'
meta=json.loads((dest/'audio_preview.json').read_text('utf8'))
url='http://127.0.0.1:5174/episode-preview?path='+dest.relative_to(base.parents[2]).as_posix()+'&audio=1'
print(url,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(channel="msedge")
    tab=b.new_page(viewport={'width':1390,'height':930})
    tab.on('pageerror',lambda e:print(str(e)[:200]))
    tab.goto(url,wait_until='domcontentloaded')
    try:
        tab.wait_for_function("document.querySelector('.ep-audio-stage audio')?.duration>0 && document.querySelector('.ep-audio-frame img')?.naturalWidth>0",timeout=12000)
    except:
        print(tab.locator('body').inner_text()[:380]);raise
    a=tab.locator('.ep-audio-stage audio')
    print(a.evaluate('a=>a.duration'),tab.locator('.ep-seg').count(),tab.locator('.ep-scene-timeline button').count(),flush=True)
    assert abs(a.evaluate('a=>a.duration')-meta['duration'])<.25
    a.evaluate('a=>{a.muted=true;return a.play()}')
    tab.wait_for_function("document.querySelector('audio').currentTime>1.7 && document.querySelector('.ep-audio-cue')",timeout=6000)
    a.evaluate('a=>a.pause()')
    for i in [0,8,16,24,32,40,48,56,64,71]:
        a.evaluate('(a,t)=>a.currentTime=t',meta['items'][i]['t']+2)
        tab.wait_for_function("i=>document.querySelectorAll('.ep-seg')[i]?.classList.contains('ep-on')&&document.querySelector('.ep-audio-frame img')?.naturalWidth>0",arg=i,timeout=5000)
    a.evaluate('a=>{a.currentTime=a.duration-.75;return a.play()}')
    tab.wait_for_function("document.querySelector('audio').ended",timeout=5000)
    print('end ok')
    b.close()
