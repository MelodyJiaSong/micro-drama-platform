from common112 import *
import cv2, numpy as np
from tools.preview_handoff import check
def verify(f):
 d=read(f/'preview.json')
 story=read(f/'audio_preview.json')
 assert d['editVersion']==story['editVersion'] and d['items']==story['items']
 assert len(d['spatialPlan']['steps'])==24
 print(check(d),flush=True)
 source=Path(d['video'])
 cap=cv2.VideoCapture(str(source));fps=cap.get(5)
 assert fps==24 and abs(cap.get(7)-24*d['duration'])<1
 at=0;result=[];fmap={}
 for j,row in enumerate(d['items']):
  mid=round((row['t']+row['end'])*fps/2)
  while at<mid:
   assert cap.grab()
   at+=1
  ok,a=cap.read();assert ok;at+=1
  if row['image']not in fmap:fmap[row['image']]=cv2.resize(cv2.imdecode(np.fromfile(row['image'],np.uint8),1),(160,90),interpolation=cv2.INTER_AREA).astype('f')
  diff=float(np.abs(cv2.resize(a,(160,90),interpolation=cv2.INTER_AREA)-fmap[row['image']]).mean())
  result.append([j+1,mid,diff]);assert diff<8,(j,mid,diff)
 cap.release()
 print(source.name,len(result),max(v[2]for v in result),flush=True)
 save(W/(f.name+'-decode.json'),dict(sha=sha(source),results=result))
if __name__=='__main__':
 for f in [out,E/'previews/ep03_route112']:verify(f)
