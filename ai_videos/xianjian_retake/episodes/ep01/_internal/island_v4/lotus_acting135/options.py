from episode import *
import cv2 as cv, numpy as np
cv.setNumThreads(2)
def alt(ser,folder,names,cols=7,sz=264):
 panel=None;dims=[]
 for row,name in enumerate(names):
  path=i/folder/name/'original.mp4'
  cap=cv.VideoCapture(str(path));assert cap.isOpened(),path
  total=round(cap.get(cv.CAP_PROP_FRAME_COUNT))
  fps=cap.get(cv.CAP_PROP_FPS)
  dims.append([name,total,fps,sha(path)])
  if panel is None:panel=np.full(((sz*9//16+22)*len(names),cols*sz,3),20,dtype='uint8')
  points=[int(round((total-1)*x))for x in np.linspace(.014,.97,cols)]
  for j in range(total):
   assert cap.grab()
   if j not in points:continue
   k=points.index(j)
   ret,m=cap.retrieve();assert ret
   h=sz*9//16;x=k*sz;y=row*(h+22)
   panel[y+22:y+22+h,x:x+sz]=cv.resize(m,(sz,h),interpolation=cv.INTER_AREA)
   cv.putText(panel,f'{name}   f{j}',(x+4,y+16),cv.FONT_HERSHEY_SIMPLEX,.44,(165,230,248),1,cv.LINE_AA)
  cap.release()
 assert cv.imwrite(str(u/f'{ser}.jpg'),panel,[cv.IMWRITE_JPEG_QUALITY,93])
 return dims
if __name__=='__main__':
 dat={}
 for ser,folder,names in [('old1','lotus_take115','S34-G02-2 S34-G03-1 S34-G04-1 S34-G04-2 S35-G02-2 S35-G02-3'),('old2','lotus_take115','S35-G05 S36-G01-1 S36-G01-2 S36-G02 S36-G03-1 S36-G04-1 S36-G04-2'),('old3','lotus_take115','S36-G05-1 S36-G05-2 S37-G01 S37-G02 S37-G03 S37-G04-1 S37-G04-2 S37-G06-2'),('alt1','lotus_take128','M014 M015 M016 M017 M018 M020 M021 M022'),('alt2','lotus_take128','M024 M025 M026 M027 M034 M036 M037 M038'),('alt3','lotus_take128','M039 M040 M041 M042 M043 M044 M045'),('alt4','lotus_take128','M046 M047 M048 M049 M052 M053'),('alt5','lotus_take126','M014 M015 M016 M017 M018 M020 M021 M022')]:
  dat[ser]=alt(ser,folder,names.split());print(ser,flush=True)
 write(u/'alternatives.json',dat)
