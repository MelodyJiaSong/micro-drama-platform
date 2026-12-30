from scout import *
import cv2,numpy as np,subprocess
direc=I/'reeds';book=rd(direc/'pondplan.json');base=E/'previews';full=base/'ep03_island_full';single=base/'first_meeting_zl75';rec=base/'ep03_spring_game'
a=rd(rec/'_internal/evidence.json');pulse=[t for t,e in a['clips'][0]['sound'] if e==107]
assert len(book['hits'])==len(pulse) and max(abs((h-book['hits'][0])/24-(t-pulse[0])/1000)for h,t in zip(book['hits'],pulse))<1/48+.00001
def frame(cap,j):
 cap.set(1,j);ok,f=cap.read()
 assert ok and np.std(f)>2,j
 return cv2.resize(f,(320,180),interpolation=cv2.INTER_AREA)
clips={};points=sorted(set([20,395,406,605,668,700,745,930,999,1285,1486,1511,1599,1662,*[t+1 for t in book['hits']],1906,1942,1996,2048,3216,4034,4261]))
for dst,offset in [(single,0),(full,12692)]:
 z=rd(dst/'preview.json');path=R/z['video'];assert z['sha256']==sha(path)
 cap=cv2.VideoCapture(str(path));assert int(cap.get(7))==4268+offset
 assert all((R/x['image']).exists()and x['end']>x['t']for x in z['items'])
 assert all(abs(x['end']-y['t'])<1e-5 for x,y in zip(z['items'],z['items'][1:]))
 shots=[frame(cap,t+offset)for t in points];clips[offset]=shots
 if offset:
  for t in [22,3820,4512,7200,10590,12450,12681]:frame(cap,t)
 cap.release()
 note=dict(review=z['sha256'],sampleFrames=[n+offset for n in points],shots=len(z['items']),duration=z['duration'],source=a['sha'],sound=book['hits'])
 wr(dst/'_internal/spotcheck.json',note);print('checked',path.name,len(z['items']),z['duration'])
ds=[float(cv2.absdiff(a,b).mean())for a,b in zip(clips[0],clips[12692])]
# The 22-frame dissolve with the preceding lake is present only in the full cut.
cap=cv2.VideoCapture(str(R/rd(direc/'full_before.json')['video']))
for k,t in enumerate(points):
 if t<22:
  old=frame(cap,12692+t)
  assert cv2.absdiff(old,clips[12692][k]).mean()<4
 else:assert ds[k]<6, (t,ds[k])
cap.release()
assert max(d for t,d in zip(points,ds) if book['start']<=t<book['end'])<2
wr(full/'_internal/reelcheck.json',dict(diff=ds,frames=points,master=rd(full/'preview.json')['sha256'],single=rd(single/'preview.json')['sha256']))
print('verified',len(points),'max diff outside entry dissolve',max(ds[1:]))
pairs=[]
for j,t in enumerate(points):
 p=direc/f'finalscreen{j}.jpg';cv2.imencode('.jpg',clips[12692][j])[1].tofile(str(p));pairs.append((str(round((12692+t)/24,2)),p))
grid('finalscreen',pairs,5,200,113)
