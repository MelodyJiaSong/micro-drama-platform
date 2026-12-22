import numpy as np,cv2, json,sys
from pathlib import Path
r=Path(__file__).resolve().parent;ep=r.parents[2];w=ep/'_internal/market_720/cut';f=ep/'previews/ep02_market_cut/ep02_market_cut.mp4'
def read(p):return json.loads(p.read_text('utf8'))
d=read(w/'edl.json');changes=sorted([v['start'] for v in d['edits']])
def save(n,t,c=4):
 while len(t)%c:t.append(np.zeros_like(t[0]))
 cv2.imwrite(str(r/(n+'.jpg')),np.vstack([np.hstack(t[i:i+c])for i in range(0,len(t),c)]),[cv2.IMWRITE_JPEG_QUALITY,90])
def tile(p,i,width=264):
 a=cv2.resize(p,(width,round(width*9/16)),interpolation=cv2.INTER_AREA)
 a=np.pad(a,((0,17),(0,1),(0,0)))
 cv2.putText(a,('%02d:%05.2f  #%d'%(i//1440,i/24%60,i)),(4,len(a)-4),0,.44,(89,231,255)if i in changes else(234,231,210),1,cv2.LINE_AA);return a
def go():
 cap=cv2.VideoCapture(str(f));prev=None;ds=[];s=0;frames={};i=0
 while True:
  ok,im=cap.read()
  if not ok:break
  a=cv2.resize(im,(128,72),interpolation=cv2.INTER_AREA);gray=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY);di=cv2.absdiff(prev,a).mean()if prev is not None else 0
  ds.append([i,round(di,2),round(gray.mean(),2),round(cv2.Laplacian(gray,cv2.CV_64F).var(),1)]);prev=a
  if i%24==9 or i in changes or i+1 in changes:frames[i]=tile(im,i,238)
  i+=1
 cap.release()
 cuts=[j for j,v in enumerate(ds) if j>0 and (j in changes or v[1]>17 and v[1]>1.5*max(ds[j-1][1],ds[j+1][1]))]
 (r/'ds.json').write_text(json.dumps(ds));(r/'cuts.json').write_text(json.dumps(cuts))
 print('total',i,'cuts',cuts)
 for j in range(0,310,30):save('film'+str(j),[frames[k]for k in sorted(frames)if j*24<=k<(j+30)*24],6)
 save('joins',[frames[k]for i in changes[1:]for k in (i-1,i)],6)
if __name__=='__main__':go()
