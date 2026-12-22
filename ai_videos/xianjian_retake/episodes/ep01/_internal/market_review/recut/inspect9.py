from pathlib import Path
import cv2, numpy as np, json,sys,subprocess
r=Path(__file__).resolve().parent;b=r.parent;ep=b.parents[1];w=ep/'_internal/market_720/cut'
read=lambda f:json.loads(Path(f).read_text('utf8'))
d=read(w/'edl.json')
def sheet(n,frames,cols=4,size=290):
 pics=[]
 for f,num,text in frames:
  cap=cv2.VideoCapture(str(f));cap.set(1,num);ok,im=cap.read();cap.release()
  assert ok,(f,num)
  im=cv2.resize(im,(size,round(size*9/16)),interpolation=cv2.INTER_AREA)
  im=np.pad(im,((0,18),(0,1),(0,0)));cv2.putText(im,text+' #'+str(num),(3,len(im)-4),0,.44,(240,231,214),1,cv2.LINE_AA);pics.append(im)
 while len(pics)%cols:pics.append(np.zeros_like(pics[0]))
 if pics:cv2.imwrite(str(r/(n+'.jpg')),np.vstack([np.hstack(pics[i:i+cols]) for i in range(0,len(pics),cols)]),[cv2.IMWRITE_JPEG_QUALITY,90])
def survey():
 rows=[]
 for k in read(r/'keys.json'):
  p=r/'ledger'/(k+'.json')
  if not p.is_file() or read(p)['status']!='stored':continue
  f=read(p)['path'];cap=cv2.VideoCapture(f);count=int(cap.get(7));cap.release()
  rows+=[(f,round((count-4)*j/7)+1,k[5:])for j in range(8)]
 if rows:sheet('rush9',rows,4,218)
if __name__=='__main__':
 if 'raw'in sys.argv:
  sheet('raw9',[(d['edits'][i]['source'],q,str(i))for i,qs in [(11,[57,106,126,150,168,182]),(13,[300,342,516,552,566,587]),(16,[15,82,110,146,180,196,217,252]),(17,[50,115,246,286,326,358,380,415])]for q in qs])
 else:survey()
