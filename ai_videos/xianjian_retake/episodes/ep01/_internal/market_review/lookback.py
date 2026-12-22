from pathlib import Path
import cv2,json,numpy as np
b=Path(__file__).resolve().parent
ep=b.parents[1];p=json.loads((ep/'previews/ep01_gaze_cut/preview.json').read_text('utf8'))
cv=cv2.VideoCapture(p['video']);fps=cv.get(5)
def panel(name,times,w=475,cols=3):
 rows=[];allx=[];h=round(w*9/16)
 cv.set(1,round(times[0]*fps)-1)
 for t in times:
  while cv.get(1)<=round(t*fps):assert cv.grab()
  v,x=cv.retrieve();assert v
  a=next(a for a in p['items']if a['t']<=t<a['end'])
  x=cv2.resize(x,(w,h),interpolation=cv2.INTER_AREA)
  x=cv2.copyMakeBorder(x,21,0,0,0,cv2.BORDER_CONSTANT)
  cv2.putText(x,'%02d:%05.2f  %s'%(int(t/60),t%60,a['shot']),(5,16),cv2.FONT_HERSHEY_SIMPLEX,.56,(200,250,255),1,cv2.LINE_AA);allx.append(x)
 while len(allx)%cols:allx.append(np.zeros_like(x))
 cv2.imwrite(str(b/(name+'.jpg')),np.vstack([np.hstack(allx[i:i+cols])for i in range(0,len(allx),cols)]))
panel('bed',[49,50.5,50.88,51.3,51.65,52.3,52.8,114.9,116.5],420)
panel('room',[224.2,225.9,227.3,228.4,229.4,230.5,231,231.9,232.6,233.3,237.78,239.8],460)
panel('table',[241.89,244.6,245.6,246.9,248,249,250,251.4,252.5,253.2,254,255.8])
panel('tablelate',[257.2,258.8,260.9,263.8,267.4,270.8,272.7,274.5,275.9,278.6,280,282])
panel('threshold',[325,328.1,330.75,333.1,335.6,337.3,338.8,339.8,340.8,341.6,342.4,343.3,344.5,344.9,346.2],444)
cv.release()
