from canopyreview import *
shots=[];proof=[]
for mov,zero in [('sequence',0),('fight',72)]:
 v=cv2.VideoCapture(str(W/(mov+'.mp4')),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
 def down(q):return cv2.resize(q,(320,180),interpolation=cv2.INTER_AREA)
 v.set(cv2.CAP_PROP_POS_FRAMES,(123-zero)*24-1)
 ok,frm=v.read();assert ok
 if not zero:shots.append(down(frm))
 for row in closing():
  l=round((row['end']-row['t'])*24)
  expected=down(cv2.imread(str(R/row['image'])))
  scores=[]
  for j in range(l):
   ok,frm=v.read();assert ok
   if j in (0,l//2,l-1):
    q=down(frm)
    if j==l//2 and not zero:shots.append(q)
    scores.append(float(cv2.absdiff(expected,q).mean()))
  print(mov,row['title'],round(max(scores),3),flush=True)
  assert max(scores)<6 and row['referenceUse']=='review-only'
  proof.append(dict(t=row['t'],file=mov,image=row['image'],mae=scores))
 assert not v.read()[0]
 v.release()
cv2.imwrite(str(W/'after.jpg'),np.vstack([np.hstack(shots[i:i+3]) for i in range(0,len(shots),3)]))
wr(W/'board_check.json',proof)
