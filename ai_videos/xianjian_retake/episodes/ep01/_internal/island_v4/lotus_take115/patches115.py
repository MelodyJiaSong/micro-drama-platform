from base115 import *
import cv2,numpy as np
cv2.setNumThreads(2)
# Each source interval is in frames at the edit rate. All shots retain sync with their takes except for visual memories.
ops={'second':[('S34-G04-2',0,13,'detail'),('S35-G02-2',20,75,'full')],
     'boarding':[('S34-G03-1',0,21,'foot'),('S34-G03-1',21,192,'full')],
     'inscription':[('S36-G01-2',0,62,'full'),('S36-G01-2',117,192,'full')],
     'return':[('S37-G04-1',0,47,'full'),('S36-G01-2',2,61,'text')],
     'memories':[('S34-G06-2',159,203,'full'),('S34-G02-1',29,63,'full'),('S34-G02-1',66,104,'full')],
     'bridge':[('S37-G06-1',5,158,'follow'),('S37-G06-1',183,264,'follow')]}
def special(seg,f):
 c=seg['adjustments']['custom']
 if c=='sign':
  p=W/seg['key']/'letter.mkv'
  z=read(p.parent/'composite.json')
  assert z['out']==sha(p) and z['original']==seg['sha']
  sp.run(['ffmpeg','-v','error','-y','-nostdin','-i',p,'-vf','trim=start_frame=3:end_frame=264,setpts=PTS-STARTPTS','-an','-c:v','libx264','-crf','14','-preset','veryfast','-threads','4','-g','36','-video_track_timescale','24000',f],check=True)
  return
 log=[];n=0
 tmp=f.with_suffix('.writing.mp4')
 writer=sp.Popen(['ffmpeg','-v','error','-y','-nostdin','-s','1280x720','-f','rawvideo','-pix_fmt','bgr24','-r','24','-i','-','-an','-c:v','libx264','-crf','14','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-g','36','-video_track_timescale','24000',tmp],stdin=sp.PIPE)
 for src,a,b,mode in ops[c]:
  v=W/src/'original.mp4'
  assert sha(v)==read(v.parent/'video.json')['sha']
  log.append([rel(v),sha(v),a,b,mode])
  cap=cv2.VideoCapture(str(v))
  for t in range(b):
   assert cap.grab()
   if t<a:continue
   x=cap.retrieve()[1]
   if mode=='follow' and t>=158:
    # compensate for the actor returning to the near leaf during the bridge reveal
    frac=np.interp(t,[183,192,204,214,222,232,241,250,259,263],[.544,.526,.488,.45,.408,.329,.242,.145,.062,.024])
    ratio=1-frac
    A=np.float32([[ratio,0,1280*frac],[0,ratio,119*frac]])
    x=cv2.warpAffine(x,A,(1280,720),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
   if mode=='detail':
    x=cv2.resize(x[220:652,320:1088],(1280,720),interpolation=cv2.INTER_LANCZOS4)
   if mode=='foot':
    x=cv2.resize(x[309:714,310:1030],(1280,720),interpolation=cv2.INTER_LANCZOS4)
   if mode=='follow' and t<56:
    # Let the seam pick up light only as the second boot presses its centre.
    hsv=cv2.cvtColor(x,cv2.COLOR_BGR2HSV)
    h,sat,val=cv2.split(hsv)
    m=((h>6)&(h<37)&(sat>40)).astype('f')
    m=cv2.GaussianBlur(m,(5,5),1.05)*min(1.,(56-t)/13.)
    neutral=cv2.cvtColor(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
    x=np.clip(x.astype('f')*(1-m[:,:,None])+neutral*(m[:,:,None]*.67),0,255).astype('uint8')
   if mode=='text':
    x=cv2.resize(x[200:488,612:1124],(1280,720),interpolation=cv2.INTER_LANCZOS4)
   writer.stdin.write(x.tobytes());n+=1
  cap.release()
 writer.stdin.close();assert writer.wait()==0 and n==seg['n']
 tmp.replace(f);save(f.with_suffix('.json'),dict(hash=sha(f),ops=log))
