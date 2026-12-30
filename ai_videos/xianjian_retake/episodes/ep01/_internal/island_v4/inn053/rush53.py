from gate53 import *
import cv2,numpy as np
from pathlib import Path
from itertools import chain
from fractions import Fraction
cv2.setNumThreads(2)
def scan(k):
 d=W/k
 if not (d/'video.json').is_file() or (d/'measured.json').is_file():return
 item=read(d/'video.json');v=d/'original.mp4'
 assert sha(v)==item['sha']
 media=item['probe']
 vstream=next(x for x in media['streams']if x['codec_type']=='video')
 assert any(x['codec_type']=='audio'for x in media['streams'])
 rate=float(Fraction(vstream['r_frame_rate']))
 cap=cv2.VideoCapture(str(v),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
 n=int(cap.get(7));images=[];lumas=[];diffs=[];last=None
 moments=list(map(int,np.linspace(2,n-3,10)))
 for j in range(n):
  ok,frame=cap.read();assert ok
  thumb=cv2.resize(frame,(128,72),interpolation=cv2.INTER_AREA)
  brightness=cv2.cvtColor(thumb,cv2.COLOR_BGR2GRAY)
  lumas.append(round(float(brightness.mean()),2))
  if last is not None:diffs.append((j,round(float(np.abs(thumb.astype('f')-last).mean()),2)))
  last=thumb.astype('f')
  if j in moments:images.append(cv2.resize(frame,(320,180),interpolation=cv2.INTER_AREA))
 cap.release()
 cuts=[i for i,s in diffs if s>15 and s==max(z for _,z in diffs[max(i-5,0):i+4]) and s>2.3*np.median([z for _,z in diffs[max(i-7,0):i+6]])]
 audio=sp.check_output(['ffmpeg','-v','error','-i',v,'-map','0:a:0','-f','f32le','-ac','1','-ar','24000','-'])
 a=np.frombuffer(audio,'<f4')
 level=lambda x:round(float(10*np.log10(np.mean(x*x)+1e-11)),2)
 vals=[level(a[i:i+2400]) for i in range(0,len(a),2400)]
 assert len(images)==10
 assert cv2.imwrite(str(d/'contact.jpg'),np.vstack([np.hstack(images[i:i+5]) for i in (0,5)]),[1,94])
 save(d/'measured.json',dict(sha=item['sha'],fps=rate,frames=n,extrema=[min(lumas),max(lumas)],width=vstream['width'],height=vstream['height'],audible=level(a),peak=max(vals),audio=vals,cuts=cuts,framesChecked=moments,static=[i for i,dif in diffs if dif<.08]))
 print(k,rate,n,'cuts',cuts,'avg/peak',level(a),max(vals),flush=True)
def single():
 for k in keys:scan(k)
def early():
 while not (W/'progress.json').is_file():
  if len(list(W.glob('*/sent.json')))>=len(keys)-1:break
  todo=[]
  for k in keys:
   d=W/k
   if not (d/'receipt.json').is_file() or (d/'video.json').is_file():continue
   f=d/'status.json'
   if (f.exists()and time.time()-f.stat().st_mtime>=75)or(not f.exists()and time.time()-(d/'receipt.json').stat().st_mtime>=135):todo.append(k)
  if todo:
   with ThreadPoolExecutor(2) as pool:list(pool.map(collect,todo))
   single()
  time.sleep(20)
if __name__=='__main__':
 if 'early'in sys.argv:early()
 single()

