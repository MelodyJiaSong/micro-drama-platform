import sys,csv,math,os
from pathlib import Path
import cv2 as cv,numpy as np
cv.setNumThreads(1)
r=Path(__file__).parent.resolve()
b=r.parents[1]/'replay/baseline'
def sheet(key,bounds=None,step=1,cols=4,n=24):
 p=b/key
 rows=list(csv.DictReader((p/'scan.csv').open()))
 t=np.array([int(x['ms']) for x in rows])
 cap=cv.VideoCapture(str(p/'play.mp4'),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
 assert cap.isOpened()
 samples=sorted(set([round(t/20) for a,z,s in bounds for t in np.arange(a,z,s)]))
 out=[];i=0;num=0
 for j in range(samples[-1]+1):
  if not cap.grab():break
  if j!=samples[i]:continue
  f=cap.retrieve()[1][::2,::2];a=np.full((220,320,3),0,np.uint8)
  a[20:]=f
  idx=max(0,np.searchsorted(t,j*20,side='right')-1)
  cv.putText(a,f'{key} {j*.02:.2f} s ~{idx}',(5,15),cv.FONT_HERSHEY_SIMPLEX,.48,(20,220,255),1,cv.LINE_AA)
  out.append(a)
  i+=1
  if len(out)==n or i==len(samples):
   while len(out)%cols:out.append(np.zeros_like(a))
   target=r/(f'{key}_{num}.png')
   cv.imencode('.png',np.vstack([np.hstack(out[k:k+cols]) for k in range(0,len(out),cols)]))[1].tofile(target)
   print(target.name,j*.02)
   out=[];num+=1
  if i==len(samples):break
 cap.release()
if __name__=='__main__':
 sheet('altar',[(700,60522,850)])
 sheet('sleep',[(200,3110,250)])
 sheet('forest',[(700,85000,5000),(85000,115000,500),(115000,260000,7000),(260000,323850,500)])
