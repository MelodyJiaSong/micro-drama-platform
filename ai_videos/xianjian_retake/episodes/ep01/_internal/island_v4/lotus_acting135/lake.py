from episode import *
import cv2 as cv, numpy as np
cv.setNumThreads(3)
def image_seq(path,a,b):
 cap=cv.VideoCapture(str(path));assert cap.isOpened()
 cap.set(cv.CAP_PROP_POS_FRAMES,max(0,a-10))
 # variable timestamps in historical raw footage require counting from frame zero.
 if path!=film:cap.set(cv.CAP_PROP_POS_FRAMES,0)
 while int(cap.get(cv.CAP_PROP_POS_FRAMES))<a:assert cap.grab()
 z=[]
 for _ in range(b-a):
  ok,m=cap.read();assert ok;z.append(m)
 cap.release();return z
def blur(a,s):return cv.GaussianBlur(a,(0,0),s)
def linear(x,a,b):
 t=np.clip((x-a)/(b-a),0,1).astype(np.float32)
 return t*t*(3-2*t)
def clean(fall,pond,fd):
 h,w0=fall[0].shape[:2]
 ys,xs=np.mgrid[:h,:w0].astype('float32')
 # The last part of the original take gives an unobstructed water reference above the splash.
 ref=np.median(np.stack([fall[j][::2,::2] for j in [18,19,20,21,22,25,27,32,34,38,39]]),0).astype('float32')
 ref=cv.resize(ref,(w0,h),interpolation=cv.INTER_LINEAR)
 first=pond[0].astype('float32')
 masks=[];final=[]
 for j,img in enumerate(fall):
  m=img.astype('float32');blue,g,r=cv.split(m)
  # Behind the original moving statue use the empty section of the next lake shot.
  live=pond[max(0,min(j-1,len(pond)-1))].astype('float32')
  blink=linear(xs,1170-min(552,max(0,j-4)*22),1270-min(552,max(0,j-4)*22))
  back=live*(1-blink[...,None])+first*blink[...,None]
  back=back[215:675]
  back=cv.resize(back,(1280,720),interpolation=cv.INTER_CUBIC)
  back=back*np.array([.94,.94,.91],np.float32)+np.array([3.,3.,1.],np.float32)
  # Use the moving stone and deck as photographed; key out only the water and green pads.
  floor=np.interp(np.arange(w0),[0,121,378,520,659,802,962,1088,1220,1279],[865,800,625,543,514,497,490,476,489,504]).astype('float32')
  platform=linear(ys,floor[None,:]-10,floor[None,:]+8)
  delta=blur(np.sqrt(((m-ref)**2).sum(2)),1.8)
  if j<=18:
   center=np.interp(j,[0,5,9,11,12,13,14,15,16,17,18],[877,833,799,762,738,711,682,633,602,563,494])
   half=np.interp(j,[0,8,13,18],[265,276,276,317])
   box=linear(xs,center-half-10,center-half+38)*linear(xs,center+half+8,center+half-40)
   top=np.interp(j,[0,5,7,8,9,10,11,12,13,14,15,16,17,18],[-15,-5,5,10,24,42,66,93,136,188,228,305,379,441])
   box*=linear(ys,top-27,top-4)
   # Seed the matte with the warm stone tones that have displaced the old green cast.
   neutral=linear(g-r,23,6)*linear(blue-r,30,10)
   hold=linear(delta,17,38)
   body=((neutral*.75+hold*.6)>.68).astype('uint8')*255
   body[box<.2]=0
   body=cv.morphologyEx(body,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(13,13)))
   cc,lab,stats,_=cv.connectedComponentsWithStats(body,8)
   body=np.uint8(np.isin(lab,1+np.flatnonzero(stats[1:,4]>950)))*255
   cont,_=cv.findContours(body,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)
   body=cv.drawContours(np.zeros_like(body),cont,-1,255,-1).astype('float32')/255.
   body=blur(body,2.45 if j<=9 else 4.)*box
  else:body=np.zeros_like(ys)
  # Retain stone fragments in front. Keep live water spray with its original opacity.
  debris=linear(ys,460,492)*linear(xs,215,310)*linear(xs,1120,1010)*linear(g-r,29,10)
  matte=np.maximum.reduce([body,platform,debris])
  if j>15:
   light=linear(r,107,174)*linear(r-g,-38,-13)*linear(ys,220,310)
   light=np.maximum(light,linear(r-ref[:,:,2],21,97)*linear(ys,225,324))
   matte=np.maximum(matte,light)
  matte=blur(matte,1.65)
  result=m*matte[...,None]+back*(1-matte[...,None])
  final.append(np.clip(result+.5,0,255).astype('uint8'))
  if j in (2,4,6,9,11,13,14,15,16,17,18,19,20,21,23,25,27,30,34,38):masks.append(cv.resize(final[-1],(400,225),interpolation=cv.INTER_AREA))
 img=np.vstack([np.hstack(masks[k:k+4]) for k in range(0,len(masks),4)])
 cv.imwrite(str(u/(fd+'.jpg')),img,[cv.IMWRITE_JPEG_QUALITY,95])
 return final
if __name__=='__main__':
 fg=image_seq(film,2890,2930);pool=image_seq(raw(57),143,181)
 folder=u/'vfx';folder.mkdir(exist_ok=True)
 result=clean(fg,pool,'comptest')
 f=folder/'lake.mkv'
 if not f.exists():
  proc=sp.Popen(['ffmpeg','-hide_banner','-nostdin','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-c:v','ffv1','-level','3','-threads','4','-pix_fmt','bgr0',str(f)],stdin=sp.PIPE)
  for m in result:proc.stdin.write(m.tobytes())
  proc.stdin.close();assert proc.wait()==0
 write(folder/'composite.json',dict(foreground=film.as_posix(),sha256=sha(film),range=[2890,2930],plate=raw(57).as_posix(),waterSha=sha(raw(57)),waterFrames=[143,181],output=sha(f),purpose='cut',referenceUse='preview-only'))
