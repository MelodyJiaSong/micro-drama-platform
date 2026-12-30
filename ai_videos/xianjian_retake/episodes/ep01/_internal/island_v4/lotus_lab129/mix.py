from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'lotus_take128'))
from units import *
import numpy as np, soundfile as sf
L=I/'lotus_lab129'
N=E/'previews/ep03_lotus_lab129'
sr=48000
def pcm(p):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-i',str(p),'-vn','-ar',str(sr),'-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2).copy()
def rms(x):return float(10*np.log10(1.e-11+np.mean(x*x)))
base=pcm(doc['video'])[:4147*2000]
track=np.zeros_like(base);level=np.ones(len(base),dtype='float32')
cues=[]
for k,cut,at in [(30,2.88,61.10),(31,1.94,63.03),(44,1.925,90.59)]:
 f=W/f'M{k:03}'/'original.mp4'
 clip=pcm(f)[round(cut*sr):4*sr]
 t=round(sr*at);dur=len(clip)
 lo=int(.065*sr);hi=int(.034*sr)
 clip[:lo]*=np.linspace(0,1,lo)[:,None];clip[-hi:]*=np.linspace(1,0,hi)[:,None]
 gain=10**(min(-20.7-rms(clip),8)/20)
 track[t:t+dur]+=clip*gain
 level[t:t+dur]=.54
 for start,v1,v2 in [(t-10080,1,.54),(t+dur,.54,1)]:
  level[start:start+10080]=np.linspace(v1,v2,10080)
 cues.append(dict(group=k,time=at,duration=dur/sr,source=f.as_posix(),sha=sha(f),db=rms(clip*gain)))
assert len(base)==4147*2000
audio=base*level[:,None]+track
ratio=min(1,.91/np.max(np.abs(audio)))
sf.write(L/'mix.wav',audio*ratio,sr,subtype='PCM_24')
for key,source,title in [('video',doc['video'],'review'),('pair',doc['pairedPreview']['path'],'paired')]:
 dest=N/(title+'.mp4')
 sp.run(['ffmpeg','-loglevel','error','-y','-i',source,'-i',str(L/'mix.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',str(dest)],check=True)
 print(key,sha(dest),flush=True)
write(L/'audio.json',dict(additions=cues,origin=doc['sha256'],gain=float(ratio),duration=doc['duration'],sha=sha(N/'review.mp4')))