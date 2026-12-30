from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lotus_take128'))
from units import *
import copy
U=I/'lotus_line131'
N=E/'previews/ep03_lotus_lab129'
O=E/'previews/ep03_lotus_take128'
T=E/'previews/ep03_lotus_take130'
B=E/'previews/ep03_lotus_lab130'
C=E/'previews/ep03_lotus_take131'; J=E/'previews/ep03_lotus_lab131'; t=read(T/'preview.json');b=read(B/'preview.json')
import numpy as np
def run(cmd):
 sp.run(['ffmpeg','-y','-nostdin','-loglevel','error']+list(map(str,cmd)),check=True)
import soundfile as sf
sr=48000
def sm(t):return round(sr*t)
def load_clip(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-threads','2','-i',str(f),'-vn','-ar','48000','-ac','2','-f','f32le','-']),dtype='float32').reshape(-1,2)
def db(x):return float(10*np.log10(np.mean(x*x)+1e-14))
bank={k:load_clip(W/k/'original.mp4') for k in ['M016','M021']}
src=I/'lotus_take115/edit35/native.wav'
assert sha(src)==read(W/'cutB/audio.json')['original']
orig=sf.read(src,dtype='float32',frames=40*sr)[0]
for mode,p,offs,gain in [('film',I/'lotus_trim130/mix.wav',50000,1.0),('preview',I/'lotus_lab129/mix.wav',0,10**(0.8/20))]:
 a=sf.read(p,dtype='float32')[0]; prev=a.copy()
 end=899*2000
 for t0,t1,w1,w2,k,at,volume in [(34.69,35.66,.126,.156,'M016',2.46,-24.0),(36.51,37.64,.178,.17,'M021',1.55,-31.2)]:
  i,j=sm(t0),sm(t1)
  direct=orig[i:j].copy()
  if j>end:
   if mode=='film':
    n=sm(.046);direct[end-i-n:end-i]*=np.sin(np.linspace(0,np.pi/2,n,dtype='f'))[::-1,None]
   direct[end-i:]=0.
  bed=bank[k][sm(at):sm(at)+j-i].copy()
  bed*=10**((volume-db(bed))/20)
  env=np.ones((len(direct),1),dtype='f')
  for dur,m in ((w1,env),(w2,env[::-1])):
   ns=sm(dur);m[:ns,0]=np.sin(np.linspace(0,np.pi/2,ns))**2
  a[i-offs:j-offs]+=gain*(bed-direct)*env
  if mode=='preview' and j>end:
   # The previous cut of the guide switches to a different ambience at the boundary.
   edge=end-offs
   n=sm(.023)
   a[edge-n:edge+n]=a[edge-n:edge+n]*(np.minimum(1,np.abs(np.arange(-n,n))/n)**.25)[:,None]
  print(mode,k,round(db(a[i-offs:j-offs]),2),flush=True)
 assert np.array_equal(a[:sm(34.68)-offs],prev[:sm(34.68)-offs]) and np.array_equal(a[sm(37.65)-offs:],prev[sm(37.65)-offs:])
 sf.write(U/(mode+'.wav'),a,sr,subtype='FLOAT')
 for base,out in ([(U/'picture.mp4','cut')] if mode=='film' else [(Path(b['video']),'review'),(Path(b['pairedPreview']['path']),'paired')]):
  args=['-af','volume=1.1dB,alimiter=limit=0.79:level=0:attack=5:release=85:latency=1']if mode=='film'else []
  run(['-i',base,'-i',U/(mode+'.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy',*args,'-c:a','aac','-b:a','256k','-movflags','+faststart',U/(out+'.mp4')])
  print(out,sha(U/(out+'.mp4'))[:12],flush=True)