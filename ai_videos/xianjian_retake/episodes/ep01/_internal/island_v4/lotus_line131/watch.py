from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lotus_take128'))
from units import *
import copy
U=I/'lotus_line131'
N=E/'previews/ep03_lotus_lab129'
O=E/'previews/ep03_lotus_take128'
T=E/'previews/ep03_lotus_take131'
B=E/'previews/ep03_lotus_lab130'
d=read(O/'preview.json');old=Path(d['video'])
assert sha(old)==d['sha256']==read(W/'cutB/cut.json')['sha']
def run(cmd):
 sp.run(['ffmpeg','-y','-nostdin','-loglevel','error']+list(map(str,cmd)),check=True)
from playwright.sync_api import sync_playwright
links=read(U/'urls.json')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows'])
 pg=b.new_page(viewport={'width':1460,'height':900})
 errors=[]
 pg.on('pageerror',lambda e:errors.append(str(e)[:160]))
 pg.on('response',lambda r:errors.append((r.url[:185],r.status)) if r.status>=400 and 'filming.json' not in r.url and r.status!=416 else None)
 assert pg.goto(links['film'],wait_until='domcontentloaded',timeout=75000).ok
 v=pg.locator('.ep-player video').first
 v.wait_for(state='attached',timeout=60000)
 v.evaluate("""v=>{window.times=[];window.check=v;v.addEventListener('timeupdate',()=>times.push(v.currentTime));v.currentTime=0;v.volume=.44;v.muted=false;v.playbackRate=2;return v.play()}""")
 def status():
  return v.evaluate("""v=>[v.currentTime,v.duration,v.paused,v.ended,v.currentSrc,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]""")
 def reach(t):
  for i in range(800):
   check=status()
   if check[0]>=t or check[3]:return check
   pg.wait_for_timeout(300)
  raise RuntimeError(check)
 print('playing',reach(.35),flush=True)
 print('cue',reach(29),flush=True);v.evaluate('v=>v.playbackRate=1')
 pg.screenshot(path=str(U/'water.png'))
 print('reaction',reach(35.4),flush=True)
 pg.screenshot(path=str(U/'shore.png'))
 print('passed',reach(42.5),flush=True)
 pg.get_by_role('button',name='Seedance 镜头与参考',exact=True).click(timeout=6000)
 assert v.evaluate('v=>window.check===v&&!v.paused')
 pg.wait_for_timeout(600)
 print('buttons',pg.get_by_role('button').all_text_contents()[:10],flush=True)
 v.evaluate('v=>{v.playbackRate=2}')
 end=reach(173.75)
 m=v.evaluate('v=>window.times')
 missing=[t['key'] for t in read(T/'preview.json')['items']if not any(t['t']<=v<t['end'] for v in m)]
 print('end',end,missing,errors[:3],flush=True)
 write(U/'watch.json',dict(play=end,missing=missing,errors=errors))
 b.close()