from pathlib import Path
import cv2,json,numpy as np
b=Path(__file__).resolve().parent
ep=b.parents[1];p=json.loads((ep/'previews/ep01_gaze_cut/preview.json').read_text('utf8'))
cv=cv2.VideoCapture(str(ep/'_internal/threshold_fixes/threshold.mp4'));fps=cv.get(5)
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
panel('reviewbed',[50.6,51.0,51.41,51.93,52.21,52.63,52.89,53.54],320,4)
panel('reviewg1',[224,225,227,228.3,230.5,231.5,232.5,233.2],345,4)
panel('reviewdining',[239.8,245.65,248,249.5,252.4,254,265.91,267.2,268.8,270.3,274.1,276.2,278.45,279.4,281.8,284.18],340,4)
panel('reviewporch',[337.67,339.18,339.8,340.8,341.38,341.93,342.88,343.75,344.45,345.33,346.02,346.47],349,4)
cv.release()
