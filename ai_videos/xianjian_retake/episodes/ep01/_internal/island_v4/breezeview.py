from breezecut import *
from PIL import Image, ImageDraw
import cv2
def sample(k,points=(0,),w=215,c=4,source=None,name=None):
 p=getsource('ep1_s'+k) if source==None else Path(source)
 shots=cv2.VideoCapture(str(p));fps=shots.get(5)
 a=list(points);out=Image.new("RGB",(w*c,((len(a)+c-1)//c)*(w*9//16+14)))
 draw=ImageDraw.Draw(out)
 for j,t in enumerate(a):
  shots.set(1,round(t*fps/24));ok,img=shots.read()
  if not ok:continue
  tile=Image.fromarray(cv2.cvtColor(cv2.resize(img,(w,w*9//16),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB))
  x=j%c*w;y=j//c*(w*9//16+14);out.paste(tile,(x,y));draw.text((x,y+w*9//16),str(t))
 shots.release()
 out.save(T/('scan'+(name or k)+'.jpg'),quality=93)
def motion(k):
 p=getsource('ep1_s'+k);buf=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(p),'-an','-vf','fps=24,scale=120:68','-f','rawvideo','-pix_fmt','gray','-'])
 mat=np.frombuffer(buf,dtype=np.uint8).reshape(-1,120*68).astype('f');diff=np.abs(np.diff(mat,axis=0)).mean(1)
 print(k,[(i+1,int(x))for i,x in enumerate(diff) if x>20 and x>=np.max(diff[max(0,i-2):i+3])], 'bright',[(int(i),int(mat[i].mean()))for i in np.argsort(mat.mean(1))[:-13:-1]] if k=='40_g1'else '')

