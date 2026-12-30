from common111 import *
from datetime import datetime
def now():return datetime.now().isoformat()

def rawtext(path):return Path(path).read_text('utf8')
from playwright.sync_api import sync_playwright
folder=E/'previews/ep03_grove_final111'
d=read(folder/'preview.json')
url='http://127.0.0.1:8766/episode-preview?path='+rel(folder)+'&v='+d['editVersion']
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1440,'height':946})
 p.set_default_timeout(17000)
 err=[];p.on('pageerror',lambda e:err.append(str(e)[:185]))
 p.goto(url,wait_until='domcontentloaded')
 v=p.locator('.ep-player video').first
 p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 v.evaluate("async v=>{v.muted=true;v.currentTime=0;v.playbackRate=2;await v.play()}")
 p.wait_for_function('()=>document.querySelector(".ep-player video").ended',timeout=143000)
 a=v.evaluate("v=>[v.currentSrc,v.currentTime,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]")
 print(a,err)
 save(W/(d['editVersion']+'-played2.json'),dict(film=d['sha256'],metrics=a,errors=err))
 b.close()
