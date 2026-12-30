from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lotus_take128'))
from units import *
import copy
U=I/'lotus_trim130'
N=E/'previews/ep03_lotus_lab129'
O=E/'previews/ep03_lotus_take128'
T=E/'previews/ep03_lotus_take130'
B=E/'previews/ep03_lotus_lab130'
d=read(O/'preview.json');old=Path(d['video'])
assert sha(old)==d['sha256']==read(W/'cutB/cut.json')['sha']
def run(cmd):
 sp.run(['ffmpeg','-y','-nostdin','-loglevel','error']+list(map(str,cmd)),check=True)
import numpy as np,soundfile as sf
for n,args in [('a',[]),('b',['-ss','5.666667'])]:
 run([*args,'-i',old,'-map','0:v','-c:v','copy',*(['-frames:v','96'] if n=='a' else []),U/(n+'.mp4')])
(U/'trim.ffconcat').write_text('ffconcat version 1.0\nfile a.mp4\nduration 4.0\nfile b.mp4\n','utf8')
run(['-f','concat','-i',U/'trim.ffconcat','-c:v','copy',U/'picture.mp4'])
# At the edit, keep the entire mix from the pond onward sample-for-sample.
# Replace the first 4s of direct sound only. Keep the music and pond ambience continuous.
sr=48000
p=I/'lotus_take115/edit35/native.wav'
r=read(W/'cutB/audio.json')
assert r['original']==sha(p)
s=96*2000;offset=40*2000
original=sf.read(p,dtype='float32',frames=s+offset)[0]
mix=sf.read(W/'cutB/mix.wav',dtype='float32')[0]
assert len(mix)==4210*2000
short=mix[offset:].copy()
native=original[offset:].copy()
fade=round(.046*sr)
native[-fade:]*=np.sin(np.linspace(0,np.pi/2,fade,dtype='f'))[::-1,None]
direct=original[:s].copy()
fade=round(.24*sr)
direct[-fade:]*=np.sin(np.linspace(0,np.pi/2,fade,dtype='f'))[::-1,None]
short[:s]+=direct-native
fade=round(.053*sr)
short[:fade]*=np.sin(np.linspace(0,np.pi/2,fade,dtype='f'))[:,None]
assert np.array_equal(short[s:],mix[s+offset:])
sf.write(U/'mix.wav',short,sr,subtype='FLOAT')
run(['-i',U/'picture.mp4','-i',U/'mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-af',f"volume={r['gain']:.4f}dB,alimiter=limit=0.79:level=0:attack=5:release=85:latency=1",'-c:a','aac','-b:a','256k','-movflags','+faststart',U/'cut.mp4'])
print(sha(U/'cut.mp4'),flush=True)
def frames(p):
 v=sp.check_output(['ffmpeg','-loglevel','error','-threads','5','-i',str(p),'-map','0:v:0','-fps_mode','passthrough','-f','framemd5','-']).decode()
 return [(int(s.split(',')[2]),s.split(',')[-1].strip())for s in v.splitlines()if not s.startswith('#')]
x=frames(old);y=frames(U/'cut.mp4')
print('decoded',len(x),len(y),flush=True)
assert len(y)==4170 and all(i==f for i,(f,h)in enumerate(y))
assert [h for _,h in x[:96]+x[136:]]==[h for _,h in y]
write(U/'proof.json',dict(source=sha(old),cut=sha(U/'cut.mp4'),dropped=[96,136],framesIdentical=len(y),sampleMatchFrom=4.0))
print('verified exact')