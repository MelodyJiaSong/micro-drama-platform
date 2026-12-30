from pathlib import Path
import sys,cv2,numpy as np,av
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parent/'inn046'))
import inspect_inn as si
from sound import E,P,R,Q,rd,sha,save,I
si.W=B
V=P/'screen_7e86d91ddf14.mp4'
def source(s):
 return next((E/'scenes/s2').rglob('ep1_s2_'+s+'_*.mp4'))
S=source('st12')
G=R/rd(I/'angles/native/edit.json')['sources'][1][0]
if __name__=='__main__':
 seq=[]
 for n in [5,8,9,10,11,12,13,14,15]:
  f=source('st'+str(n));c=cv2.VideoCapture(str(f));size=int(c.get(7));print(n,size,c.get(5));c.release()
  seq.append((f,np.linspace(2,size-3,5).astype(int)))
 si.grid('options',seq,237,5)
 si.grid('entrance',[(G,list(range(119,166,2)))],263,4)
 with av.open(str(V)) as f:
  st=f.streams.video[0];print(st.codec_context.extradata.hex())
  print(bytes(next(p for p in f.demux(st)if p.size))[:715])
  f.seek(3390*512,stream=st);print([(p.pts//512,p.dts//512,p.is_keyframe) for p in f.demux(st)if p.pts and 3388<=p.pts//512<3430])
