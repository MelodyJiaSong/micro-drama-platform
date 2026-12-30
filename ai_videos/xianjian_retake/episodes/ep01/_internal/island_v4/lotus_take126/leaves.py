"""Secondary colour correction for a moving shot. No replacement frames."""
from plates import *
from outtakes import strip
def leafmask(k,i,w,h):
 mask=np.ones((h,w),'f')
 def cover(points):
  p=np.array(np.array(points)*[w/720,h/405],np.int32)
  cv2.fillPoly(mask,[p],0.)
 if k==7:
  # follow belt, outer sleeve, skirt, hands, not the water
  u=np.interp(i,[0,27,43,54,63,80,96],[123,130,167,245,306,333,341])
  v=np.interp(i,[0,36,49,54,63,77,96],[217,217,241,266,270,232,225])
  cover([(u-93,-5),(u+100,-5),(u+100,v-118),(u+64,v-57),(u+54,v-5),(u-44,v),(u-50,v-68),(u-90,v-80)])
 elif k==10:
  u=np.interp(i,[0,25,43,56,71,90],[285,304,342,366,395,408])
  v=np.interp(i,[0,28,45,66,92],[246,255,261,263,270])
  cover([(0,0),(720,0),(720,211),(u+97,211),(u+54,v+1),(u-54,v+1),(u-105,196),(0,190)])
 elif k==11:
  u=np.interp(i,[0,10,26,43,53,64,73,85,97],[295,291,305,329,349,367,362,361,353])
  v=np.interp(i,[0,11,20,28,35,44,52,60,70,81,91,97],[82,98,102,112,133,181,219,254,265,268,267,263])
  width=np.interp(i,[0,30,45,58,69,81,96],[85,85,84,78,63,48,35])
  cover([(u-width*1.38,-5),(u+width*1.32,-5),(u+width*1.33,v*.78),(u+width*.76,v+7),(u-width*.8,v+7),(u-width*1.38,v*.78)])
 elif k==12:
  mask.fill(0)
  u=np.interp(i,[0,47,96],[201,205,212])
  cv2.ellipse(mask,(int(u*w/720),int(320*h/405)),(int(94*w/720),int(81*h/405)),0,0,360,1.,-1)
  cv2.ellipse(mask,(int(40*w/720),int(398*h/405)),(int(94*w/720),int(83*h/405)),0,0,360,1.,-1)
  mask[:int(h*.603)]=0
 else:raise KeyError(k)
 if k==7:mask[:int(h*.36)]=0
 return cv2.GaussianBlur(mask,(0,0),w/135)
def tint(k,i,v):
 h,w=v.shape[:2]
 hsv=cv2.cvtColor(v,cv2.COLOR_BGR2HSV)
 hue,s,b=cv2.split(hsv.astype('f'))
 warm=np.clip((21-hue)/7,0,1)*np.clip((hue-1)/5,0,1)
 if k==11:warm=np.maximum(warm,np.clip((hue-168)/10,0,1)*.74)
 strength=warm*np.clip((s-13)/32,0,1)*np.clip((b-33)/34,0,1)
 protect=leafmask(k,i,w,h)
 # Secondary key on leaf pigments whose chroma is distinct from the costume.
 if k==11:
  yy,xx=np.ogrid[:h,:w]
  t=np.interp(i,[0,10,26,43,53,64,73,85,97],[295,291,305,329,349,367,362,361,353])
  bright=np.clip((13.4-hue)/2.4,0,1)*np.clip((hue-1)/2,0,1)*np.clip((s-20)/25,0,1)*np.clip((b-76)/35,0,1)
  protect=np.maximum(protect,bright*np.clip((np.abs(xx*720/w-t)-31)/17,0,1))
  hand=np.interp(i,[0,30,45,55,65,75,90,97],[110,104,86,71,58,50,39,35])
  maskw=np.abs(xx*720/w-t)
  reach=np.clip((maskw-hand*1.48+16)/16,0,1)
  y0=np.interp(i,[0,30,45,55,65,75,90,97],[0,28,102,153,192,204,232,233])
  reach=np.maximum(reach,np.clip((np.abs(yy*405/h-y0)-32)/10,0,1))
  protect*=reach
  strength=np.clip((16-hue)/5,0,1)*np.clip((s-6)/21,0,1)*np.clip((b-52)/38,0,1)
  protect=cv2.GaussianBlur(protect.astype('f'),(7,7),1.4)
 if k in (7,10):
  yy,xx=np.ogrid[:h,:w]
  hot=np.clip((s-63)/24,0,1)*np.clip((b-140)/27,0,1)
  protect=np.maximum(protect,hot*np.clip((yy*405/h-210)/16,0,1))
 matte=protect*cv2.GaussianBlur(strength,(5,5),1.)
 # retain surface detail and shading while bringing metal highlights down
 lumin=cv2.cvtColor(v,cv2.COLOR_BGR2GRAY).astype('f')
 high=lumin-cv2.GaussianBlur(lumin,(0,0),2.5)
 m=np.clip(lumin*.56+high*.68+21,0,255)
 if k==11:m+=3
 sat=np.clip(.60*s+30,0,116)
 water=cv2.cvtColor(cv2.merge([np.clip(67+(hue-9)*.12,51,71),sat,m]).astype('uint8'),cv2.COLOR_HSV2BGR)
 return np.clip(v.astype('f')+(water.astype('f')-v)*matte[:,:,None],0,255).astype('uint8')
def build(k,version):
 key=f'M{k:03}';source=W/key/'original.mp4'
 assert sha(source)==read(W/key/'video.json')['sha']
 target=W/key/(version+'.mkv');out=sp.Popen(['ffmpeg','-loglevel','error','-nostdin','-f','rawvideo','-s','1280x720','-pixel_format','bgr24','-framerate','24','-i','-','-i',source,'-map','0:v','-map','1:a','-c:v','ffv1','-threads','4','-pix_fmt','yuv420p','-c:a','copy',target],stdin=sp.PIPE)
 c=cv2.VideoCapture(str(source));l=[];j=0
 while True:
  ok,img=c.read()
  if not ok:break
  v=tint(k,j,img);out.stdin.write(v.tobytes())
  if j in [18,36,53,64,73,84]:l.append(cv2.resize(v,(266,150),interpolation=cv2.INTER_AREA))
  j+=1
 c.release();out.stdin.close();assert out.wait()==0 and j==read(W/key/'video.json')['frames']
 write(target.with_suffix('.json'),dict(sha=sha(target),source=sha(source),frames=j,grader=sha(__file__)))
 return np.hstack(l)
if __name__=='__main__':
 result=[build(int(i),sys.argv[1]) for i in sys.argv[2:]]
 cv2.imwrite(str(W/(sys.argv[1]+'.jpg')),np.vstack(result),[cv2.IMWRITE_JPEG_QUALITY,96])
