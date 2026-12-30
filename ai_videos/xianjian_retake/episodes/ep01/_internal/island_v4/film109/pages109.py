from after109 import *
from collections import defaultdict
from PIL import Image,ImageDraw
from bisect import bisect_right
from functools import lru_cache
old=orig['items'][29:]
cuts=[round((z['t'])*24)-a0 for z in walk['items'][-11:-7]]+[n1+round((z['t']-b0/30)*24)for z in bridge['items'][54:58]]+[lead+round(z['t']*24)-1244 for z in old]+[length]
assert len(cuts)==183 and min(np.diff(cuts))>0
def pages():
 work=defaultdict(list);pos=start;locs={}
 def add(j,file,idx,fx=''):
  p=Path(file).resolve()
  work[(p,fx)].append((j,idx))
  locs[j]=dict(src=rel(p),frame24=idx,filter=fx)
 for j in range(4):add(j,walk['video'],a0+(cuts[j]+cuts[j+1])//2)
 for j in range(4,8):
  p=Path(bridge['items'][54+j-4]['image']);locs[j]=dict(src=rel(p))
  Image.open(p).convert('RGB').save(A/f'p{j+1:03}.jpg',quality=96)
 clips={}
 for x in rd(F/'order.txt').splitlines()[8:]:
  f=Path(x[6:-1]);cap=cv2.VideoCapture(str(f),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);z=int(cap.get(7));assert cap.get(5)==24 and z>0,f
  clips[pos]=f;pos+=z;cap.release()
 print('coverage',start,pos)
 fixes=[x for x in read(F/'patches.json') if x[0]>=start]
 for j in range(8,len(cuts)-1):
  ft=(cuts[j]+cuts[j+1])//2-lead+start
  for t,c,f,o,fx,h in fixes:
   if t<=ft<t+c:
    assert sha(f)==h
    add(j,f,o+ft-t,fx);break
  else:
   t=max(k for k in clips if k<=ft);add(j,clips[t],ft-t)
 save(A/'stills.json',locs)
 for (f,fx),row in work.items():
  if fx or len(row)<2 or f==R/walk['video']:
   for j,n in row:run('-threads',2,'-ss',n/24,'-i',f,'-frames:v',1,'-vf',(fx+',' if fx else '')+'scale=1280:720:flags=lanczos','-q:v',2,A/f'p{j+1:03}.jpg')
   continue
  cap=cv2.VideoCapture(str(f),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);n=-1
  for j,i in row:
   while n<i:assert cap.grab(),(j,n,f);n+=1
   ok,y=cap.retrieve();assert ok
   assert cv2.imwrite(str(A/f'p{j+1:03}.jpg'),y,[1,96])
  cap.release()
def sheets():
 for num in range(4):
  im=Image.new('RGB',(6*196,8*110))
  for j in range(num*48,min(len(cuts)-1,num*48+48)):
   tile=Image.open(A/f'p{j+1:03}.jpg').convert('RGB').resize((196,110))
   ImageDraw.Draw(tile).text((2,2),str(j+1),fill='white',stroke_width=1,stroke_fill='black')
   im.paste(tile,(j%6*196,(j//6%8)*110))
  im.save(A/f'sheet{num}.jpg',quality=90)
if __name__=='__main__':
 if 'only' not in sys.argv:pages()
 sheets()

