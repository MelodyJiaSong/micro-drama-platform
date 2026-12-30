from splice import *
import hashlib
def packets(path):
 h=hashlib.sha256()
 n=0;frames={}
 with av.open(str(path))as f:
  assert f.streams.audio[0].duration==16638000 and f.streams.video[0].frames==8319
  for p in f.demux():
   if p.dts is None:continue
   if p.stream.type=='audio':
    h.update(str((p.pts,p.dts,p.duration)).encode());h.update(bytes(p));n+=1
   else:
    frames[p.pts//512]=(p.pts,p.duration,hashlib.sha256(bytes(p)).digest())
 return h.hexdigest(),n,frames
def review():
 a,n,v=packets(V);b,m,z=packets(out)
 assert n==m and a==b and len(z)==8319
 diff=[k for k in sorted(v)if v[k]!=z[k]]
 assert diff==list(range(FIRST,LAST))
 pics=[];allshots=[]
 with av.open(str(out))as f:
  st=f.streams.video[0];st.thread_type='AUTO'
  for j,p in enumerate(f.decode(video=0)):
   assert p.pts==j*512
   if j in [3383,3389,3390,3395,3402,3410,3420,3426,3427,3444]:
    allshots.append(cv2.resize(p.to_ndarray(format='bgr24'),(328,184),interpolation=3))
   if FIRST<=j<LAST:
    img=p.to_ndarray(format='bgr24')
    pics.append(cv2.resize(img[185:444,610:990],(172,117),interpolation=3))
    if j==3408:cv2.imwrite(str(B/'mid.jpg'),cv2.resize(img,(640,360),interpolation=3),[cv2.IMWRITE_JPEG_QUALITY,91])
 assert j==8318 and len(pics)==37
 cv2.imwrite(str(B/'joined.jpg'),np.vstack([np.hstack(allshots[:5]),np.hstack(allshots[5:])]))
 d=np.mean(np.abs(np.diff(np.array(pics).astype('f'),axis=0)),axis=(1,2,3))
 print(a,n,len(diff),j+1,d.min(),d.max(),flush=True)
 assert d.min()>0
 while len(pics)%8:pics.append(np.zeros_like(pics[0]))
 cv2.imwrite(str(B/'final_faces.jpg'),np.vstack([np.hstack(pics[k:k+8]) for k in range(0,40,8)]))
 save(B/'verified.json',dict(before=sha(V),sha=sha(out),frames=j+1,changed=diff,audioPackets=n,audioPacketHash=a,faceDiff=d.tolist()))
if __name__=='__main__':review()
