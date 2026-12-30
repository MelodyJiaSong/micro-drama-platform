import av,numpy as np,cv2
def plane_changes(delta):
 b,g,r=cv2.split(delta)
 y=.2126*r+.7152*g+.0722*b
 def chroma(c):return cv2.resize(c,(190,360),interpolation=cv2.INTER_AREA)
 return [y*(219/255),chroma((b-y)*(.5*224/(255*.9278))),chroma((r-y)*(.5*224/(255*.7874)))]
def patches(path,l,r):
 with av.open(str(path))as v:
  st=v.streams.video[0]
  v.seek(int(l/(24*st.time_base)),stream=st)
  for f in v.decode(video=0):
   k=round(f.pts*st.time_base*24)
   if k<l:continue
   if k>=r:return
   assert f.format.name=='yuv420p'
   yield [np.frombuffer(pl,np.uint8).reshape(-1,pl.line_size)[:pl.height,:pl.width][:,-w:] for pl,w in zip(f.planes,[380,190,190])]
def corrected(yuv,old,new):
 diff=new[:,900:].astype('f')-old[:,900:]
 return b''.join(np.clip(np.rint(p+d),16,lim).astype('uint8').tobytes()for p,d,lim in zip(yuv,plane_changes(diff),[235,240,240]))

