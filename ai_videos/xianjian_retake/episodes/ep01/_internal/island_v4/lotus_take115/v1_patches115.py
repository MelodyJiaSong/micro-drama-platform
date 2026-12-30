from base115 import *
import cv2,numpy as np
cv2.setNumThreads(2)
# Each source interval is in frames at the edit rate. All shots retain sync with their takes except for visual memories.
ops={'inscription':[('S36-G01-2',0,62,'full'),('S36-G01-2',117,192,'full')],
     'return':[('S37-G04-1',0,47,'full'),('S36-G01-2',2,61,'text')],
     'memories':[('S34-G06-2',159,203,'full'),('S34-G02-1',29,63,'full'),('S34-G02-1',66,104,'full')],
     'bridge':[('S37-G06-1',5,264,'follow')]}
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
    frac=np.interp(t,[158,166,180,192,208,218,230,242,256,263],[.326,.304,.254,.209,.121,.073,.028,.009,0,0])
    ratio=1-frac
    A=np.float32([[ratio,0,1280*frac],[0,ratio,235*frac]])
    x=cv2.warpAffine(x,A,(1280,720),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
   if mode=='text':
    x=cv2.resize(x[200:488,612:1124],(1280,720),interpolation=cv2.INTER_LANCZOS4)
   writer.stdin.write(x.tobytes());n+=1
  cap.release()
 writer.stdin.close();assert writer.wait()==0 and n==seg['n']
 tmp.replace(f);save(f.with_suffix('.json'),dict(hash=sha(f),ops=log))
