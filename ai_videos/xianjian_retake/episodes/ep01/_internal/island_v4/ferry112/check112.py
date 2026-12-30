from newstory112 import *
# Contact sheets are QC thumbnails of our project frames.
import cv2
def panel(items,name,w,h,cols):
 p=np.zeros((h*((len(items)+cols-1)//cols),w*cols,3),dtype=np.uint8)
 for i,row in enumerate(items):
  x,y=i%cols*w,i//cols*h
  pic=cv2.resize(cv2.imdecode(np.fromfile(row['file'],dtype=np.uint8),1),(w,h),interpolation=cv2.INTER_AREA)
  p[y:y+h,x:x+w]=pic
  cv2.putText(p,str(row['num']),(x+7,y+15),0,.45,(0,0,0),3,cv2.LINE_AA)
  cv2.putText(p,str(row['num']),(x+7,y+15),0,.45,(255,255,255),1,cv2.LINE_AA)
 cv2.imencode('.jpg',p,[1,90])[1].tofile(str(W/name))
if __name__=='__main__':
 rows=parse()
 for a in range(4):panel(rows[a*48:(a+1)*48],f'part{a}.jpg',222,125,6)
 panel([r for r in rows if r['num'] in (11,12,201,202,203,13,-4,-5,-6,-7,-8,204,-9,-10,-11,-12,26,27,28,29,30,31,32,33)],'face.jpg',336,189,4)
 panel([r for r in rows if r['num'] in (68,69,70,71,72,206,207,208,209,73,211,74,75,76,77,78)],'gap.jpg',336,189,4)
 panel([dict(file=str(W/f'maps/{j:02}.jpg'),num=j)for j in range(1,25)],'all.jpg',308,173,4)
