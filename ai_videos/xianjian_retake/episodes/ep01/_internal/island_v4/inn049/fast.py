from check import *
cv2.setNumThreads(1)
a=av.open(str(P));a.streams.video[0].thread_type='AUTO';prev=None;stat=[];ls=[]
for k,f in enumerate(a.decode(video=0)):
 p=f.planes[0]
 small=np.frombuffer(p,dtype=np.uint8).reshape(-1,p.line_size)[:720:6,:1280:6].copy()
 if prev is not None:stat.append(float(cv2.absdiff(prev,small).mean()))
 prev=small
 if (k<4450 and k%60==20)or(k>=4450 and k%24==8):ls.append((k,f.reformat(320,180,format='bgr24').to_ndarray()))
for i in range(0,len(ls),24):sheet(f'quick{i//24}',ls[i:i+24])
for start,end in [(4430,5375),(5375,6824),(6824,8319)]:
 print([(k,round(stat[k-1]))for k in range(start,end) if stat[k-1]>13])
np.save(Z/'lum.npy',stat)
