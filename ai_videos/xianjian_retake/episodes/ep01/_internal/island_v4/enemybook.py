from proof import *
import re
base=D/'0_research/game_capture/_internal'
bp=A/'_internal/continuity.json';npth=A/'_internal/review_navigation.json'
cards=next(g for g in rd(bp)['groups']if g['id']=='counter')['cards']
rows=[]
for d in ['s020_s119','s120_s219']:rows+=rd(base/'_internal'/d/'opponent_frames.json')
def extract():
 clips=[];d=I/'enemyvid';d.mkdir(exist_ok=True)
 for c in cards:
  rec=next(z for z in rows if z['samples'][1]['image']==c['images'][1]['path'])
  assert all(sha(x['image'])==x['sha256']for x in rec['samples'])
  k=rec['scene'];p=base/k/rec.get('take','r01')/'route.mp4'
  t=rec.get('ms',rec.get('at'))/1000
  cap=cv2.VideoCapture(str(p));fps=cap.get(5);length=cap.get(7);assert fps>0 and t<length/fps,(k,t)
  a=max(0,round((t-.46)*fps));b=min(int(length),round((t+2.03)*fps))
  n=round((b-a)*24/fps);timeline=[a+round(j*fps/24)for j in range(n)]
  frameIndex=int(round(rec['samples'][1]['at_ms']*fps/1000));cap.set(1,a);picked=set(timeline+[frameIndex]);sample={}
  for frame in range(a,max(b,frameIndex+1)):
   ok,f=cap.read()
   if ok and frame in picked:sample[frame]=f
  cap.release()
  chk=cv2.resize(readframe(R/rec['samples'][1]['image']),(320,200),interpolation=cv2.INTER_AREA)
  diff=float(np.mean(cv2.absdiff(chk,cv2.resize(sample[frameIndex],(320,200),interpolation=cv2.INTER_AREA))))
  out=d/(c['id']+'.mp4');enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','640x400','-framerate','24','-i','pipe:0','-pix_fmt','yuv420p','-threads','2','-preset','veryfast','-crf','14','-movflags','+faststart',out],stdin=subprocess.PIPE)
  for j in timeline:enc.stdin.write(memoryview(sample[j]))
  enc.stdin.close();assert enc.wait()==0
  clips.append(dict(id=c['id'],name=c['name'],scene=k,n=n,diff=diff,clip=rel(out),sha=sha(out),src=rel(p),start=a/fps,stop=b/fps,event=t,frames=rec['samples']))
  print(c['id'],k,t,n,round(diff,2),flush=True)
 wr(d/'index.json',clips)
if __name__=='__main__':extract()
