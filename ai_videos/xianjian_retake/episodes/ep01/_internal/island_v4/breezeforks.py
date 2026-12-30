from breezecut import *
import cv2
def boltclip():
 k='ep1_s40_g1';src=getsource(k)
 first=168;last=191
 buf=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','3','-i',src,'-an','-vf','fps=24,trim=start_frame=58:end_frame=192,setpts=PTS-STARTPTS','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'])
 frames=np.frombuffer(buf,np.uint8).reshape(-1,720,1280,3)
 assert len(frames)==134,len(frames)
 def get(n):return frames[n-58].astype('f')
 out=cut/'forks.mp4'
 source=get(63)
 x=np.arange(1280,dtype='f')[None,:,None]
 zone=np.minimum(1,np.maximum(0,(x-574)/76))*np.minimum(1,np.maximum(0,(951-x)/90))
 masks=[]
 for j in range(66,76):
  light=np.clip(get(j)-source-13,0,237)
  light*=zone*np.clip((get(j).mean(axis=2)[:,:,None]-100)/95,0.11,1)
  masks.append(light)
 def over(a,t,s,dx,dy,flip,weight):
  if not 0<=t<len(masks):return a
  flare=masks[t]
  if flip:flare=flare[:,::-1,:]
  flare=cv2.warpAffine(flare,np.float32([[s,0,dx],[0,s,dy]]),(1280,720))
  return a+(255-a)*np.clip(flare/163,0,1)*weight
 seq=[]
 for n in range(first,last):
  a=over(get(n),n-171,.76,535,-22,False,.89)
  a=over(a,n-180,.84,445,-26,True,.95)
  a=np.clip(a,0,255).astype('uint8')
  seq.append(a)
 v=['ffmpeg','-y','-nostdin','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','11','-threads','4',out]
 subprocess.run(v,input=np.stack(seq).tobytes(),check=True)
 assert int(info(out)[0]['nb_frames'])==last-first
 save(cut/'storm.json',dict(path=rel(src),sha=sha(src),delta=sha(out),strike=[66,113,155,169,172,181,193],start=first,stop=last))
 run(['-i',out,'-vf','select=not(mod(n\\,2)),scale=275:154,tile=4x3','-frames:v','1','-q:v',2,T/'scanforks.jpg'])
if __name__=='__main__':boltclip()

