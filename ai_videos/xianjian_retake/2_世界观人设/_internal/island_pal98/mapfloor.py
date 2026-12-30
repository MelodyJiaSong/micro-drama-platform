from terrain import *
import cv2
cv2.setNumThreads(2)
from collections import Counter
from PIL import ImageDraw
def read(f):return json.loads(f.read_bytes())
def atlas(n):
 t,pix,fore,alpha,*_=mapimg(n)
 pix[alpha>0]=fore[alpha>0]
 return np.array(im(pix).convert('RGB'))
def samples(n):
 path=root/'traversal/steps18'
 shots=read(path/'surveyed.json');canvas=atlas(n);base=cv2.cvtColor(canvas,cv2.COLOR_RGB2GRAY)
 offset=[]
 for rec in shots[::25]:
  u,v=rec['cell'];x,y=(u-v)*16,(u+v)*8
  patch=cv2.cvtColor(np.array(Image.open(root/rec['frame'])),cv2.COLOR_RGB2GRAY)
  x0=max(0,x-201);y0=max(0,y-138)
  roi=base[y0:y+157,x0:x+205]
  if min(roi.shape)<200 or roi.shape[1]<320:continue
  sim=cv2.matchTemplate(roi,patch,cv2.TM_CCOEFF_NORMED)
  _,m,_,p=cv2.minMaxLoc(sim)
  if m>.65:offset.append((x0+p[0]-x+160,y0+p[1]-y+112))
 print(Counter(offset),flush=True)
 return Counter(offset).most_common()[0][0]
def keying(n):
 mat=atlas(n);dx,dy=samples(6);marks=[];work=Image.fromarray(mat);ink=ImageDraw.Draw(work)
 for u in range(22,135):
  for v in range(-39,60):
   x=(u-v)*16+dx;y=(u+v)*8+dy
   if not (12<x<2035 and 8<y<2030):continue
   r,g,b=map(float,np.median(mat[y-5:y+2,x-7:x+7],axis=(0,1)))
   tone='pile'if min(r,g,b)>112 and max(r,g,b)-min(r,g,b)<37 else 'leaf'if g>1.1*r and g>b*1.45 and g>36 else 'rock' if r>53 and g>47 else None
   if tone:
    marks.append([u,v,tone])
    ink.line([x-2,y-1,x+2,y-1],fill={'pile':'white','leaf':'lime','rock':'red'}[tone],width=1)
 print(Counter(z[2]for z in marks),flush=True)
 dump(root/f'floor{n}.json',marks)
 work.thumbnail((1100,1100));work.save(root/f'floor{n}.jpg',quality=93)
if __name__=='__main__':
 keying(6);keying(25)