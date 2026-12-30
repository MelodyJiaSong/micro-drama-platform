from episode import *
import cv2 as cv,numpy as np
cv.setNumThreads(2)
cache=u/'working';refs=np.memmap(cache/(cur['sha256'][:20]+'.yuv'),dtype='u1',mode='r').reshape(-1,1080,1280)
def frame0(n):return cv.cvtColor(np.array(refs[n]),cv.COLOR_YUV2BGR_I420)
f=raw(60);cap=cv.VideoCapture(str(f))
src={}
for k in range(193):
 ok,im=cap.read();assert ok
 if k>=128:src[k]=im
cap.release()
out=u/'vfx/step.mkv'
# Match the actual approach from S37-G05 to the same tile lighting in 134B.
# Preserve the recorded actor and platform perimeter. Omit the old premature gold star.
idx=list(range(3124,3152))+list(range(3128,3148))
xx=np.arange(1280,dtype='f')
W=np.clip((xx-672)/55,0,1)[None,:,None]
W=W*W*(3-2*W)
shots=[];source_frames=[]
for n,k in enumerate(idx):
 if n<34:
  # Arrival over the lip and two paces toward the lit slab.
  j=n+146
  a=frame0(k);b=src[j];source_frames.append(j)
  z=np.clip(np.rint(a*(1-W)+b*W),0,255).astype('u1')
  z=cv.resize(z[6:618,156:1244],(1280,720),interpolation=cv.INTER_LANCZOS4)
 else:
  source_frames.append(None)
  z=cv.resize(frame0(k)[228:588,134:774],(1280,720),interpolation=cv.INTER_LANCZOS4)
 shots.append(z)
snap=[0,4,9,13,17,21,24,28,31,33,34,47]
cv.imwrite(str(u/'stepcheck.jpg'),np.vstack([np.hstack([cv.resize(shots[j],(236,133),interpolation=cv.INTER_AREA)for j in snap[s:s+4]])for s in range(0,12,4)]))
if '--render'in sys.argv:
 sp.run(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-video_size','1280x720','-framerate','24','-i','-','-c:v','ffv1','-threads','3',str(out)],input=b''.join(z.tobytes()for z in shots),check=True)
 write(u/'vfx/step.json',dict(sha256=sha(out),old=film.as_posix(),digest=sha(film),tiles=idx,footage=f.as_posix(),footageSHA=sha(f),actor=source_frames,referenceUse='preview-only',purpose='保留原条登台动作，中央亮砖沿用 134B 光效，后接亮砖特写。'))
