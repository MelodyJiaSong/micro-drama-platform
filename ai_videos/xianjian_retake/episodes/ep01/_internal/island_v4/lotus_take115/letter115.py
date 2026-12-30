from sign115 import *
def remap():
 c=cv2.VideoCapture(str(input))
 arr=[]
 while True:
  ok,f=c.read()
  if not ok:break
  arr.append(cv2.cvtColor(f[490:],cv2.COLOR_BGR2GRAY))
 c.release()
 base=147;aff={base:np.eye(3)}
 for step in [-1,1]:
  for i in range(base+step,48 if step<0 else len(arr),step):
   prev=i-step;H=aff[prev]
   xy=np.float32([[x,y] for x in range(630,994,12) for y in range(63,172,12)])
   p=cv2.perspectiveTransform(xy[:,None],H)
   q,st,err=cv2.calcOpticalFlowPyrLK(arr[prev],arr[i],p,None,winSize=(25,25),maxLevel=3)
   ids=(st[:,0]==1)&(err[:,0]<12)&(q[:,0,0]<1270)&(q[:,0,1]<223)
   if ids.sum()<10:break
   M,_=cv2.estimateAffine2D(p[ids],q[ids],ransacReprojThreshold=1.1)
   aff[i]=np.vstack([M,[0,0,1]])@H
   if (aff[i]@np.array([838,120,1]))[0]>1290:break
 save(d/'affine.json',{str(k):v.tolist()for k,v in aff.items()})
 print([(i,tuple((aff[i]@np.array([839,70,1]))[:2].round().astype(int).tolist()))for i in sorted(aff) if i%18==0 or i in (min(aff),62,72,147,len(arr)-1)])
def grade():
 # Composite a bevelled glyph into the final plate in camera space. Preserve the original audio.
 aff=read(d/'affine.json')
 font="drawtext=fontfile='C\\:/Windows/Fonts/simkai.ttf':text='天':fontsize=320:fontcolor=white:x=40:y=40,format=gray"
 raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-f','lavfi','-i','color=black:s=400x400:d=0.1','-vf',font,'-frames:v','1','-pix_fmt','gray','-f','rawvideo','-'])
 a=np.frombuffer(raw,np.uint8).reshape(400,400)
 y,x=np.where(a>80);g=cv2.resize(a[min(y):max(y)+1,min(x):max(x)+1],(130,82),interpolation=cv2.INTER_AREA)
 m=np.zeros((100,150),'f');m[8:90,10:140]=g/255
 m=cv2.dilate(m,np.ones((3,3),'B'))
 m=cv2.warpAffine(m,np.float32([[1,.086,-4.3],[0,1,0]]),(150,100))
 mat=cv2.GaussianBlur(m,(0,0),1.65);ridge=np.roll(mat,(3,1),(0,1))
 delta=((-35*mat+11*ridge-8*np.roll(mat,(-2,0),(0,1))))[...,None]
 cover=np.zeros_like(m);cover[1:97,2:147]=1
 cover=cv2.GaussianBlur(cover,(0,0),2,borderType=cv2.BORDER_CONSTANT)
 cap=cv2.VideoCapture(str(input));tmp=d/'letter.mkv'
 proc=sp.Popen(['ffmpeg','-y','-nostdin','-v','error','-f','rawvideo','-pix_fmt','bgr24','-r','24','-s','1280x720','-i','-','-an','-c:v','libx264','-crf','10','-preset','veryfast','-threads','4','-pix_fmt','yuv420p',tmp],stdin=sp.PIPE)
 i=0;snips=[]
 while True:
  ok,f=cap.read()
  if not ok:break
  if str(i)in aff:
   b=f[490:];h=np.array(aff[str(i)])@np.array([[1,0,839],[0,1,70],[0,0,1]])
   plate=cv2.warpAffine(b,h[:2],(150,100),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT).astype('f')
   # continuous stone grain sampled in the same frame outside the strokes
   clean=cv2.morphologyEx(plate,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,19)))
   clean=cv2.GaussianBlur(clean,(0,0),3.4)-3.2
   grain=(np.random.default_rng(610).standard_normal((100,150,1))*1.25).astype('f')
   paint=clean+grain+delta
   if i>241:paint=cv2.GaussianBlur(paint,(0,0),min(2.3,.15*(i-241)))
   diff=(paint-plate)*cover[:,:,None]
   b[:]=np.clip(b.astype('f')+cv2.warpAffine(diff,h[:2],(1280,230)),0,255).astype('uint8')
   if i in (62,72,78,91,120,147,182,230,258):
    snips.append(cv2.resize(b[:,500:],(390,115),interpolation=cv2.INTER_AREA))
  proc.stdin.write(f.tobytes());i+=1
 proc.stdin.close();assert proc.wait()==0;cap.release()
 cv2.imwrite(str(W/'glyphcheck.jpg'),np.vstack([np.hstack(snips[i:i+3])for i in range(0,len(snips),3)]),[1,96])
 save(d/'composite.json',dict(original=sha(input),out=sha(tmp),transforms=sha(d/'affine.json'),frames=i,operation='石刻末字 洞 → 天'))
if __name__=='__main__':remap();grade()
