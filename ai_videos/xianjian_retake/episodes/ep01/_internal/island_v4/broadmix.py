from broadtimeline import *
def sound_mix():
 srclist=[];fxev=[]
 music=np.zeros((total*B,2),'f');fx=np.zeros_like(music);vo=np.zeros_like(music)
 def use(src,a,off,d,lv,l=.04,r=.12,buf=fx):
  v=wav(str(src))[span(off):span(off+d)]
  assert len(v)>span(d)-9600,(src,off,d,len(v))
  u=buf[span(a):span(a)+len(v)]
  u+=edge(v,l,r)[:len(u)]*gain(v,lv)
  srclist.append([rel(src),a,off,d,lv,l,r])
 def s(k,t,level,pan=0):
  q=original_fx(k)
  v=edge(q,.003,.036)*gain(q,level)*np.array([1-max(pan,0),1+min(pan,0)],dtype='f')
  fx[span(t):span(t)+len(v)]+=v
  fxev.append(dict(sound=k,at=t,dur=len(v)/sr,db=level,pan=pan))
 use(score(70,'A'),0,20.88,27.65,-27.6,.26,4.,music)
 use(score(37,'A'),34.84,19.54,14.14,-23.4,.94,2.36,music)
 use(score(37,'B'),50.38,.04,27.96,-23.6,2.43,2.41,music)
 use(score(77,'A'),76.72,3.35,10.28,-25.5,2.42,1.5,music)
 applycurve(music,[(0,0),(19.4,0),(23.2,-3.5),(27,-2.5),(35,0),(38,0),(39,-2.7),(41.6,-2.7),(42.5,0),(53.8,0),(55.2,-3.1),(59.3,-3.1),(60,0),(66.46,0),(67,-2.28),(70.3,-2.28),(70.74,0)])
 beach=cam('31_g2');path=cam('31_st5');foot=getsource('ep1_s32_g1');gust=getsource('ep1_s33_g1')
 head=wav(str(T/'head/direct.wav'))[K*B:K*B+span(5.437)]
 vo[:len(head)]=edge(head,.075,.096)*gain(head,-16.1)
 use(cam('31_st2'),.04,.13,4.82,-27,.08,.65)
 use(cam('31_g1'),4.61,4.51,2.48,-30.7,.58,.62)
 use(path,6.43,.87,3.58,-31,.52,.67)
 use(foot,9.71,2.21,2.61,-35.4,.55,.72)
 use(path,11.87,0,2.38,-28,.78,.49)
 use(beach,13.34,6.01,3.77,-25,.16,.26)
 use(foot,16.82,0,5.41,-25.1,.19,.46)
 use(path,20.51,.07,4.2,-30,.51,.44)
 use(foot,23.11,1.49,3.22,-31.4,.55,.42)
 use(gust,25.18,.10,2.51,-27.5,.51,.79)
 use(path,27.07,1.97,2.42,-36,.17,.61)
 use(path,29.13,.06,3.97,-36.5,.57,.64)
 use(path,31.86,1.08,3.33,-35,.69,.48)
 use(foot,31.71,2.30,1.45,-31,.21,.37)
 use(foot,34.35,5.04,.89,-23.7,.077,.12)
 # Original PAL sound 219 leads its 15 contact by .84s. Keep the same rhythm.
 s(219,20+400/24-.84,-17.4,.24)
 s(15,20+400/24,-16.2,-.06)
 use(foot,36.77,.07,1.28,-22.2,.034,.14)
 use(path,37.59,.42,3.8,-32.1,.33,.57)
 s(219,20+530/24,-18.25,.33)
 s(1,20+546/24,-17.9,-.24)
 use(foot,43.21,.24,1.35,-24.3,.062,.17)
 s(37,20+597/24,-17.6,-.21)
 s(1,20+601/24,-18.85,-.16)
 s(91,20+606/24,-17.7,.18)
 s(186,20+610/24,-21.4,.32)
 use(path,45.73,.34,4.22,-27.5,.34,.75)
 use(gust,49.02,.11,2.30,-25.6,.47,.4)
 use(path,51.44,.4,2.39,-30.1,.46,.41)
 use(gust,53.11,1.92,3.50,-24.7,.84,.68)
 s(258,54.22,-17.7,.30)
 use(cam('31_g1'),56.05,.33,3.24,-23.9,.58,.6)
 s(101,58.87,-16.6,.08)
 use(gust,58.96,2.82,2.35,-21.3,.15,.59)
 s(92,50+238/24,-18.4,-.12)
 use(foot,60.41,.71,1.23,-23,.08,.17)
 s(258,61.92,-18.4,.18)
 use(foot,63.28,.03,.6,-21.1,.035,.16)
 s(15,50+354/24,-16.95)
 s(1,50+383/24,-18.3,-.19)
 use(path,66.53,.3,3.75,-31,.57,.74)
 s(1,50+481/24,-19.7,-.09)
 s(91,50+485/24,-16.4,.21)
 s(1,50+526/24,-19.1,.23)
 s(37,50+569/24,-18.5,-.24)
 s(1,50+573/24,-19.65,-.17)
 s(92,50+578/24,-16.6,.15)
 s(186,50+582/24,-20.6,.27)
 use(path,75.51,.05,4.37,-27.9,.56,.58)
 use(gust,78.56,.02,2.27,-28.5,.56,.6)
 use(gust,80.12,19.78,3.17,-25.6,.28,.46)
 use(getsource('ep1_s34_g1'),83.28,.03,3.58,-28.2,.36,.67)
 adrfile=DUB/'aligned.json'
 if adrfile.exists():
  grouped=rd(adrfile);assert len(grouped)==len(vwords)
  for k,((a,b),data) in enumerate(zip(vt,grouped)):
   assert data['text']==vwords[k]
   voicefile=R/data['path'];assert sha(voicefile)==data['sha']
   v=portion(wav(str(voicefile)),data['start'],data['stop'])
   if data["label"].startswith("回忆"):
    from scipy.signal import butter,sosfilt
    dry=sosfilt(butter(2,[145,5000],fs=sr,btype="bandpass",output="sos"),edge(v,.016,.06),axis=0).astype("f")
    v=np.pad(dry,[(0,span(.142)),(0,0)])
    for lag,amp in [(.063,.16),(.098,.103),(.135,.09)]:
     v[span(lag):span(lag)+len(dry)]+=amp*dry[:,::-1]
   if len(v)>span(b-a-.04):
    rate=len(v)/span(b-a-.04);assert rate<1.21
    v=speedmap(v,rate)
   start=span(a)+min(span(.11),max(0,(span(b-a)-len(v))//2))
   dest=vo[start:start+len(v)]
   from scipy.ndimage import maximum_filter1d,uniform_filter1d
   inner=edge(v,.022,.062)*gain(v,-15.5 if data["label"]=="心声" else -16.4)
   peak=maximum_filter1d(np.max(abs(inner),axis=1),span(.112))
   cont=uniform_filter1d(np.minimum(1.,.49/np.maximum(1.e-5,peak)),span(.075))
   dest+=inner*cont[:,None]
   music[start-11040:start+len(v)+12840]*=1-.56*edge(np.ones((len(v)+23880,1),'f'),.24,.27)
   fx[start-7860:start+len(v)+10140]*=1-.435*edge(np.ones((len(v)+18000,1),'f'),.17,.22)
 if source=="existing":
  for channel in [music,fx]:
   applycurve(channel,[(37.05,0),(37.32,-2.56),(39.27,-2.56),(39.53,0),(52.76,0),(53.02,-1.91),(56.23,-1.91),(56.54,0)])
 writewav(O/'beds.wav',music+fx)
 assert adrfile.is_file() and len(grouped)>=6
 mix=edge(music+fx+vo,.018,.71)
 writewav(O/'mix.wav',mix)
 writewav(O/'game_ambience.wav',fx)
 writewav(O/'dialogue.wav',vo)
 save(O/'mix.json',dict(game=sha(gs/'Sounds.mkf'),source=sha(gs/'events.tsv'),cues=srclist,events=fxev,thoughts=len(vwords) if adrfile.exists()else 0,master=sha(O/'mix.wav')))
 run(['-i','picture.mp4','-i','mix.wav','-map','0:v:0','-map','1:a:0','-af',f'loudnorm=I=-17.5:TP=-1.9:LRA=10,aresample=48000,alimiter=limit=0.741:level=false:attack=5:release=77:latency=1,apad,atrim=end_sample={total*B},asetpts=N/SR/TB','-c:v','copy','-c:a','aac','-b:a','288k','-movflags','+faststart','draft.mp4'],O)
 dur(O/'draft.mp4',total)
 print('mixed',len(fxev),total)
if __name__=='__main__':sound_mix()
