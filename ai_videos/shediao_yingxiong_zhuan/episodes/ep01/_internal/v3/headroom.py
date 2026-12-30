"""按摄影机空间量头部方向、脸宽和表演幅度。遮挡取同机位光学层的可见身份与深度，不能替代看画面。"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from reelsO import *
import numpy as np,cv2
cv2.setNumThreads(1)
def read(pl):
 m=scene(pl,True)
 source=alternate(pl)/'cinema/raster'
 ident=get(source/'source.json')
 assert ident['model']==m['model'] and sha(source/'motion.npz')==ident['sha256']
 x=np.load(source/'motion.npz')
 idx=x['index'];cams=x['view'][:,:3,:];lens=x['lens'][:,0]*1920.
 w=x['weights'];mat=x['matrices']
 look=V/('glassO'if pl in atelier else 'glass')/pl
 output={}
 for a,b,i,k in x['heads']:
  if k==0:continue # 服装与头部都可有形变
  id=list(idx[:,0]).index(a)
  actor=idx[id,3];assert actor==k
  R0=cams[:,:,:3]@mat[:,id,:,:3]
  origin=(cams[:,:,:3]@mat[:,id,:,3:])[:,:,0]+cams[:,:,3]
  # glabella, lip, right and left upper cheek, chin. millimeters in the actors' local head frame
  pts=np.array([[0,-117,70],[0,-118,0],[-36,-111,61],[36,-111,61],[0,-105,-50]])*.001
  pp=R0@pts.T+origin[:,:,None];depth=-pp[:,2]
  center=pp[:,:,0]
  dir=R0[:,:,1]
  angle=(center*dir).sum(1)/np.maximum(.00001,np.linalg.norm(center,axis=1)*np.linalg.norm(dir,axis=1))
  visible=depth[:,0]>.04
  eye=960.+lens[:,None]*pp[:,0]/np.maximum(.01,depth)
  v=540.-lens[:,None]*pp[:,1]/np.maximum(.01,depth)
  wid=np.linalg.norm(R0[:,:,0],axis=1)*.16*lens/np.maximum(.01,depth[:,0])
  ok=(angle>-.12)&visible&(eye[:,0]>-20)&(eye[:,0]<1940)&(v[:,0]>-20)&(v[:,0]<1100)&(wid>22)
  output[int(k)]=(ok,eye,v,wid,depth,angle,w[:,i])
 r=[]
 for c in m['cuts']:
  a=c['start']-1;b=c['end'];sid=c['sid'];q=tl[c['n']-1]
  fst=look/(sid+'.json');stamp=get(fst);assert stamp['start']==a+1 and stamp['end']==b
  def image(n):
   p=look/f'{n+1:04d}.png';assert sha(p)==stamp['frames'][n-a]
   return cv2.imdecode(np.frombuffer(p.read_bytes(),dtype='u1'),-1)
  test={n:image(n)for n in range(a+1,b,8)}
  faces={}
  for k,(mask,u,v,width,z,angle,wei)in output.items():
   if not np.any(mask[a:b]):continue
   clear=[]
   for n,img in test.items():
    if not mask[n]:continue
    hits=[]
    for j in range(5):
     x,y=int(u[n,j]/3),int(v[n,j]/3)
     hits.append(0<=x<640 and 0<=y<360 and img[y,x,3]==k and abs(img[y,x,0]/512.-z[n,j])<.055)
    if sum(hits)>=2:clear.append(n)
   if not clear:continue
   velocity=np.linalg.norm(np.diff(np.column_stack((u[a:b,0],v[a:b,0])),axis=0),axis=-1)
   idx=np.array(clear)
   faces[k]=dict(width=int(np.median(width[idx])),first=int(idx[0]+1),last=int(idx[-1]+1),maximum=int(np.max(width[idx])),front=int(np.median(angle[idx])*100),seen=round(len(clear)/len(test),3),velocity=round(float(np.median(velocity)),2),peak=round(float(np.quantile(velocity,.95)),2),expressions=[round(float(x),3) for x in np.ptp(wei[a:b],axis=0)])
  r.append(dict(sid=sid,n=c['n'],pl=pl,frames=b-a,faces=faces,source=m['model'],geometry=ident['sha256']))
 return r
if __name__=='__main__':
 target=V/'qc/framing'
 shots=[]
 for pl in sys.argv[1:]or list(get(V/'places.json')):
  data=read(pl)
  dump(target/(pl+'.json'),data);shots+=data
  print(pl,len(data),len([x for x in data if any(a['width']>200 for a in x['faces'].values())]),flush=True)
 if len(shots)==len(tl):
  shots.sort(key=lambda r:r['n'])
  assert all(x['sid']==y['sid']for x,y in zip(shots,tl))
  dump(target/'all.json',shots)
