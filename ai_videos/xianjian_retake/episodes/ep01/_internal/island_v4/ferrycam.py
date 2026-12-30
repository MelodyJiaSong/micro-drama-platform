from crossing import *
Y=I/'ferry';Y.mkdir(exist_ok=True)
def cam(key):
 n,k=key.split('_');paths=list((E/'scenes'/('s'+n)).glob(f'**/renders/**/ep1_s{key}_*.mp4'))
 assert len(paths)==1,(key,len(paths))
 return paths[0]
def sample(keys,name,w=182,step=1,cols=6):
 frames=[]
 for k in keys:
  p=cam(k) if isinstance(k,str)else k[1]
  cap=cv2.VideoCapture(str(p));n=int(cap.get(7));fps=cap.get(5)
  label=k if isinstance(k,str) else k[0]
  print(label,n,fps,round(n/fps,2),flush=True)
  if isinstance(k,str):times=[round(min(t+.13,n/fps-.12)*fps)for t in np.arange(0,n/fps-.04,step)]
  else:times=k[2]
  for f in times:
   cap.set(1,f);ok,z=cap.read()
   assert ok,(label,n,f)
   im=cv2.resize(z,(w,int(w*9/16)),interpolation=3)
   cv2.putText(im,f'{label} {f}',(3,17),0,.44,(0,0,0),3)
   cv2.putText(im,f'{label} {f}',(3,17),0,.44,(126,244,248),1)
   frames.append(im)
  cap.release()
 while len(frames)%cols:frames.append(np.zeros_like(frames[0]))
 cv2.imwrite(str(Y/(name+'.jpg')),np.vstack([np.hstack(frames[j:j+cols])for j in range(0,len(frames),cols)]))
if __name__=='__main__':
 sample(['27_st9','28_g1','28_g2','29_g1','29_g2','30_g1','30_g2','31_g1'],'old')

