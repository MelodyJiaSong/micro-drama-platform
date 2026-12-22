from cut15 import *
final=out;out=rd/'flow16';out.mkdir(exist_ok=True)
master=final/'all.mp4';picture=final/'all_raw.mp4'
prev=read(final/'edit.json');C=prev['clips']
def scene_changes(f):
 cap=cv2.VideoCapture(str(f));v=np.empty((5680,45,80,3),dtype='uint8');i=0
 while True:
  ok,frm=cap.read()
  if not ok:break
  v[i]=cv2.resize(frm,(80,45),interpolation=cv2.INTER_AREA);i+=1
 assert i==5680;cap.release()
 diff=np.r_[0.,np.abs(np.diff(v.astype('int16'),axis=0)).mean((1,2,3))]
 pts=[z['at'] for z in C]+[5680]
 changes=[i for i in range(2,len(diff)-1)if diff[i]>14 and diff[i]>max(diff[i-1],diff[i+1])*1.6]
 print('cuts',len(changes),flush=True)
 wave=dec(master);points=sorted(set(changes+pts))
 report=[]
 for i in points[1:-1]:
  j=max(m for m,x in enumerate(C)if x['at']<=i);m=C[j];p=m['frames'][0]+i-m['at']
  k=i*2000
  sub=wave[k-10560:k+10560]
  e=np.array([rms(x) for x in sub.reshape(22,960,2)])
  rms1,rms2=round(rms(sub[:10560]),1),round(rms(sub[10560:]),1)
  z=dict(frame=i,sec=round(i/24,2),clip=j,key=m['key'],source=p,change=round(diff[i],1),l=rms1,r=rms2,quiet=round(e.min(),1))
  report.append(z)
  print('%d %s %d:%d %g [%g %g] %d'%(i,m['key'][4:],j,p,z['change'],rms1,rms2,z['quiet']),flush=True)
 save(out/'review.json',report);np.save(out/'diff',diff)
 picks=[z for z in report if z['change']>10 or abs(z['l']-z['r'])>13 or z['quiet']<-57]
 for k in range(0,len(picks),10):
  seq=[(z['frame']+p,str(z['clip'])+' / '+str(z['frame'])+' / '+str(p))for z in picks[k:k+10]for p in [-12,-2,0,9]]
  sheet('join16_'+str(k),take(master,[i for i,t in seq]),seq,4,225)
if __name__=='__main__':scene_changes(master)
