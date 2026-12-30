from edit import *
import numpy as np, re
import soundfile as sf
hz=48000
prev=i/'lotus_take128/cutB'
before=i/'lotus_trial132/M020C/mix.wav'
studio=i/'lotus_take115/edit35/native.wav'
def pcm(f):
 return np.frombuffer(ff('-i',f,'-vn','-ar',hz,'-ac',2,'-f','f32le','-'),dtype='<f4').reshape(-1,2)
def wav(f):
 x,r=sf.read(f,dtype='float32');assert r==hz and x.shape[1]==2;return x
def fade(x,a,b):
 for n,t in [(a,x),(b,x[::-1])]:
  k=min(len(x),round(hz*n))
  if k:t[:k]*=np.sin(np.linspace(0,np.pi/2,k,dtype='f'))[:,None]
 return x
def db(x):return round(float(10*np.log10(1.e-12+np.mean(x*x))),2)
def loud(f):
 res=sp.run(['ffmpeg','-hide_banner','-nostdin','-i',str(f),'-vn','-af','ebur128=peak=true','-f','null','-'],check=True,capture_output=True).stderr.decode(errors='replace').split('Summary:')[-1]
 return dict(zip(['LUFS','LRA','peak'],[float(re.search(s+r':\s+([-\d.]+)',res)[1]) for s in ['I','LRA','Peak']]))
def env(x,a,b,knots=None,values=None):
 st=knots or (a-.28,a,b,b+.44);gain=values or (1,.49,.49,1)
 A=max(0,round(st[0]*hz));B=min(len(x),round(st[-1]*hz))
 x[A:B]*=np.interp(np.arange(A,B)/hz,st,gain)[:,None]
def impact(x,a,b):
 env(x,a,b,(a,a+.52,a+.97,a+2.41,b,b+.9),(1,.94,.41,.42,.71,1))
cue=[q for q in read(prev/'audio.json')['sources']if isinstance(q['src'],dict)]
stems=[]
for e1 in cue:
 st=e1['src'];assert sha(st['src'])==st['sha']
 stems.append(pcm(st['src'])[round(st['offset']*hz):])
def score(x,j,start,end):
 a=round(start*hz);n=round((end-start)*hz)
 amp=10**(cue[j]['adjust']/20);up,down=[(3.4,4.5),(4.45,5.1),(5,3.48)][j]
 y=fade(stems[j][:n].copy()*amp,up,down)
 assert len(y)==n
 x[a:a+n]+=y
# Recover location sound and recorded voices by subtracting the exact known music buses.
ss={int(z['k'][1:]):z['frame']/24 for z in read(prev/'slots.json')}
original=wav(before)
first=wav(prev/'mix.wav')
original_score=np.zeros_like(first)
for j,s in enumerate(cue):score(original_score,j,s['start'],s['start']+s['length'])
for a,b in [(18.42,20.1),(21.61,23.62),(ss[17],ss[19]),(ss[20]+1.7,ss[21]),(ss[24]-.18,ss[26]),(ss[30]+1.1,ss[32]),(ss[44]+1.63,ss[45]),(ss[57],ss[61]),(ss[78]-.12,ss[79]+.25)]:env(original_score,a,b)
impact(original_score,ss[64],ss[69])
fade(original_score,.053,.64)
prior=wav(w/'B/mix.wav')
assert np.array_equal(prior[:1356*2000],original[:1356*2000])
assert np.array_equal(prior[1402*2000:],original[1777*2000:])
basis=original-original_score[40*2000:]
dry=np.concatenate([basis[:1380*2000],basis[1755*2000:]])
assert len(dry)==3795*2000
native=wav(studio)
del basis,first,original_score
slots=[];effects=[]
def sound(first,last,frame,kind='134B',gain=0):
 start=loc(first);end=loc(last)+dur(last)
 slots.append([start,end,frame,kind,gain,first,last])
sound(1,6,0)
sound(7,8,400)
sound(9,10,489)
sound(12,13,591)
sound(14,14,736,'115')
sound(15,15,52,'boot')
sound(16,17,773)
sound(18,19,882)
sound(21,21,1062)
sound(22,24,1164-dur(22)+7)
# Original strike in the old production track, aligned to the contiguous falling stone pictures.
sound(25,26,1282,'115')
sound(28,28,1419)
sound(27,27,1385)
sound(30,30,1543)
sound(31,31,1587)
sound(32,32,1634)
sound(34,35,2238,'115')
# Start the line on the revealed statue, continuing right over the hammer lowering.
split=loc(36)-4
slots.append([loc(37),split,1829,'134B',0,37,37])
slots.append([split,loc(38),1922,'134B',0,36,36])
sound(38,38,1994)
sound(40,40,0,'M046',-5.4)
sound(44,44,2907,'115')
sound(45,45,2955,'115')
sound(46,46,2980,'115')
sound(47,47,2418)
sound(48,48,2445)
sound(49,49,2496)
sound(50,51,2554)
sound(53,55,2705)
sound(56,56,2892)
sound(57,57,2930)
sound(59,63,3092)
slots.append([loc(64),loc(65)-4,3375,'134B',0,64,64])
slots.append([loc(65)-4,loc(67),3419,'134B',0,65,65])
sound(67,67,3534)
sound(68,70,3623)

direct=np.zeros((total*2000,2),dtype='f')
inputs={'134B':dry,'115':native,'boot':pcm(R[15]['source']),'M046':pcm(R[40]['source'])}
k=0
for a,b,frame,kind,gain,m,n in slots:
 assert a==k and b>a,(k,m,n)
 x=inputs[kind][frame*2000:(frame+b-a)*2000].copy()
 if kind=='boot':gain=min(5,-29-db(x))
 x*=10**(gain/20)
 fade(x,.016 if a else 0,.022 if b<total else 0)
 direct[a*2000:b*2000]=x
 effects.append(dict(source=kind,sourceFrames=[frame,frame+b-a],timeline=[a,b],first=m,last=n,db=db(x),gain=gain))
 k=b
assert k==total
tails=[]
for endShot,following,kind,b,dbgain in [(15,16,'boot',94,-4),(26,28,'115',1376,-2.4),(31,32,'134B',1632,-2)]:
 a=next(t['sourceFrames'][1]for t in effects if t['last']==endShot)
 assert b>a
 st=loc(following)*2000
 span=round(.022*hz)
 x=inputs[kind][a*2000-span:b*2000].copy()
 fade(x,.022,min(.54,(len(x)/hz)*.89))
 direct[st-span:st-span+len(x)]+=x*10**(dbgain/20)
 tails.append(dict(source=kind,sourceFrames=[a,b],start=loc(following),overlapSamples=span,gain=dbgain,following=following))
# Brief location footfall on the restored step up. Source: previous first landing on this same stage.
x=fade(dry[591*2000:612*2000].copy(),.03,.26)
st=(loc(60)+11)*2000
direct[st:st+len(x)]+=x*10**(-4/20)
tails.append(dict(source='134B',sourceFrames=[591,612],start=loc(60)+11,overlapSamples=0,gain=-4,following=60))
# L-cut: retain the rock fall over the shoulder reaction. The following speech is untouched.
x=fade(dry[(2496+dur(49))*2000:2532*2000].copy(),.035,.32)
off=loc(50)*2000
direct[off:off+len(x)]+=x*10**(-2.4/20)
# Carry the existing falling debris to bridge the image cut, ending before the next view.
# Use the uninterrupted master cues, moving only their transitions and voice ducks.
music=np.zeros_like(direct)
def start(n):return loc(n)/24
t=start(28);c=start(61)
ds=[(0,t+2.20),(t-2.15,c+3.80),(c-1.3,total/24)]
# The opening was shortened by 40 frames in 132. Reuse the score in exact phase.
lead=np.zeros((round((ds[0][1]+40/24)*hz),2),'f')
score(lead,0,.32,ds[0][1]+40/24)
music[:len(lead)-80000]=lead[80000:]
for j in [1,2]:score(music,j,*ds[j])
ducks=[(start(7)-.1,start(7)+2.0),(start(10)-.31,start(12)+.05),
 (start(16),start(18)),(start(19)+1.15,start(21)),(start(23)-.65,start(25)),
 (start(36)-.8,start(38)),(start(51),start(53)),(start(68)-.12,start(69)+.25)]
for a,b in ducks:env(music,a,b)
impact(music,start(55),start(59))
fade(music,0,.64)
track=direct+music
# Preserve all material preceding the first changed picture, including the existing opening fade.
assert np.max(abs(prior[:364*2000]-track[:364*2000]))<.00008
track[:364*2000]=prior[:364*2000]
assert np.isfinite(track).all() and len(track)==total*2000
# Every dialogue is inside one continuous production sound region. No ASR rerun.
anchors=[(7,400,445),(10,523,568),(19,900,989),(23,1156,1262),(36,1931,1988),(51,2577,2663),(69,3685,3735)]
for n,a,b in anchors:
 seg=next(s for s in effects if s['first']<=n<=s['last']and s['source']=='134B')
 assert seg['sourceFrames'][0]<=a and seg['sourceFrames'][1]>=b,(n,seg)
 assert (seg['timeline'][0]+a-seg['sourceFrames'][0]-loc(n))=={23:-15,36:5}.get(n,0)
delta=[round(float(np.max(np.abs(track[a*2000-1]-track[a*2000]))),7)for a,*_ in slots[1:]]
sf.write(u/'mix.wav',track,hz,subtype='FLOAT')
report=dict(sourceSHA={str(src):sha(src)for src in (before,prev/'mix.wav',studio,w/'B/mix.wav',R[15]['source'],R[40]['source'])},
 stages=effects,tails=tails,oldScore=cue,scoreTransitions=ds,ducks=ducks,fxFall=dict(clip=[2496+dur(49),2532],start=loc(50),gain=-2.4),peakDeltaAtSplice=max(delta),dialogue=anchors,newASR=False,referenceUse='preview-only',sha256=sha(u/'mix.wav'),duration=total/24,samples=len(track),timeline=sha(u/'timeline.json'),levels=loud(u/'mix.wav'))
write(u/'sound.json',report)
print('splices',len(slots),max(delta),'loudness',report['levels'],'vocal intervals',len(anchors))
print([(s['first'],s['db'])for s in effects])
