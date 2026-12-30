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

from copy import deepcopy
import shutil
V=W/'motion'
M=P/'ep01_inn056_blender'
M.mkdir(exist_ok=True)
A=F/'audio_preview.json'
q=read(A)
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
assert sha(A)=='42c269e6f60c5551aa17dad310bd5a447dc12b88cc0a131af42f3bd4b656ebee'

from playwright.sync_api import sync_playwright
from tools import video_review as vr
out=read(M/'preview.json')
base='http://127.0.0.1:8766'
url=base+'/episode-preview?path='+M.as_posix()+'&v='+out['editVersion']
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 p=b.new_page(viewport={'width':1440,'height':920})
 p.goto(url)
 p.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
 p.wait_for_timeout(1450)
 v=p.locator('.ep-player video').first
 assert out['editVersion'] in v.evaluate('v=>v.currentSrc')
 buttons=p.locator('.ep-timeline button.ep-seg')
 print(buttons.count(),p.locator('body').inner_text()[-320:],flush=True)
 assert buttons.count()==6
 for i,it in enumerate(q['items']):
  buttons.nth(i).click()
  p.wait_for_timeout(340)
  v.evaluate("v=>v.pause()")
  print(i,v.evaluate('v=>v.currentTime'),p.locator('.ep-now-id').first.inner_text(),flush=True)
  assert abs(it['t']-v.evaluate('v=>v.currentTime'))<.75 and 'ep-on' in buttons.nth(i).get_attribute('class')
 v.evaluate("async v=>{v.currentTime=0;v.playbackRate=1;await v.play()}")
 p.wait_for_timeout(1270)
 p.screenshot(path=str(W/'webM.jpg'))
 p.wait_for_function('()=>document.querySelector(".ep-player video")?.ended',timeout=55000)
 print(v.evaluate('v=>[v.ended,v.duration,v.currentTime,v.error?.message,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]'),flush=True)
 b.close()
assert out['seedance']['groups']==q['seedance']['groups']
assert not any(f['kind']=='video' for g in q['seedance']['groups'] for f in g['inputs'])
ep=Episode('xianjian_retake','ep01')
print(ep.current()[0],url)

