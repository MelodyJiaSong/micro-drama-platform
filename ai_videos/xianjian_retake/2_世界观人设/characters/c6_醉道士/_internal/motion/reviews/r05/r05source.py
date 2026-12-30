import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OPENCV_FFMPEG_THREADS']='1'
from pathlib import Path
import cv2,numpy as np,time,json,hashlib,sys
from datetime import datetime
cv2.setNumThreads(1)
r=Path(__file__).resolve().parent
m=r.parents[1]
paths=[m/'replay'/x/'play.mp4' for x in ('baseline/gift','baseline/trial','control/trial')]
def sheets(p,prefix,st,stop,step,width=320,ncol=5,nrow=6):
 cap=cv2.VideoCapture(str(p),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
 fps=cap.get(cv2.CAP_PROP_FPS)
 height=int(width*cap.get(4)/cap.get(3))
 n=int(cap.get(7))
 start=round(st*fps)
 cap.set(1,start)
 sheetNo=0
 blank=lambda:np.zeros(((height+22)*nrow,width*ncol,3),np.uint8)
 s=blank()
 count=0
 for k in range(start,min(n,round(stop*fps))):
  if not cap.grab():break
  if (k-start)%round(step*fps):continue
  ret,im=cap.retrieve()
  if not ret:break
  x=count%ncol*width
  y=count//ncol*(height+22)
  s[y:y+height,x:x+width]=cv2.resize(im,(width,height),interpolation=cv2.INTER_AREA)
  cv2.putText(s,f'{prefix} {k/fps:06.3f}s #{k}',(x+3,y+height+15),cv2.FONT_HERSHEY_SIMPLEX,0.45,(220,245,255))
  count+=1
  if count==ncol*nrow:
   (r/f'{prefix}{sheetNo}.png').write_bytes(cv2.imencode('.png',s,[cv2.IMWRITE_PNG_COMPRESSION,1])[1].tobytes())
   count=0
   sheetNo+=1
   s=blank()
 if count:(r/f'{prefix}{sheetNo}.png').write_bytes(cv2.imencode('.png',s[:((count+ncol-1)//ncol)*(height+22)],[cv2.IMWRITE_PNG_COMPRESSION,1])[1].tobytes())
 cap.release()
 print(prefix,sheetNo+(count>0),flush=True)
if __name__=='__main__' and sys.argv[1]=='blind':
 sheets(paths[1],'bt',0,24,.4)
 sheets(paths[2],'ct',0,31,.5)
 sheets(paths[0],'gp',0,65,2.2)
 sheets(paths[0],'gt',65,103,.44)
if __name__=='__main__' and sys.argv[1]=='play':
 from playwright.sync_api import sync_playwright
 with sync_playwright() as w:
  b=w.chromium.launch(channel='msedge' if Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe').exists() else 'chrome', headless=True,args=['--autoplay-policy=no-user-gesture-required','--disable-background-networking','--disable-sync','--disable-component-update','--disable-background-timer-throttling','--disable-renderer-backgrounding','--allow-file-access-from-files','--disable-default-apps'])
  page=b.new_page(viewport={'width':680,'height':430},offline=True)
  for p in [paths[int(k)] for k in sys.argv[2:]]:
   dt0=datetime.now().astimezone().isoformat()
   page.goto(p.as_uri(),wait_until='domcontentloaded',timeout=90000)
   rec=page.evaluate("""async ()=>{const v=document.querySelector('video');v.pause();v.currentTime=0;v.controls=false;v.playbackRate=1;v.muted=true;const t=performance.now();let times=[],last=-1;v.addEventListener('timeupdate',()=>{if(Math.floor(v.currentTime)>last){last=Math.floor(v.currentTime);times.push(v.currentTime)}});let done=new Promise((ok,no)=>{v.onended=ok;v.onerror=no});await v.play();await done;const q=v.getVideoPlaybackQuality();return {duration:v.duration,elapsed:(performance.now()-t)/1000,ended:v.ended,rate:v.playbackRate,progress:times,played:[v.played.start(0),v.played.end(v.played.length-1)],total:q.totalVideoFrames,dropped:q.droppedVideoFrames}}""")
   rec.update(start=dt0,file=str(p.relative_to(m)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),finish=datetime.now().astimezone().isoformat())
   with (r/'r05_original.jsonl').open('a',encoding='utf-8') as stream:print(json.dumps(rec),file=stream)
   print({k:v for k,v in rec.items() if k!='progress'},flush=True)
  b.close()
