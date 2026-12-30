from core import *
import numpy as np,soundfile as sf
from scipy.ndimage import maximum_filter1d
sr=48000
def idx(t):return round(sr*t)
def audio(p,channels):
 a=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-f','f32le','-ac',str(channels),'-ar',str(sr),'-'])
 return np.frombuffer(a,'<f4').reshape(-1,channels).copy()
def rms(x):return 10*np.log10((x*x).mean()+1e-12)
def gain(db):return 10**(db/20)
def trim(w,lo,hi,limit):
 x=w[idx(max(0.,lo-.065)):idx(hi+.08)].copy()
 rate=max(1,len(x)/sr/limit)
 if rate>1.27:raise ValueError(('timing',rate))
 if rate>1.0:
  x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','pipe:0','-af',f'atempo={rate:.4f}','-f','f32le','pipe:1'],input=x.astype('f').tobytes()),'<f4').copy().reshape(-1,1)
 for v,n in [(x,idx(.023)),(x[::-1],idx(.042))]:v[:n]*=np.linspace(0.,1.,n)[:,None]
 return x
s=read(H/'new-asr.json')['actual_transcription'];words=[w for w in s['words']if w.get('text','').strip()and w.get('type')=='word']
print(s['text'],flush=True)
v=next(p for p in (H/'pickup').iterdir() if p.suffix in ('.wav','.mp3','.m4a'))
w=audio(v,1)
if (H/'ranges.json').exists():parts=read(H/'ranges.json')
else:
 import re
 words=[w for w in words if re.search(r'[\u4e00-\u9fff]',w['text'])]
 full=''.join(x['text']for x in words)
 assert full=='这么大的雪莲子留着给婶婶咦空的',full
 starts=np.cumsum([0]+[len(x['text'])for x in words])
 parts=[]
 for i,j in [(0,7),(7,12),(12,15)]:
  l=[x for p,x in enumerate(words)if i<=starts[p]<j]
  parts.append((l[0]['start'],l[-1]['end']))
src=V/'_internal/mix.m4a'
y=audio(src,2)[:track['frames']*2000]
env=np.ones((len(y),1),'f');stem=np.zeros_like(y)
blend=[];target=float(np.clip(rms(y[idx(71.965):idx(72.91)]),-21,-17))
for i,((lo,hi),t,d) in enumerate(zip(parts,[61.058,62.84,69.184],[1.647,1.87,1.473])):
 x=trim(w,lo,hi,d);x*=gain(target+[-.28,-1.13,-.94][i]-rms(x))
 amp=np.max(abs(x))
 if amp>.81:x*=.81/amp
 ix=idx(t);end=ix+len(x);stem[ix:end]+=x
 ramp=idx(.173)
 env[ix:end]=.465
 env[ix-ramp:ix]=np.minimum(env[ix-ramp:ix],np.linspace(1,.465,ramp)[:,None])
 env[end:end+ramp]=np.minimum(env[end:end+ramp],np.linspace(.465,1,ramp)[:,None])
 blend.append({'source':[lo,hi],'line':i,'t':t,'end':end/sr,'rms':float(rms(x))})
assert all(a['end']+.07<b['t']for a,b in zip(blend,blend[1:]))
result=y*env+stem
pk=maximum_filter1d(np.max(abs(result),axis=1),size=idx(.03))
result/=np.maximum(1.,pk[:,None]/.87)
sf.write(H/'edit.wav',result[idx(57):idx(73.65)],sr,subtype='PCM_24')
f=H/'mix.m4a'
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ac','2','-ar','48000','-i','pipe:0','-c:a','aac','-b:a','256k',str(f)],input=result.astype('f').tobytes(),check=True)
write(H/'sound.json',dict(source=src.as_posix(),sourceSha256=sha(src),segments=segments,frames=track['frames'],fps=24,sha256=sha(f),speechSource=sha(v),request=read(H/'request.json')['request_id'],lines=blend))
print(blend)
for n in ['paired.mp4','review.mp4']:
 out=H/('new_'+n);remux(H/'clean'/n,f,out);out.replace(H/n)
