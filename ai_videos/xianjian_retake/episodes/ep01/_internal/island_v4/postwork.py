from dposts import *
def ease(x):
 x=np.clip(x,0.,1.);return x*x*(3-2*x)
def plate():
 seq=np.load(C/'edge.npy',mmap_mode='r')
 cap=cv2.VideoCapture(str(mov1));cap.set(1,4896);ok,img=cap.read();cap.release()
 assert ok and sha(mov1)==a['sha256']
 y,x=np.mgrid[:720,:280].astype('f')
 points=cv2.goodFeaturesToTrack(cv2.cvtColor(seq[0],cv2.COLOR_BGR2GRAY),70,.01,5,mask=((x>196)&(x<251)&(y<620)).astype('uint8'))
 ref=cv2.cvtColor(seq[0],cv2.COLOR_BGR2GRAY)
 motion=[]
 for frame in seq[:191]:
  tr,flag,err=cv2.calcOpticalFlowPyrLK(ref,cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),points,None,winSize=(17,17),maxLevel=2)
  diff=(tr-points).reshape(-1,2)[flag.ravel()>0]
  motion.append(np.median(diff,0))
 dx,dy=np.array(motion).T
 print('shift',dx.min(),dx.max(),dy.min(),dy.max(),flush=True)
 mask=(y>325)&(y<695)&(x>147)&(x<212)
 # Maintain the actual shoulder and moving sleeve in front of the post.
 colors=seq[:191,:,140:220].astype('f')
 # edge of clothing is blue grey against warm timber tones
 r=colors[:,:,:,2];g=colors[:,:,:,1];b=colors[:,:,:,0]
 outer=np.argmax(((((r-b)<9)&(b>27))|((x[:,140:220]<167)&(r-b<23)))[:,:,::-1],2)
 sleeve=219-outer
 sleeve[sleeve==219]=168
 from scipy.ndimage import median_filter,gaussian_filter
 sleeve=gaussian_filter(median_filter(np.clip(sleeve.astype('f'),153,202),size=(3,7)),sigma=(.64,2.1))
 # The shoulder remains still against the support
 guideY=[0,10,47,190,313,340,367,384,400,415,500,580,605,620,675,720]
 guideX=[191,189,179,178,178,178,178,186,194,198,201,193,190,189,177,174]
 xs=np.interp(y,guideY,guideX).astype('f')
 seen=[];samples={}
 def timb(k):
  xx=x-dx[k];yy=y-dy[k]
  left=175+0.008*(yy-360)-6*ease((yy-644)/6)
  horizon=yy+1.5*np.cos((xx-170)*.044)
  ymap=np.interp(horizon,[0,50,357,640,720],[110,145,357,601,672]).astype('f')
  xmap=1061+np.clip((xx-left)*1.045,0,124)
  tex=cv2.remap(img,xmap,ymap,cv2.INTER_CUBIC).astype('f')
  # sidelight matches sun outside while retaining the same wood grain and stone plinth
  sidelight=.68+.70*np.exp(-((xx-201)/46)**2)+.40*np.exp(-((xx-177)/6)**2)
  sidelight*=1-.16*ease((yy-484)/70)
  sidelight=1+(sidelight-1)*ease((649-yy)/11)
  gap=xs-xx
  leg=np.maximum(sleeve[k,:,None]+1.,174)
  limb=(yy>374)&(yy<664)
  hand=np.where(limb,np.minimum(xs+1.8,np.maximum(leg,xs-7)),left)
  hand=np.where((yy>348)&(yy<395),np.maximum(xs-1.2,hand),hand)
  boundary=np.maximum(hand,left)
  drop=ease((yy-325)/43)*ease((682-yy)/67)
  sidelight*=1-.49*np.exp(-((xx-boundary)/12)**2)*drop
  sidelight*=.68+.32*ease(yy/88)
  layer=np.clip(tex*sidelight[:,:,None],0,255).astype('uint8')
  al=ease((xx-boundary+2.2)/4.6)
  al=cv2.GaussianBlur(al,(7,7),1.05)[:,:,None]
  z=np.rint(seq[k]*(1-al)+layer*al).astype('uint8')
  return z
 for k in range(191):
  result=timb(k)
  seen.append(result)
  if k in [0,12,23,35,48,70,89,100,120,143,175,190]:
   path=C/f'patch{k}.png';cv2.imwrite(str(path),result);samples[str(k)]=path
 sheet(samples,'postv',6,201,486)
 assert np.array_equal(np.stack(seen)[:,:,:146],seq[:191,:,:146])
 cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-s','280x720','-framerate','24','-pixel_format','bgr24','-i','-','-c:v','ffv1','-pix_fmt','bgr0','insert.mkv']
 subprocess.run(cmd,input=np.stack(seen).tobytes(),cwd=C,check=True)
 wr(C/'post.json',dict(video=sha(mov1),frames=[5000,5191],texture=4896,offset=[1000,0],sha=sha(C/'insert.mkv')))
if __name__=='__main__':plate()