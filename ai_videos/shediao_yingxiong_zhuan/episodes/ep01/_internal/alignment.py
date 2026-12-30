import json,cv2,subprocess,hashlib
from pathlib import Path
I=Path(__file__).resolve().parent;tl=json.loads((I/'timeline.json').read_text('utf8'))
a=[];f=I.parent/'previews/film_v1'
whole=cv2.VideoCapture(str(f/'white.mp4'))
for r in tl:
 n=r['n'];p=I/'clips'/('%03d.mp4'%n);v=cv2.VideoCapture(str(p));count=0;seen=set()
 while True:
  ok,x=v.read()
  if not ok:break
  y=whole.read()[1]
  assert cv2.norm(x,y,cv2.NORM_INF)==0,n
  seen.add(hashlib.sha256(x[::12,::12].tobytes()).hexdigest());count+=1
 v.release()
 assert count==r['duration']*24 and len(seen)>1
 a.append([n,count,len(seen)])
assert not whole.read()[0]
print(len(a),sum(x[1] for x in a),min(x[2] for x in a))
(I/'white-clips-check.json').write_text(json.dumps(a),'utf8')