from scout import *
import cv2
G=I/'reeds';G.mkdir(exist_ok=True)
def video(k):
 p=E/'scenes'/('s'+k)/'groups/g1/renders'
 return next(p.glob('*/ep1_s'+k+'_g1_*.mp4'))
pairs=[]
for k,ts in [('42',[.1,1,2,3.5,4.5,5.75]),('38',[.1,1,2.5,3,4,5,5.4,6,7.9]),('34',[.2,2,4]),('35',[8.8,9.2,9.8])]:
 cap=cv2.VideoCapture(str(video(k)))
 for t in ts:
  f=G/('water%s_%04d.jpg'%(k,t*100));cap.set(cv2.CAP_PROP_POS_MSEC,t*1000)
  ok,im=cap.read()
  if ok:cv2.imencode('.jpg',cv2.resize(im,(450,253)))[1].tofile(str(f));pairs.append((k+' '+str(t),f))
 cap.release()
grid('wrefs',pairs,4,277,156)
