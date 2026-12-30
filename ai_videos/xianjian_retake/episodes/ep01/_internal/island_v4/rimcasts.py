from inkplay import *
import cv2
cv2.setNumThreads(1)
B=I/'rim';C=B/'finish';C.mkdir(exist_ok=True)
p1,p2=[E/'previews'/x for x in ('ep01_threshold_cut','ep02_crossing')]
for s,p in enumerate([p1,p2],1):
 if not (C/f'prior{s}.json').exists():shutil.copy2(p/'preview.json',C/f'prior{s}.json')
a,b=rd(C/'prior1.json'),rd(C/'prior2.json')
mov1=R/a['video'];mov2=R/b['video']
def strip(m,key,seconds,n=4,w=300,h=186):
 cap=cv2.VideoCapture(str(m),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);imgs={}
 for t0 in seconds:
  cap.set(1,round(t0*24));ok,v=cap.read();assert ok
  p=C/(key+f'{t0:.2f}'+'.jpg')
  cv2.imwrite(str(p),v,[cv2.IMWRITE_JPEG_QUALITY,94]);imgs['%.2f'%t0]=p
 cap.release();sheet(imgs,key,n,w,h)
if __name__=='__main__':
 strip(mov1,'doorlook',[196,198,200.25,202,204,206,208,210,212,214,216,218,219,221,222,224,276,280,285,287,289,291,293,294,296,298,300,302,304,306,308,310,311,313,315,317,319,321,323.5,325,327,330,332,335,337,339,341,343],4,295,181)
 strip(mov2,'marketlook',[3.8,83,117,145,187,226,250,287,314,365.7,391,394.7],3,369,223)
