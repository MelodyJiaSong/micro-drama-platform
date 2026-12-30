import cv2, av,numpy as np,json,hashlib
from pathlib import Path
Z=Path(__file__).resolve().parent
E=Z.parents[2]
v=json.loads((E/'previews/ep01_threshold_cut/preview.json').read_text('utf-8-sig'))
P=Path(v['video'])
def tag(n):
 return next(x['shot'] for x in v['items'] if x['t']<=n/24<x['end'])
def tm(k):
 return f'{k//1440:02}:{k//24%60:02}.{round(k%24/24*100):02}'
def sheet(name,ls,cols=4,w=320):
 h=round(w*9/16)
 m=np.zeros(((h+24)*((len(ls)+cols-1)//cols),w*cols,3),np.uint8)
 for j,(k,im) in enumerate(ls):
  y,x=divmod(j,cols);y*=h+24;x*=w
  m[y:y+h,x:x+w]=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
  cv2.putText(m,f'{k} {tm(k)} {tag(k)}',(x+6,y+h+17),0,.48,(255,255,255),1,cv2.LINE_AA)
 cv2.imwrite(str(Z/(name+'.jpg')),m,[1,94])
if __name__=='__main__':
 assert hashlib.sha256(P.read_bytes()).hexdigest()==v['sha256']
 a=av.open(str(P));a.streams.video[0].thread_type='AUTO';prev=None; stat=[];ls=[]
 for k,frame in enumerate(a.decode(video=0)):
  im=frame.to_ndarray(format='bgr24');small=cv2.resize(im,(192,108),interpolation=cv2.INTER_AREA)
  if prev is not None:stat.append(float(cv2.absdiff(prev,small).mean()))
  prev=small
  if k<4460 and k%60==20:ls.append((k,small))
  if k>=4460 and k%24==8:ls.append((k,cv2.resize(im,(360,202),interpolation=cv2.INTER_AREA)))
 for i in range(0,len(ls),24):sheet(f'overview{i//24}',ls[i:i+24])
 for start,end in [(4430,5375),(5375,6824),(6824,8319)]:
  print([(k,round(stat[k-1]))for k in range(start,end) if stat[k-1]>14])
 np.save(Z/'diff.npy',stat)
