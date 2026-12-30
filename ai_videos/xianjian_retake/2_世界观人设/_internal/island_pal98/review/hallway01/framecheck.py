from pathlib import Path
import sys,os,json,hashlib
import cv2,numpy as np
cv2.setNumThreads(1)
d=Path(__file__).resolve().parent;key='shuiyue' if d.name=='hallway01' else 'shuiyue_after'
kit=json.loads((d.parents[1]/'kits'/(key+'_hallway.json')).read_bytes())
r=[]
for v in kit['footage']:
 a=json.loads(Path(v['alignment']['path']).read_bytes())
 src=Path(a['source']['path'])
 c=cv2.VideoCapture(str(src.resolve()),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
 if not c.isOpened():raise ValueError(src)
 f=a['matches'][0]['frame'];c.set(cv2.CAP_PROP_POS_FRAMES,f)
 ok,frame=c.read();assert ok
 still=cv2.imdecode(np.fromfile(v['path'],np.uint8),cv2.IMREAD_COLOR)
 e=cv2.absdiff(frame,still)
 r.append(dict(source=src.as_posix(),sha=a['source']['sha256'],seek=f,next=c.get(cv2.CAP_PROP_POS_FRAMES),frames=c.get(cv2.CAP_PROP_FRAME_COUNT),fps=c.get(cv2.CAP_PROP_FPS),width=frame.shape[1],height=frame.shape[0],mean_abs_error=float(e.mean()),max_error=int(e.max()),sample=v['path']))
 c.release()
print(key,[(record['seek'],record['next'],record['mean_abs_error']) for record in r])
(d/'framecheck.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf-8')
