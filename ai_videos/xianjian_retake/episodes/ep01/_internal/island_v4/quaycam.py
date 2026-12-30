from ferrycam import *
def survey(request,out,cols=6,w=186):
 frames=[]
 for k,times in request:
  f=cam(k)
  cap=cv2.VideoCapture(str(f));n=int(cap.get(7));fps=cap.get(5)
  print(k,n,round(n/fps,2),flush=True)
  if type(times)==int:times=range(4,n-1,times)
  ids=set(times)
  for j in range(n):
   if not cap.grab()or j not in ids:continue
   ok,z=cap.retrieve();assert ok
   im=cv2.resize(z,(w,int(w*9/16)),interpolation=3)
   cv2.putText(im,f'{k} {j}',(3,14),0,.41,(0,0,0),3)
   cv2.putText(im,f'{k} {j}',(3,14),0,.41,(126,244,248),1)
   frames.append(im)
  cap.release()
 while len(frames)%cols:frames.append(np.zeros_like(frames[0]))
 cv2.imwrite(str(Y/(out+'.jpg')),np.vstack([np.hstack(frames[j:j+cols]) for j in range(0,len(frames),cols)]))
if __name__=='__main__':
 survey([(k,36)for k in ('18_g1','18_g2','18_g3','22_g1','22_g2','14_st7','15_g1','10_st1','10_g1','7_g2','27_g2')],'shoreline')

