from edit import *
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
def test_frame(path):
 yuv=np.memmap(path,mode='r',dtype='u1').reshape(-1,1080,1280)
 assert len(yuv)==total
 # Compare reduced luma and chroma, local gradients and relative shift to find isolated frames between hard cuts.
 values=np.stack([cv.resize(k,(160,135),interpolation=cv.INTER_AREA)for k in yuv])
 d=np.mean(np.abs(np.diff(values[:,:90].astype('f'),axis=0)),axis=(1,2))
 h=np.array([np.bincount(v[:90].ravel()//8,minlength=32)for v in values])
 jump=np.abs(np.diff(h,axis=0)).sum(axis=1)/(2*90*160)
 score=d+.13*100*jump
 tops={k+1:round(float(x),1) for k,x in enumerate(score)if x>=10 and x>=np.median(score[max(k-4,0):k+5])*1.9}
 starts={loc(n):n for n in R}
 candidates=[]
 for k in set(tops)|set(starts):
  if k==0:continue
  if k not in starts:
   row=next(r for r in rows if r['timeline'][0]<k<r['timeline'][1])
   candidates.append([int(k),row['prior'],int(k-row['timeline'][0]),round(float(score[k-1]),1)])
 events=sorted(set(tops)|{k for k in starts if k and score[k-1]>6})
 near=[(int(a),int(b),round(float(score[a-1]),1),round(float(score[b-1]),1),starts.get(a),starts.get(b))for a,b in zip(events,events[1:]) if b-a<=10]
 write(u/'flashes.json',dict(source=sha(u/'timeline.json'),minibars=near,internal=sorted(candidates),score=[round(float(x),2)for x in score]))
 print('near',near)
 print('internal',sorted(candidates))
if __name__=='__main__':test_frame(u/'working/timeline.yuv')