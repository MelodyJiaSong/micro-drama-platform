from ovalstory import *
import guardwatch as g,cv2,subprocess,numpy as np
T=U/'single_wide';g.W=T
p=T/'original.mp4';d=rd(T/'video.json');assert sha(p)==d['sha']
v=cv2.VideoCapture(str(p));n=int(v.get(7));fps=v.get(5);print(fps,n,n/fps)
last=None;changes=[]
for j in range(n):
 ok,f=v.read();assert ok
 patch=cv2.resize(f,(140,78),interpolation=cv2.INTER_AREA).astype(float)
 if j:changes.append((np.mean(abs(patch-last)),j))
 last=patch
v.release()
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames,sample_rate','-of','json',str(p)]))
print(info);print('cuts',[(round(m,1),j,round(j/fps,3))for m,j in sorted(changes,reverse=True)[:22]])
subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(p),'-f','null','-'],check=True)
wr(T/'decoded.json',dict(streams=info['streams'],sha=sha(p),frames=n,fps=fps,duration=n/fps,meanAD=changes))
g.gridclip(p,'survey',[min(n-1,round(i*fps/2)) for i in range(60)],6,234)
