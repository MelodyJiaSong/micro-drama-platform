from common108 import *
from audience108 import review
from PIL import Image, ImageDraw
import cv2
def montage(k):
 f=W/k/'original.mp4';c=cv2.VideoCapture(str(f));n=int(c.get(7));hz=round(c.get(5))
 indices=list(range(3,n,round(hz*(.88 if int(k[1:])<=5 else .58))))
 if indices[-1]<n-5:indices.append(n-3)
 return c,indices,hz
def assemble(gg):
 arr=[];width=245;cols=6;h=138
 for k in gg:
  c,ii,hz=montage(k)
  for i in range(ii[-1]+1):
   ok,x=c.read()
   if i in ii:
    arr.append((k+'  %.2fs'%(i/hz),Image.fromarray(cv2.cvtColor(cv2.resize(x,(width,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB))))
  c.release()
 sheet=Image.new('RGB',(width*cols,((len(arr)+cols-1)//cols)*(h+16)),'#111')
 for j,(txt,im)in enumerate(arr):
  x,y=j%cols*width,j//cols*(h+16);sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+4,y+h),txt)
 f=W/(gg[0]+'-'+gg[-1]+'.jpg');sheet.save(f,quality=92);return f
if __name__=='__main__':
 m=W/'take-review.json'
 refs=[assemble(x)for x in (keys[:3],keys[3:5],keys[5:8],keys[8:])]
 save(m,{k:read(W/k/'video.json')['sha']for k in keys})
 q='独立观众审查这十一组生成视频的实拍抽帧。只依据这些画面。按顺序从渡海到林战结束，小妖应同色共两只，之后大妖现身。聚焦看得懂与否、连续性、攻击动作因果、左右方位、变形和违和感。按组号和时间给出具体剪辑建议，指出肉眼最容易发现的主要问题。只审画面，不臆断声音，不用工具不读写文件。中文500字以内。'
 review('take-eye',m,q,refs)

