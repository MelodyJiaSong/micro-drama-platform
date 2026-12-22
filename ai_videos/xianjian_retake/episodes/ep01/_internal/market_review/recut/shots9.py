from inspect9 import *
tiles=[]
for n in [int(t)for t in sys.argv[1:]]:
 l=read(next((r/'ledger').glob(f'ep1_s{n}_*.json')))
 if l['status']!='stored':continue
 cap=cv2.VideoCapture(l['path']);t=int(cap.get(7));points=[round((t-2)*i/11)for i in range(12)]
 for i in range(t):
  if i in points:
   ok,x=cap.read();assert ok
   xx=cv2.resize(x,(226,127),interpolation=cv2.INTER_AREA);xx=np.pad(xx,((0,18),(0,1),(0,0)));cv2.putText(xx,f'S{n} #{i}',(4,142),0,.43,(244,229,206),1,cv2.LINE_AA);tiles.append(xx)
  else:cap.grab()
 cap.release()
if tiles:cv2.imwrite(str(r/'new.jpg'),np.vstack([np.hstack(tiles[i:i+6])for i in range(0,len(tiles),6)]))
