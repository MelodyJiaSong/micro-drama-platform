import numpy as np,cv2
from pathlib import Path
from steps import steps,start
K=Path(__file__).parent
cams=np.load(K/'cams.npz')['side']
path=np.load(K/'emerge.npy')
placements={}
prev=start[:]
for seq,(off,on,leg,x,y,*_)in enumerate(steps,1):
 placements[seq]=[prev[leg][:2],(x,y)]
 prev[leg]=x,y
def draw(bg,i,r):
 if not r['foot'] and not 24<=r['id']<=26:return
 row=cams[i];c=row[:3];eye=row[3:6];front=c-eye;front/=np.linalg.norm(front)
 up=np.cross((1,0,0),front)
 def screen(x,y):
  q=np.array((x,y,.035))-eye;fac=1056*row[-1]/36/np.dot(q,front)
  return (round(528+q[0]*fac),round(405-np.dot(q,up)*fac))
 if 24<=r['id']<=26 and i>=750:
  v=bg[70:880,:1056]
  pts=np.array([screen(x,y)for x,y in path[750:min(865,i+1),:2]],np.int32)
  if len(pts)>1:
   cv2.polylines(v,[pts],False,(20,42,37),6,cv2.LINE_AA)
   cv2.polylines(v,[pts],False,(205,230,124),3,cv2.LINE_AA)
  cv2.circle(v,tuple(pts[0]),7,(205,230,124),2,cv2.LINE_AA)
 if not r['foot']:return
 f,=r['foot']
 a,b=[screen(*xy) for xy in placements[f['seq']]]
 v=bg[70:880,:1056]
 l=np.linalg.norm(np.subtract(a,b));tint=(143,213,255);dark=(38,37,27)
 if l>16:
  for col,w in [(dark,6),(tint,3)]:
   cv2.arrowedLine(v,a,b,col,w,cv2.LINE_AA,tipLength=min(.36,18/l))
 for s,col in [(2,dark),(0,tint)]:
  cv2.circle(v,a, (5 if l>=16 else 3)+s,col,-1,cv2.LINE_AA)
  cv2.circle(v,b,(10 if l>=16 else 5),col,3+2*s,cv2.LINE_AA)
