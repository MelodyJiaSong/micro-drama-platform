from episode import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
f=u/'compare';data=read(f/'pair.json')
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding','--mute-audio'])
 p=b.new_page(viewport={'width':1450,'height':820})
 path=next(iter(data['files']))
 url='http://127.0.0.1:8766/file/'+path+'?v='+data['sha256'][:12]
 p.set_default_timeout(17000);p.goto(url,wait_until='domcontentloaded')
 p.wait_for_timeout(1950);print('media',url,p.locator('video').count(),p.locator('body').inner_text()[:142],flush=True)
 v=p.locator('video').first;v.wait_for(state='attached')
 p.wait_for_function('v=>v.readyState>1',arg=v.element_handle())
 init=v.evaluate('''v=>{v.currentTime=0;v.playbackRate=1;v.muted=true;v.play();return [v.videoWidth,v.videoHeight,v.duration]}''')
 assert init[:2]==[1920,676]and abs(init[2]-data['duration'])<.01
 p.wait_for_function('v=>v.ended||v.error',arg=v.element_handle(),timeout=88000)
 status=v.evaluate('''v=>{const q=v.getVideoPlaybackQuality();return {time:v.currentTime,ended:v.ended,err:v.error?.message,frames:q.totalVideoFrames,drops:q.droppedVideoFrames}}''')
 assert status['ended']and abs(status['time']-data['duration'])<.01
 write(f/'played.json',dict(url=url,source=data['sha256'],init=init,status=status))
 print(status)
 b.close()
