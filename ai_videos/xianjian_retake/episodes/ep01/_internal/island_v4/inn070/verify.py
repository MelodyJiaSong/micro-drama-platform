from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn070')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn068_cut/preview.json')
src=Path(d['video'])
master=I/'inn056/mix.wav'

def frame(p,k):
 c=cv2.VideoCapture(str(p)); c.set(1,k); ok,img=c.read();c.release();assert ok;return img
def sheet(p,ks,name,w=340,n=3):
 c=cv2.VideoCapture(str(p));arr=[]
 for k in ks:
  c.set(1,k);ok,x=c.read();assert ok,k
  y=cv2.resize(x,(w,round(w*9/16)),interpolation=cv2.INTER_AREA)
  cv2.putText(y,str(k),(6,17),0,.49,(0,245,255),1,cv2.LINE_AA);arr.append(y)
 c.release();cv2.imwrite(str(W/(name+'.jpg')),np.vstack([np.hstack(arr[i:i+n]) for i in range(0,len(arr),n)]))

from tools.scene_review import Episode,Scene
E=P.parent
F=P/'ep01_inn070_bg'
F.mkdir(exist_ok=True)
R=F/'_internal'
R.mkdir(exist_ok=True)

import shutil,copy,re
def sha(f):return hashlib.file_digest(Path(f).open('rb'),'sha256').hexdigest()
def save(f,x):f.write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
old=read(P/'ep01_inn056_inputs/audio_preview.json')['seedance']['groups']
from tools import video_review as vr
from tools.preview_handoff import check
A=F/'audio_preview.json'
U=I/'inn056';V=I/'inn067'
assert sha(A)==read(W/'link.json')['plan']
def raw(k):return (V if k.startswith('P') else U)/k/'original.mp4'

def verify_cut(p):
 with av.open(str(p)) as doc:
  audio=hashlib.sha256();outside=hashlib.sha256();ts=[];inside=hashlib.sha256()
  for z in doc.demux():
   if z.pts is None:continue
   if z.stream.type=='video':
    k=round(z.pts*z.time_base*24)
    ts.append(k)
    (outside if k<4976 or k>=5349 else inside).update(bytes(z))
   else:audio.update(bytes(z))
  assert sorted(ts)==list(range(8295))
  return dict(outside=outside.hexdigest(),original=inside.hexdigest(),audio=audio.hexdigest())
if __name__=='__main__':
 v=W/'trial.mp4';last=verify_cut(src);now=verify_cut(v)
 assert now['outside']==last['outside'] and now['original']!=last['original']
 sp.run(['ffmpeg','-v','error','-xerror','-i',str(v),'-f','null','-'],check=True)
 save(W/'verify71.json',dict(original=sha(src),trial=sha(v),prev=last,current=now))
 print('8295 frames, non-target picture identical, decode OK',flush=True)
 sheet(v,[4974,4976,5019,5070,5130,5184,5221,5222,5260,5290,5348,5349],'audit',369,3)

