import cv2, time, hashlib, datetime, json, math,sys,csv
from pathlib import Path
import numpy as np
cv2.setNumThreads(1)
base=Path(__file__).resolve().parent;m=base.parents[1];c=m.parents[1]
cues={'a611':[0,16,38,50,66,79,93,112,120,133,158,173],'a615':[0,38,70,85,86,104,130,143,158,169,193,215],'a616':[0,27,48,64,75,92,106,121,136,154,175,197],'a619':[0,22,43,62,80,106,125,141,164,180,194,212],'a621':[0,16,31,43,58,66,78,90,102,117,133,143],'a622':[0,18,44,64,72,80,99,112,146,177,194,221],'a624':[0,14,31,46,58,65,78,98,112,126,142,164]}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,x):
 (base/(name+'.jpg')).write_bytes(cv2.imencode('.jpg',x,[1,94])[1])
def read(f):
 return cv2.imdecode(np.frombuffer(f.read_bytes(),dtype='uint8'),1)
def scale(x,w):
 return cv2.resize(x,(w,round(w*x.shape[0]/x.shape[1])),interpolation=cv2.INTER_AREA)
def tile(x,label):
 z=np.zeros((196,320,3),dtype=np.uint8)
 z[:180]=cv2.resize(x,(320,180),interpolation=cv2.INTER_AREA)
 cv2.putText(z,label,(3,193),0,.44,(235,247,255),1,cv2.LINE_AA)
 return z
def arrange(tiles,cols=4):
 return np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0,len(tiles),cols)])
for a,frames in cues.items():
 doc=c/'actions'/a; f=doc/'ref'; u=f/'unity'/'v006'; t=m/'takes'/'v006'/a
 hashes={str(p.relative_to(c).as_posix()):sha(p) for p in [doc/(a+'.md'),*sorted(f.glob('*.png')),*sorted(u.glob('*.*')),*[t/(x+'.csv') for x in ['pose','color','white','screen','contact','swords']]]}
 assert len({sha(t/(x+'.csv')) for x in ['pose','color','white']})==1
 arr=np.genfromtxt(t/'pose.csv',delimiter=',',names=True)
 def vec(s):
  return np.column_stack([arr[s+i] for i in 'XYZ'])
 def length(v):
  return np.linalg.norm(v,axis=1)
 def extreme(x):
  lo,hi=x.argmin(),x.argmax()
  return [round(float(x[lo]),4),int(lo),round(float(x[hi]),4),int(hi)]
 bones={k:extreme(length(vec(k)-vec(l))) for k,l in [('rShoulder','rElbow'),('lShoulder','lElbow'),('rElbow','rPalm'),('lElbow','lPalm'),('rHip','rKnee'),('lHip','lKnee'),('rKnee','rFoot'),('lKnee','lFoot')]}
 movement={k:extreme(length(np.diff(vec(k),axis=0))) for k in ['rFoot','lFoot','rPalm','lPalm','hip','head','look','camera','forward']}
 assert np.all(arr['blades']==0) and len(np.unique(arr['fov']))==1 and movement['camera'][2]==0 and movement['forward'][2]==0
 stats=dict(hashes=hashes,bones=bones,movement=movement,hip_d=(vec('hip')[-1]-vec('hip')[0]).round(4).tolist(),rpY=extreme(arr['rPalmY']),lpY=extreme(arr['lPalmY']),rpZ=extreme(arr['rPalmZ']),lookY=extreme(arr['lookY']),lookX=extreme(arr['lookX']),lookZ=extreme(arr['lookZ']),hipY=extreme(arr['hipY']),span=extreme(length(vec('lPalm')-vec('rPalm'))))
 for side in 'rl':
  foot=vec(side+'Foot')
  changes=np.flatnonzero(np.diff((foot[:,1]>.0795).astype(int)))
  stats[side+'step']=changes.tolist()
 for side in ['look','hip','rPalm','lPalm']:
  stats[side]={i:vec(side)[i].round(3).tolist() for i in frames}
 plain=[scale(read(p),1060) for p in sorted(f.glob('*.png'))]
 save(a+'src',np.vstack(plain))
 save(a+'chart',scale(read(u/'analysis.png'),800))
 tiles=[tile(read(u/(j+'.png')),a+' '+j) for j in ['Front','Side','Back','ThreeQuarter','Top','Master','Detail','Contact','bare','core','white','Master']]
 for v in ['color','white']:
  fp=u/(v+'.mp4')
  assert sha(fp)==sha(t/fp.name)
  cap=cv2.VideoCapture(str(fp),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
  assert cap.isOpened() and cap.get(5)==30 and cap.get(7)==len(arr)
  i=0; dims=[]; odd=0
  while True:
   ok,fr=cap.read()
   if not ok:break
   if i in frames:tiles.append(tile(fr,f'{v} U{i}'))
   if fr.shape[:2]!=(720,1280) or not np.max(fr[::10,::10]):odd+=1
   i+=1
  cap.release(); assert i==len(arr) and odd==0
  stats[v+'count']=i
 save(a,arrange(tiles)); (base/(a+'.json')).write_text(json.dumps(stats,indent=1,ensure_ascii=False),encoding='utf-8')
 print(a,{k:stats[k] for k in ('hip_d','hipY','rstep','lstep','rpY','rpZ','lookY','lookX','lookZ','span')},flush=True)
save('id',scale(read(c/'_internal'/'J43_selected'/'J43_views.png'),960))
