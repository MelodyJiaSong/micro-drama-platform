from compare import *
import cv2
cv2.setNumThreads(2)
target=drama/'episodes/ep01/previews'
video=root/'film';video.mkdir(exist_ok=True)
for name in ('ep03_landfall','ep04_promise09','ep06_story_v5'):
 data=json.loads((target/name/'preview.json').read_bytes());path=Path(data['video'])
 print(name,flush=True)
 cap=cv2.VideoCapture(str(path));assert cap.isOpened()
 frames=[];ev=[]
 for j,t in enumerate(data['items']):
  if 't' not in t:continue
  time=(float(t['t'])+float(t.get('end',float(t['t'])+.8)))/2
  cap.set(cv2.CAP_PROP_POS_MSEC,time*1000)
  ok,im=cap.read()
  if not ok:continue
  f=video/f'{name}_{j:03}.jpg'
  f.write_bytes(cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,89])[1].tobytes())
  label=str(t.get('shot',j))+' '+str(round(time,2))
  frames.append((label,f));ev.append(dict(time=time,frame=cap.get(cv2.CAP_PROP_POS_FRAMES)-1,file=f.name,sha=sha(f),item=t.get('title')))
 cap.release()
 dump(video/(name+'.json'),dict(source=data['video'],sha256=sha(path),samples=ev))
 for k in range(0,len(frames),36):
  sheet('cut_'+name+str(k),[frames[i:min(i+6,k+36)] for i in range(k,min(k+36,len(frames)),6)],192,108)
 print(name,len(ev),flush=True)