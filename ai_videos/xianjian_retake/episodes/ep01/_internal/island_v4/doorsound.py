from doorcut import *
def mix():
 assert sha(H/'finished.wav') and rd(H/'release.json')['sha']==priorhash
 x=wav(str(H/'finished.wav')).copy()
 raw=wav(str(Y/'sync.wav'))
 t=span(19.81);bed=np.zeros((t,2),'f')
 cuts=[]
 choices=[]
 for k in (1,3):choices+=sorted((E/f'scenes/s1/groups/g{k}/renders').rglob('*.mp4'))
 def use(i,l,r,start,level,a,b,pan=0,rate=1):
  path=choices[i]
  v=portion(wav(str(path)),l,r).copy()
  if rate!=1:v=speedmap(v,rate)
  v=edge(v,a,b)*gain(v,level)
  ofs=span(start);end=min(t,ofs+len(v))
  v=v[:end-ofs]*np.array([1-max(pan,0),1+min(pan,0)],'f')
  bed[ofs:end]+=v
  cuts.append(dict(file=rel(path),sha=sha(path),source=l,until=r,at=start,level=level,attack=a,tail=b,pan=pan,rate=rate))
 # Footfalls, launch and ridgeline.
 use(0,.36,3.05,0,-32,.09,1.21)
 use(3,.93,2.10,.009,-18.7,.018,.12)
 use(6,1.09,5.91,1.10,-20,.098,.88)
 use(8,1.33,4.65,3.37,-27.4,.64,.42)
 use(0,1.23,3.26,5.77,-29,.46,.62)
 use(6,6.98,8.42,6.65,-24,.18,.17,.14)
 # Threat enters from behind and attacks.
 use(4,5.86,8.56,7.75,-20.35,.105,.34,.15)
 use(4,8.52,10.83,10.01,-21,.15,.22,.05)
 use(10,.045,1.93,11.48,-22,.07,.61,-.1)
 use(4,12.51,18.38,12.26,-19.18,.22,.5)
 use(0,.20,3.53,14.84,-27.23,.17,.51,-.18)
 use(10,.05,2.08,16.93,-21,.22,.59)
 use(13,.05,1.40,18.67,-20.3,.09,.5)
 # Reach the live waterfall. Keep the cave takes and their sync clang.
 # Remove the entire separate score past the waterfall, all the way to the wake-up cut.
 x[:span(31.25)]=raw[:span(31.25)]*db(-1)
 x[span(31.25):span(31.67)]=raw[span(31.25):span(31.67)]*(np.linspace(db(-1),1,span(31.67)-span(31.25),dtype='f')[:,None])
 assert np.max(abs(portion(x,19.81,31.25)-portion(raw,19.81,31.25)*db(-1)))<1e-6
 pre=span(19.08);ramp=np.linspace(0,1,t-pre,dtype='f')[:,None]
 x[:pre]=bed[:pre]
 x[pre:t]=bed[pre:t]*(1-ramp)+x[pre:t]*ramp
 assert np.max(abs(x[t:span(31.26)]-raw[t:span(31.26)]))<.45
 writewav(Z/'open.wav',x[:span(55)])
 writewav(Z/'sound.wav',x)
 save(Z/'opening.json',dict(src=sha(prior),new=sha(Z/'sound.wav'),musicIn=37.5,music=rd(H/'release.json')['inn'],edits=cuts))
if __name__=='__main__':mix()

