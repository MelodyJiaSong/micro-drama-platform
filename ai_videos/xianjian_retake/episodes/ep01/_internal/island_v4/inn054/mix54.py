from pathlib import Path
import json,cv2,numpy as np,hashlib,av,soundfile as sf,subprocess as sp
W=Path('ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/inn054')
W.mkdir(exist_ok=True)
I=W.parent
P=I.parents[1]/'previews'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
d=read(P/'ep01_inn053_cut/preview.json')
src=Path(d['video'])
master=I/'inn046/mix.wav'

from scipy import signal,ndimage
rate=48000
def ix(t):return round(rate*t)
def span(t,u):return slice(ix(t),ix(u))
def load(p,s):return sf.read(p,start=s.start,stop=s.stop,dtype='float32',always_2d=True)[0]
def fade(x,d=.03):
 a=np.ones((len(x),1),'f');a[:ix(d),0]=np.linspace(0,1,ix(d));a[-ix(d):]=a[:ix(d)][::-1].copy()
 return a
mix=sf.read(master,dtype='float32')[0]
bed=I/'ferry/01beds.wav'
s=span(5000/24,5000/24+5)
dry=mix[s]-load(bed,s)
def clean(x):
 pars=dict(nperseg=1920,noverlap=1920-120,fs=rate)
 f,t,z=signal.stft(x,**pars)
 # Soft harmonic mask for the two impacts. No change outside their attack and decay.
 mag=abs(z)
 sustained=ndimage.median_filter(mag,size=(1,23))
 attack=ndimage.median_filter(mag,size=(11,1))
 weight=sustained**2/(sustained**2+4*attack**2+1.e-13)
 for a,b,c,d in [(1.27,1.303,1.495,1.57),(2.256,2.294,2.414,2.49)]:
  env=np.interp(t,[a,b,c,d],[0,1,1,0])
  low=np.interp(f,[0,110,180,450,1800,3300],[.09,.17,.75,1,1,.89])
  floor=.08 if a<2 else .17
  direct=np.interp(t,[a,b,c,d],[1,.51 if a<2 else .87,.61 if a<2 else .88,1])
  z*=1-env+env*direct*(floor+(1-floor)*weight)*low[:,None]
 return signal.istft(z,**pars)[1][:len(x)]
fixed=np.stack([clean(x) for x in dry.T],axis=1)
for start,low,end in [(1.392,.018,1.527),(2.281,.32,2.366)]:
 u=np.arange(len(fixed))/rate
 hf=signal.sosfiltfilt(signal.butter(3,1750,fs=rate,btype='highpass',output='sos'),fixed,axis=0)
 env=np.interp(u,[start-.013,start+.004,end-.045,end+.016],[0,1,1,0])[:,None]
 fixed-=(hf if start<2 else .83*hf)*env*(1-low)
mix[s]+=fixed-dry
sf.write(W/'fixed.wav',fixed,rate)
take=next((P.parent/'scenes/s4/shots/st17/renders').rglob('*049b631c.mp4'))
a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(take),'-af','highpass=f=56','-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
s=span(271.79,274.00)
x=load(bed,s)
def level(y):
 m=y[:len(y)//1200*1200].reshape(-1,2400)
 return np.percentile(10*np.log10(np.mean(m*m,1)+1e-11),89)
g=10**((-15.75-level(a[span(.29,2.395)]))/20)
for t,u,r in [(271.831,.252,.966),(272.533,1.127,2.453)]:
 q=a[span(u,r)];k=ix(t-271.79)
 x[k:k+len(q)]+=q*fade(q,.041)*g
mix[s]+=(x-mix[s])*fade(x,.024)
sf.write(W/'review68.wav',mix[s]-load(bed,s),rate)
s=span(275.579,279.14)
prev=I/'rim/finish/restored.wav'
meta=read(I/'rim/finish/voices.json')[-2]
assert meta['line']==69 and meta['ref']==read(I/'rim/finish/voices.json')[0]['ref']
assert hashlib.sha256(Path(meta['source']).read_bytes()).hexdigest()==meta['file']
x=load(prev,s)
mix[s]+=(x-mix[s])*fade(x,.018)
sf.write(W/'review69.wav',mix[s]-load(bed,s),rate)
for r in [(271.86,273.81),(275.62,279.1),(268.20,270),(282.09,284.3)]:
 s=span(*r);print(r,level(mix[s]-load(bed,s)))
a=ix(141.35);b=ix(141.55)
f=np.linspace(0,np.pi/2,b-a)[:,None]
mix[a:b]=mix[a:b]*np.cos(f)+mix[a+rate:b+rate]*np.sin(f)
out=np.concatenate((mix[:b],mix[b+rate:]))
assert out.shape==(8295*2000,2)
sf.write(W/'mix.wav',out,rate,subtype='FLOAT')
(W/'audio.json').write_text(json.dumps(dict(parent=str(master),blue=str(take),green=meta,cut=[141.35,142.55],overlap=.2),ensure_ascii=False,indent=2),encoding='utf8')

