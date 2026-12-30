from posttitles import *
import sys
def check(n,expected,lines):
 m=C/f'final{n}.mp4'
 v=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,nb_frames,start_time,avg_frame_rate,duration,sample_rate','-of','json',str(m)]))['streams']
 print(v,flush=True);assert len(v)==2 and int(v[0]['nb_frames'])==expected and v[0]['avg_frame_rate']=='24/1'and v[0]['width']==1280 and v[0]['height']==720 and v[1]['sample_rate']=='48000'and abs(float(v[1]['duration'])-expected/24)<.034
 frames=[round((t+r)*12)for t,r,x in lines];assert len(set(frames))==len(lines)
 render_srt([[i,i+1,x[-1]] for i,x in enumerate(lines)],C,f'test{n}')
 z=subprocess.check_output(['ffmpeg','-loglevel','error','-f','lavfi','-i',f'color=c=black:size=1280x720:r=1:d={len(lines)}','-vf',f'subtitles=test{n}.ass,crop=1280:80:0:614,format=gray','-pix_fmt','gray','-f','rawvideo','-'],cwd=C)
 marks=np.frombuffer(z,dtype='uint8').reshape(len(lines),80,1280)
 idx={t:j for j,t in enumerate(frames)}
 cap=cv2.VideoCapture(str(m),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,5])
 detail=[];j=0
 while cap.grab():
  if j in idx:
   ok,p=cap.retrieve();assert ok
   p=cv2.cvtColor(p[614:694,:],cv2.COLOR_BGR2GRAY)
   mask=marks[idx[j]]
   lit=mask>205
   assert lit.sum()>70
   score=round(float(np.mean(p[lit]>180)),3)
   ratio=round(float(np.mean(p[lit])),2)
   detail.append([j,score,ratio,lines[idx[j]][-1]])
  j+=1
 cap.release();failed=[x for x in detail if x[1]<.89]
 wr(C/f'proof{n}.json',dict(video=sha(m),frames=j,cues=len(lines),detail=detail,failed=failed,streams=v))
 print('decoded',j,len(detail),'min',min(x[1]for x in detail),'mismatch',len(failed),failed[:5],flush=True)
 assert j==expected and len(detail)==len(lines)and not failed
if __name__=='__main__':
 n=int(sys.argv[1])if len(sys.argv)>1 else 1
 check(n,8319 if n==1 else rd(C/'harbour.json')['frames'],rd(C/('one.json'if n==1 else'two.json')))
