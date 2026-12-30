from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn056')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn055_cut/preview.json')
src=Path(d['video'])
master=I/'inn054/mix.wav'

def frame(p,k):
 c=cv2.VideoCapture(str(p)); c.set(1,k); ok,img=c.read();c.release();assert ok;return img
def sheet(p,ks,name,w=340,n=3):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))

from tools.scene_review import Episode,Scene
E=P.parent
F=P/'ep01_inn056_inputs'
F.mkdir(exist_ok=True)
R=F/'_internal'
R.mkdir(exist_ok=True)
old=read(P/'ep01_inn053/preview.json')['seedance']

from playwright.sync_api import sync_playwright
folder=P/'ep01_inn056_cut'
d=read(folder/'preview.json')
url=f"http://127.0.0.1:8766/episode-preview?path={folder.as_posix()}&v={d['editVersion']}"
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 pg=b.new_page()
 pg.set_default_timeout(25000)
 errors=[]
 pg.on('response',lambda r: errors.append([r.status,r.url[:145]]) if r.status>=400 else None)
 assert pg.goto(url).ok
 pg.wait_for_selector('video',state='attached')
 v=pg.locator("video").first
 print(v.evaluate('v=>[v.currentSrc, v.duration]'),flush=True)
 print(pg.locator('body').inner_text()[:190],flush=True)
 pg.wait_for_timeout(800)
 assert d['editVersion'] in v.evaluate('v=>v.currentSrc')
 for t in [0,137,142,146,189,192,208,217,222,343]:
  v.evaluate('(v,t)=>{v.currentTime=t;v.muted=true;return v.play()}',t)
  for _ in range(40):
   if v.evaluate("v=>v.currentTime")>t+.18:break
   pg.wait_for_timeout(120)
  assert v.evaluate("v=>v.currentTime")>t+.18
  v.evaluate('v=>v.pause()')
 print('seeks OK',errors,flush=True)
 v.evaluate('v=>{v.currentTime=0;v.playbackRate=8;return v.play()}')
 for _ in range(320):
  if v.evaluate("v=>v.ended"):break
  pg.wait_for_timeout(500)
 assert v.evaluate("v=>v.ended")
 result=v.evaluate('v=>[v.currentTime,v.error,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]')
 print(result,errors)
 (W/'play.json').write_text(json.dumps(dict(hash=d['sha256'],end=result,errors=errors)))
 b.close()
