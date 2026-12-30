from episode import *
import cv2 as cv,numpy as np
from frames import cards
cv.setNumThreads(3)
work=u/'vfx';work.mkdir(exist_ok=True)
index=read(u/'old_inputs.json')[0]
assert sha(index['path'])==index['sha256']
plate=cv.imread(index['path'])
cap=cv.VideoCapture(str(raw(16)))
Y,X=np.mgrid[:720,:1280].astype('float32')
def lerp(a,b,y):return np.clip((y-a)/(b-a),0,1)
def fit(im,k):
 b,g,r=cv.split(im.astype('float32'))
 # Foreground silhouette on the original moving take. The background is an archived, finished
 # view of the empty island from the immediately preceding setup. No height/pose synthesis.
 mask=((((r-g)>-2)&(r-b>1))|((g<70)&(b<81)&(r<78)&(g-r<12)&(b-r<18))|((r-g>-7)&(g<113)&(r-b>-10)))
 body=mask & (Y>50)&(Y<555)&(abs(X-646)<np.interp(k,[0,36,45,49,54,67],[150,175,181,256,331,326]))
 body&=~((Y<110)&(abs(X-650)>125))
 body&=~((Y>491)&(abs(X-650)>152))
 body&=~((Y>420)&(abs(X-650)>144)&(X<800))
 def component(m,x,y):
  mm=(m.astype('uint8')*255)
  mm=cv.morphologyEx(mm,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5)))
  c,_=cv.findContours(mm,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)
  found=[z for z in c if cv.pointPolygonTest(z,(x,y),False)>=0]
  if not found:found=[max(c,key=cv.contourArea)]
  return cv.drawContours(np.zeros_like(mm),found,-1,255,-1)
 actor=component(body,641,307)
 actor[(g-r>14)&(b-r>5)&(Y>351)]=0
 actor[(g-r>14)&(Y>397)&(g-b>13)&(X<804)]=0
 actor=cv.morphologyEx(actor,cv.MORPH_CLOSE,np.ones((5,5),np.uint8))
 top=483+np.interp(k,[0,15,32,44,56,67],[0,-15,-35,-38,-19,-17])+.00114*(X-650-0.018*k*k)**2
 # Copper is selected separately. Omit the green fixed pads and previously repeated copper leaf.
 copper=(Y>top-25)&(r>g+3)&(g>b-3)&(X>238)&(X<956)
 lp=component(copper,625,586)
 a=cv.GaussianBlur(cv.morphologyEx(cv.max(actor,lp),cv.MORPH_CLOSE,np.ones((5,5),np.uint8)),(0,0),1.2).astype('float32')/255
 # Keep the photographed water just below the near rim, including the actual ripples and reflection.
 edge=top+11
 a=np.maximum(a,lerp(edge,edge+12,Y)*lerp(314,412,X)*lerp(938-1.45*k,815-0.92*k,X))
 # Reframe the empty island plate behind the steps. The camera travels with the leaf.
 travel=(max(k-15,0)/52)**1.48
 scale=2.42-.21*travel
 shift=446-197*travel
 xp=(X-658)/scale+615-19*travel
 yp=(Y-shift)/scale+425
 dx=cv.remap(plate,xp.astype('f'),yp.astype('f'),cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
 dx=cv.GaussianBlur(dx,(0,0),1.35+travel)*np.array([.91,.945,.975])
 # Match cooler dusk water. Preserve the source leaf and performance at full opacity.
 out=np.clip(im*a[...,None]+dx*(1-a[...,None]),0,255).astype('uint8')
 return out,a
if __name__=='__main__':
 path=work/'depart3.mkv'
 cmd=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','bgr24','-r','24','-s','1280x720','-i','-', '-c:v','ffv1','-level','3','-pix_fmt','bgr0','-threads','3',str(path)]
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 for k in range(68):
  ok,m=cap.read();assert ok;out,a=fit(m,k)
  # The exposed part of the frame is always the recorded actor and actual contact surface.
  # Use a close boot insert, then the arrested movement of the arms. Keep the arms inside the crop.
  if k<33:out=cv.resize(out[330:672,325:933],(1280,720),interpolation=cv.INTER_LANCZOS4)
  else:out=cv.resize(out[18:522,188:1084],(1280,720),interpolation=cv.INTER_LANCZOS4)
  if k in [4,23,34,47,52,55,59,63,67]:
   cv.imwrite(str(work/f'caught{k}.jpg'),out,[cv.IMWRITE_JPEG_QUALITY,95])
  proc.stdin.write(out.tobytes())
 cap.release();proc.stdin.close();assert proc.wait()==0
 cards(path,[('lift',0,20),('transfer',20,42),('wobble',42,58),('recover',58,68)],4,4,[0,.33,.67,1],332,'caught')
 write(work/'depart3.json',dict(foreground=raw(16).as_posix(),range=[0,68],foregroundDigest=sha(raw(16)),plate=index['path'],plateDigest=index['sha256'],purpose='cut',referenceUse='preview-only',output=sha(path)))
