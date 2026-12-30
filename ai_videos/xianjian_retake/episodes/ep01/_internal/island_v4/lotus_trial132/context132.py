from conform import *
def board(c):
 d=Z/('M020'+c)
 ev=read(d/'edit.json')
 v=d/'cut.mp4'
 cap=cv2.VideoCapture(str(v));ims=[]
 cap.set(1,856)
 delta=ev['delta']
 for j in range(856,1064+delta):
  ok,a=cap.read();assert ok
  if j in [856,876,899,900,913,930,942,953,969,977,988+delta,989+delta,1006+delta,1030+delta,1045+delta,1062+delta]:
   a=cv2.resize(a,(366,206),interpolation=cv2.INTER_AREA)
   cv2.putText(a,c+' '+str(j),(5,21),0,.55,(255,255,255),1,cv2.LINE_AA)
   ims.append(a)
 cap.release()
 assert len(ims)==16
 cv2.imwrite(str(d/'splice.jpg'),np.vstack([np.hstack(ims[k:k+4]) for k in range(0,16,4)]))
 x=pcm(v)
 act=x[900*2000:(989+delta)*2000]
 print('levels',c,round(db(act),2),round(np.max(np.abs(act)),3),flush=True)
for c in sys.argv[1]:board(c)