from inspect_inn import *
cv2.setNumThreads(2)
base=P/'screen_41ccbea8a54c.mp4'
src=next((E/'scenes/s5').rglob('*a982f02d.mp4'))
def frame(f,k):
 cap=cv2.VideoCapture(str(f));cap.set(1,k);ok,z=cap.read();cap.release();assert ok;return z
plate=frame(src,230)
ref=frame(base,4690)
def smooth(u):
 u=np.clip(u,0.,1.);return u*u*(3-2*u)
def make():
 y,x=np.mgrid[0:720,900:1280].astype('f')
 z=ref[:,900:]
 left=962+.023*(420-y)
 edge=left+23
 xx=np.where(x<edge,876+(x-left)*1.46,954+(x-edge)*1.44)
 xx=np.where(xx>1118,1118+(xx-1118)*.86,xx)
 yy=np.interp(y,[0,175,275,370,405,572,652,720],[0,61,152,213,265,579,692,719]).astype('f')
 # Keep the timber free of background hair and shoulder, using the same post's lit face.
 X=xx.copy()
 X=np.where((yy>=211)&(xx>948)&(xx<1027),np.maximum(xx,1027-(xx-948)*.04),X)
 Y=yy.copy()
 X=np.where((xx<954)&(yy>200),903+(xx-906)*.3,X)
 Y=np.where((xx<954)&(yy>200),200-(yy-200)*.028,Y)
 # Carry the full grain down the narrow exposed edge beside the actor.
 u=smooth((yy-181)/30)*smooth((1040-xx)/46)*smooth((xx-936)/20)
 X=X*(1-u)+u*(996+(xx-953)*.46)
 Y=Y*(1-u)+u*(110+(y-337)*.34)
 X=np.where(xx>1278,1278-(xx-1278),X)
 layer=cv2.remap(plate,X.astype('f'),Y.astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f')
 # Reuse the side of the actual door, at the same height as the other knocker.
 door=cv2.remap(ref,(x-left+976).astype('f'),y,cv2.INTER_LINEAR).astype('f')
 post=cv2.remap(ref,(1099+(x-edge)*.94).astype('f'),y,cv2.INTER_LINEAR).astype('f')
 top=smooth((y-250)/110)*smooth((xx-992)/42)
 post=post*(.67+.27*smooth((x-edge)/24))[:,:,None]
 corner=smooth((x-edge)/2)[:,:,None]
 upper=door*(1-corner)+post*corner
 blend=np.maximum(top,smooth((y-455)/62))*smooth((1116-xx)/21)
 window=cv2.remap(ref,(176-(x-1108)*.94).astype('f'),y,cv2.INTER_CUBIC).astype('f')
 w=smooth((xx-1110)/8)*smooth((535-y)/108)
 blend=np.maximum(blend,smooth((xx-1092)/12))
 layer=upper*(1-blend[:,:,None])+layer*blend[:,:,None]
 layer=layer*(1-w[:,:,None])+window*w[:,:,None]*1.09
 layer=cv2.GaussianBlur(layer,(5,5),.69)
 light=.85+.35*np.exp(-((x-1018)/37)**2)
 light*=1-.12*smooth((x-1103)/60)*smooth((210-y)/78)
 light*=1-.45*np.exp(-((x-1012)/39)**2-((y-463)/96)**2)
 light*=1-.35*np.exp(-((x-1030)/26)**2-((y-564)/90)**2)
 light*=1-.28*smooth((y-605)/35)
 layer*=light[:,:,None]
 # Matte follows the seated actor, not the door. Coordinates relative to frame 4690.
 path=[(900,385),(947,385),(964,410),(971,404),(977,397),(981,388),(986,385),(995,386),(1000,391),(1004,399),(1010,407),(1014,420),(1012,443),(1006,463),(1012,482),(1026,494),(1031,508),(1034,533),(1035,552),(1032,590),(1028,616),(1031,635),(1027,651),(900,666)]
 mat=np.zeros_like(x);cv2.fillPoly(mat,[np.int32(path)-np.int32([900,0])],1.)
 alpha=smooth((x-left+2)/4)*smooth((np.interp(x,[960,970,978,985,995,1003,1010,1020],[347,406,395,384,384,392,402,425])-y+6)/12+smooth((x-1008)/10))*(1-cv2.GaussianBlur(mat,(11,11),1.75))
 alpha=np.maximum(alpha,smooth((x-1008)/10)*(1-cv2.GaussianBlur(mat,(11,11),1.75)))
 alpha*=smooth((np.interp(x,[930,950,1012,1055,1080,1098,1120,1150,1200,1230,1280],[421,430,652,661,665,663,644,642,659,678,675])-y)/13)
 alpha=np.maximum(alpha,smooth((x-1050)/24)*smooth((1236-x)/33)*smooth((y-606)/20))
 # Replace foreground column down to floor with floor from this same angle.
 floor=cv2.remap(ref,(845+(x-1050)*.49).astype('f'),np.maximum(y,658).astype('f'),cv2.INTER_LINEAR).astype('f')
 t=smooth((y-646)/30)
 layer=layer*(1-t[:,:,None])+floor*t[:,:,None]*.54
 return layer,alpha.astype('f')
layer,alpha=make()
def track(z):
 a,b=[cv2.cvtColor(f[:,900:],cv2.COLOR_BGR2GRAY)for f in (ref,z)]
 pts=cv2.goodFeaturesToTrack(a,240,.006,5)
 ends,good,_=cv2.calcOpticalFlowPyrLK(a,b,pts,None,winSize=(25,25),maxLevel=3)
 mask=good.ravel()>0
 m,inl=cv2.estimateAffinePartial2D(pts[mask],ends[mask],ransacReprojThreshold=1.3)
 assert sum(inl)>35
 return m
def patch(z,k):
 if k>=5216:
  # Light wraps around the pillar. The right edge recedes against the shadowed wall.
  y,x=np.mgrid[:720,900:1280].astype('f')
  u=x-(924-y*.023)
  roll=1+.16*np.exp(-((u-59)/44)**2)-.48*smooth((u-157)/118)+.13*smooth((u-287)/4)
  z[:,900:]=np.clip(z[:,900:]*roll[:,:,None],0,255).astype('uint8')
  return z
 m=track(z)
 def warp(q):return cv2.warpAffine(q,m,(380,720),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 a=warp(alpha)[:,:,None]
 z[:,900:]=np.clip(warp(layer)*a+z[:,900:]*(1-a)+.5,0,255).astype('uint8')
 return z
ranges=[(4566,4592),(4646,4697),(5216,5373)]
if __name__=='__main__':
 clips=[]
 for a,b in ranges:
  for k in [a,(a+b)//2,b-1]:
   z=frame(base,k);v=patch(z.copy(),k)
   if k<5000:print(k,track(z).round(3))
   if k in (4696,5294):cv2.imwrite(str(W/f'fix{k}.jpg'),v)
   clips.append(cv2.resize(v[:,850:],(275,460)))
 cv2.imwrite(str(W/'sample.jpg'),np.vstack([np.hstack(clips[j:j+3])for j in (0,3,6)]))
