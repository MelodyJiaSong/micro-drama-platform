from research16 import *
def scan(f,o):
 # Check the real playback stream for frozen tails, accidental black frames, repeated cuts, and missing transition frames.
 cap=cv2.VideoCapture(str(f));n=0;prev=None;boundary=[];dim=[];all_diff=[]
 while True:
  ok,v=cap.read()
  if not ok:break
  g=cv2.resize(v,(112,63),interpolation=cv2.INTER_AREA).astype('float32')
  if g.mean()<7 or g.mean()>248:dim.append(n)
  if prev is not None:all_diff.append(float(abs(g-prev).mean()))
  n+=1;prev=g
 cap.release()
 assert n==o['frames']
 d=np.array(all_diff)
 in_run=np.diff(np.r_[0,(d<.58).astype('int16'),0])
 still=[(int(s),int(e-s))for s,e in zip(np.where(in_run==1)[0],np.where(in_run==-1)[0]) if e-s>=14]
 audio=dec(f)
 def lev(t1,t2):return round(rms(audio[max(0,round(t1*48000)):min(len(audio),round(t2*48000))]),1)
 for j in o['clips'][1:]:
  a=j['at'];t=a/24
  boundary.append(dict(to=j['key'],frame=a,t=round(t,3),diff=round(all_diff[a-1],2),left=lev(t-.2,t),right=lev(t,t+.2)))
 flash=[int(i+1)for i in np.where((d[:-1]>22)&(d[1:]>22))[0]]
 sub=audio[:len(audio)//960*960].reshape(-1,960,2)
 q=np.sqrt((sub**2).mean(axis=(1,2)))
 run=np.diff(np.r_[0,(q<.0001).astype('int16'),0])
 gaps=[(float(s/50),float((e-s)/50))for s,e in zip(np.where(run==1)[0],np.where(run==-1)[0]) if e-s>9]
 print('checks',n,'dark',dim[:9],'holds',still[:12],'flash',flash[:6],'silence',gaps[:6])
 for z in boundary:
  if z['t']>=start/24 or z['diff']<.24:print(z)
 save(out/'boundaries.json',dict(movie=sha(f),cuts=boundary,frames=n,dark=dim,holds=still,single_frames=flash,silence=gaps))
 assert not dim and not gaps
if __name__=='__main__':scan(out/'all.mp4',read(out/'edit.json'))

