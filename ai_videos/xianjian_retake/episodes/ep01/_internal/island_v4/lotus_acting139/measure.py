from episode import *
import numpy as np,cv2 as cv
cv.setNumThreads(2)
frames=np.memmap(u/'working'/(cur['sha256'][:20]+'.yuv'),dtype='uint8',mode='r').reshape(-1,1080,1280)
def frame(n):
 if n<100:return leaf[n]
 return cv.cvtColor(np.asarray(frames[n]),cv.COLOR_YUV2BGR_I420)
cap=cv.VideoCapture(str(u/'vfx/depart3.mkv'))
leaf=[cap.read()[1]for j in range(33)]
cap.release()
anchor={12:(680,562),32:(678,524),862:(610,343),899:(610,341),900:(655,381),913:(658,380),940:(680,647),949:(706,651),963:(718,665),988:(751,691),1062:(567,521),1083:(553,520),1107:(606,519)}
ranges=[(12,32),(862,899),(900,913),(940,988),(1062,1107)]
def approx(j):
 k=list(anchor)
 return tuple(round(np.interp(j,k,[anchor[v][t]for v in k]))for t in range(2))
def strip(centers,filename,get=frame):
 figs=[]
 for n in [12,17,21,27,32,862,871,881,891,899,900,906,911,912,913,940,941,945,957,967,974,978,982,985,988,1062,1076,1086,1095,1107]:
  x,y=centers[n];x,y=round(x),round(y)
  im=get(n)
  im=cv.copyMakeBorder(im,0,70,0,0,cv.BORDER_CONSTANT)[y-48:y+48,x-88:x+88].copy()
  cv.drawMarker(im,(88,48),(0,0,255),cv.MARKER_CROSS,6,1)
  cv.putText(im,str(n),(4,14),cv.FONT_HERSHEY_SIMPLEX,.42,(198,248,255),1,cv.LINE_AA)
  figs.append(im)
 grid=np.vstack([np.hstack(figs[i:i+5])for i in range(0,len(figs),5)])
 cv.imwrite(str(u/filename),grid)
if __name__=='__main__':strip({j:approx(j)for a,b in ranges for j in range(a,b+1)},'measure.png')