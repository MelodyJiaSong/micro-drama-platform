from angles import *
from leafcut import L, getsource
import numpy as np
if __name__=='__main__':
 ts=[getsource('ep1_s33_g1')]+[x for n in [34,35,36,37] for x in sorted((E/f'scenes/s{n}').rglob('*.mp4'))]
 for j,x in enumerate(ts):
  cap=cv2.VideoCapture(str(x));n=int(cap.get(7));cap.release()
  if n<5:continue
  grid(x,[(int(q*n),str(j)+'_'+str(int(q*n))) for q in [.02,.16,.33,.50,.72,.91]],f'lak{j}',6,203)
  print(j,x.name,n,flush=True)
 for i,group in enumerate([range(0,7),range(7,14),range(14,len(ts))]):
  cv2.imwrite(str(AA/f'candidates{i}.jpg'),np.vstack([cv2.imread(str(AA/f'lak{j}.jpg'))for j in group]))
 save(AA/'pond.json',[rel(x)for x in ts])
 for n in [70,37,77]:
  print(n,rel(game(n)),len(wav(str(game(n))))/sr,flush=True)
 grid(L/'draft.mp4',[(j,str(j))for j in [5,79,103,130,179,193,210,233,300,359,396,410,1900,1930,1966,1998,2001,2035,2053,2065]],'last',5,240)
