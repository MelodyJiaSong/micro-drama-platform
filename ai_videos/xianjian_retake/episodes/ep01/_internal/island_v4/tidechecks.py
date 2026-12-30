from tidereel import *
from crosscheck import inspect,digest
import hashlib
def do(p,f):
 d=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map',f,'-c','copy','-f','hash','-'])
 return d.decode().strip()
def audiovisual():
 import crosscheck
 crosscheck.Q=Y
 checks=[('a',Y/'01.mp4',8319),('b',Y/'02.mp4',9578),('c',O/'draft.mp4',total)]
 for k,p,n in checks:
  inspect(k,p,n)
  z=rd(Y/f'check{k}.json');assert z['black']==([3115] if k=='a' else []) and z['peak']<-.1
  print(k,z['sha'][:12],flush=True)
  if k=='a':
   for typ in ('0:v:0','0:s:0'):assert do(p,typ)==do(m1,typ)
  if k=='b':
   d=rd(Q/'lines.json');orig=Q/'02.mp4'
   def decoded(q):
    cap=cv2.VideoCapture(str(q));h=[]
    for t in [8715,8716,8838,8846,8895,9080,9257]:
     cap.set(1,t+(317 if t>=8838 and q==p else 0));ok,b=cap.read();assert ok
     h.append(hashlib.sha256(b.tobytes()).hexdigest())
    cap.release()
    return h
   assert decoded(orig)==decoded(p)
if __name__=='__main__':audiovisual()
