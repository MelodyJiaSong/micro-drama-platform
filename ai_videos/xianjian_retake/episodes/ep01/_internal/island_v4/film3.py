from edit3 import *
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
import time
def source(m):
 path=R/m['path'];assert sha(path)==m['sha']
 proc=subprocess.Popen(['ffmpeg','-v','error','-threads','3','-i',str(path),'-an','-vf','fps=24','-pix_fmt','bgr24','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
 seq=[j for a,b in m['segments']for j in range(a,b)];seen={};ix=-1
 try:
  for v in seq:
   while ix<v:
    b=proc.stdout.read(1280*720*3);ix+=1
    if len(b)!=1280*720*3:raise RuntimeError((path,ix,len(b)))
    if ix>=seq[0]:seen[ix]=np.frombuffer(b,np.uint8).reshape(720,1280,3)
   frame=seen.pop(v)
   # A slightly tighter crop keeps the consent before the swallow legible as a new angle.
   if m['key']=='ep1_s27_g2' and 245<=v<288:
    frame=cv2.resize(frame[30:678,64:1216],(1280,720),interpolation=cv2.INTER_LINEAR)
   if m['key']=='ep1_s37_g1'and 283<=v<399:
    k=max(0,1-(289-v)/6)if v<289 else max(0,1-(v-390)/9)
    frame=cv2.convertScaleAbs(frame,alpha=1+.16*k,beta=70*k)
   yield frame
  for _ in range(m.get("hold",0)):yield frame
  proc.stdout.read();assert proc.wait()==0
 finally:
  if proc.poll()is None:proc.kill();proc.wait()
def frames(o):
 pending=[];count=0
 for j,m in enumerate(o['entries']):
  g=source(m);n=m['overlap'];key=m['key']
  assert len(pending)==n
  for i,prior in enumerate(pending):
   im=next(g);u=.5-.5*math.cos(math.pi*(i+1)/(n+1))
   yield cv2.addWeighted(prior,1-u,im,u,0);count+=1
  pending=[];tail=o['entries'][j+1]['overlap']if j+1<len(o['entries'])else 0
  for ix,im in enumerate(g):
   f=m['start']+n+ix
   if key=='ep1_s39_g1' and f>=m['end']-3:
    im=cv2.convertScaleAbs(im,alpha=1+(3-m['end']+f)*.11,beta=22*(f-m['end']+4))
   if key=='ep1_s40_g1'and ix<5:im=cv2.convertScaleAbs(im,alpha=1+.32*(1-ix/5),beta=86*(1-ix/5))
   if f>=m['end']-tail:pending.append(im)
   else:yield im;count+=1
  assert count+tail==m['end'],(key,count,tail,m['end'])
  print('video',key,count,flush=True)
 assert count==o['frames']
def encode(o):
 subs(o)
 enc=['ffmpeg','-y','-v','error','-threads','3','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-framerate','24','-i','pipe:0','-an','-vf',"subtitles=zh.ass,fade=t=in:s=0:n=9,fade=t=out:s=%d:n=12,format=yuv420p"%(o['frames']-12),'-c:v','libx264','-preset','veryfast','-crf','15.5','-threads','8','-g','48','-keyint_min','12','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','picture.mp4']
 p=subprocess.Popen(enc,cwd=T,stdin=subprocess.PIPE)
 thumbs=T/'thumbs';thumbs.mkdir(exist_ok=True)
 thumbframes={(x['frame']+x['stop'])//2:x['shot']for x in o['markers']}
 for i,a in enumerate(frames(o)):
  p.stdin.write(memoryview(a))
  if i in thumbframes:
   im=cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA)
   cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,85])[1].tofile(str(thumbs/(thumbframes[i]+'.webp')))
 p.stdin.close();assert p.wait()==0
def mux():
 subprocess.run(['ffmpeg','-y','-v','error','-i','picture.mp4','-i','master.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','EP03.mp4'],cwd=T,check=True)
def build():
 import score3
 o=timeline();wr(T/'edit.json',o);print('timeline',o['frames']/24,len(o['lines']),flush=True)
 with ThreadPoolExecutor(2)as pool:
  jobs=[pool.submit(fn,o)for fn in (score3.make,encode)]
  for j in jobs:j.result()
 mux()
if __name__=='__main__':build()
