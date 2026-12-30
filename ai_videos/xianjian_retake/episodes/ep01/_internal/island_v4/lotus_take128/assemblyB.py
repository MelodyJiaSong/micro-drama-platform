from units import *
from optic import impact,glint
import numpy as np, cv2, shutil, re,copy
L=I/'lotus_take115/edit35'
legacy=read(E/'previews/ep03_lotus_take115/preview.json')
def timeline():
 assert read(L/'cut.json')['hash']==legacy['sha256']
 srcsha=sha(L/'picture.mp4')
 frames=0;slots=[]
 def keep(i,num=None,a=None,b=None):
  nonlocal frames
  num=num or i;x=legacy['items'][num-1];code=x['badge'].split()[0]
  lo=round(x['t']*24) if a is None else a
  hi=round(x['end']*24) if b is None else b
  group=next(v for v in read(L/'cut.json')['slots']if v['key']==code)
  assert group['t0']<=lo<hi<=group['t1'] and sha(group['source'])==group['sha'],(num,lo,hi)
  slots.append(dict(k=f'M{i:03}',old=num,srcKey=code,src=lo,end=hi,frame=frames,next=frames+hi-lo,path=(L/'picture.mp4').as_posix(),digest=srcsha,job=group['sid'],vfx='impact'if i==64 else 'white' if i in (69,70,71) else None))
  frames+=hi-lo
 def take(i,a,b):
  nonlocal frames
  k=f'M{i:03}';p=W/k/'original.mp4';v=read(W/k/'video.json');assert v['sha']==sha(p)and 0<=a<b<=v['frames'] and receipts()[k]['receipt']['submit_id']==v['sid']
  slots.append(dict(k=k,old=None,srcKey=k,src=a,end=b,frame=frames,next=frames+b-a,path=p.as_posix(),digest=v['sha'],job=v['sid'],vfx=None))
  frames+=b-a
 # Source 115 has a clean continuous first crossing with real leaves. Keep both dialogue takes.
 for i in range(1,15):keep(i)
 take(15,2,43);take(16,4,28)
 for i in range(17,20):keep(i)
 take(20,19,96)
 keep(21);keep(22);take(23,0,56)
 take(24,1,75);take(25,0,24);take(26,19,73)
 keep(27,a=1311)
 keep(28);keep(29)
 take(30,38,96);take(31,0,96)
 take(32,39,86);take(33,1,87)
 keep(34,37);take(35,5,86)
 for i in range(36,41):keep(i,i+3)
 take(41,0,34);take(42,0,45);take(43,28,94);take(44,1,96)
 keep(45,52,b=2719);take(45,77,96);take(46,0,54)
 for i in range(47,52):keep(i,i+7)
 take(52,37,71);take(53,11,67)
 keep(54,61,a=3032);keep(55,62);keep(56,63);keep(57,64)
 # Never reinstate the five loose talismans or the discarded flashback.
 keep(61,68,a=3369);keep(62,69);keep(63,70);keep(64,71)
 take(27,56,96);slots[-1].update(k='M065',vfx='collapse')
 keep(66,75,a=3731,b=3778);keep(67,76,a=3818,b=3884)
 keep(69,84);keep(70,85);keep(71,86,b=4382)
 for i in range(72,81):keep(i,i+15)
 return slots
def make(root,slots):
 out=root/'picture.mp4'
 p=sp.Popen(['ffmpeg','-v','error','-nostdin','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','7','-preset','veryfast','-crf','14','-g','24',str(out)],stdin=sp.PIPE)
 base=cv2.VideoCapture(str(L/'picture.mp4'));plate=None
 try:
  for j,s in enumerate(slots):
   k=s['k'];cap=base if s['old']else cv2.VideoCapture(s['path'])
   a,b=s['src'],s['end']
   if round(cap.get(1))!=a:cap.set(1,a)
   for n in range(a,b):
    ok,x=cap.read();assert ok and x.shape==(720,1280,3),(k,n)
    if s['vfx']=='impact':x=impact(x,n)
    if s['vfx']=='white':
     if n==4262:plate=x.copy()
     x=glint(x,n,plate)
    if k=='M044':
     # Medium close reaction, avoid false cut back to the statue eye line at equal height.
     x=cv2.resize(x[0:450,162:962],(1280,720),interpolation=cv2.INTER_CUBIC)
    if k=='M065':
     # Reverse the isolated falling figure, keep the stone on the established left of the axis.
     x=cv2.flip(cv2.resize(x[66:470,547:1265],(1280,720),interpolation=cv2.INTER_CUBIC),1)
     x=cv2.convertScaleAbs(x,alpha=.94,beta=8)
    if not s['old']:
     # Tame saturated greens at the joins and lift blue-grey shadow detail.
     if k in ['M020','M024','M025','M026','M032','M033','M052','M053']:
      x=cv2.transform(x,np.float32([[.963,.033,.013],[.040,.910,.045],[.027,.034,.950]]))
     if k in ('M032','M033','M052'):
      hsv=cv2.cvtColor(x,cv2.COLOR_BGR2HSV)
      h,st,vv=cv2.split(hsv);m=((h>35)&(h<72)&(st>52))
      h[m]=np.minimum(h[m]+8,79);vv[m]=(vv[m]*.84).astype('uint8');st[m]=(st[m]*.76).astype('uint8')
      x=cv2.cvtColor(cv2.merge((h,st,vv)),cv2.COLOR_HSV2BGR)
    if j==len(slots)-1 and n>=b-10:x=cv2.convertScaleAbs(x,alpha=(b-1-n)/10)
    p.stdin.write(x.tobytes())
   if not s['old']:cap.release()
   if j%10==0:print(k,s['frame'],flush=True)
 finally:
  base.release();p.stdin.close();assert p.wait()==0
 print('ok',slots[-1]['next']/24,sha(out),flush=True)
if __name__=='__main__':
 p=W/sys.argv[1];p.mkdir(exist_ok=False)
 slots=timeline();write(p/'slots.json',slots)
 make(p,slots)
