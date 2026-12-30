from rimcasts import *
import numpy as np
def table():
 cap=cv2.VideoCapture(str(mov1),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3]);cap.set(1,5000)
 frames=[]
 for j in range(5000,5217):
  ok,mat=cap.read()
  frames.append(mat[:,1000:,:].copy())
 cap.release();seq=np.stack(frames);np.save(C/'edge.npy',seq)
 pics={}
 for n in list(range(0,215,20))+[215,216]:
  path=C/f'edge{n}.png';cv2.imwrite(str(path),seq[n]);pics[str(n)]=path
 sheet(pics,'post',7,164,398)
 delta=np.mean(abs(np.diff(seq.astype('i2'),axis=0)),(1,2,3));print(np.argsort(delta)[-5:],delta.max())
if __name__=='__main__':table()
