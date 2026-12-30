from after109 import *
import soundfile as sf
sys.path.insert(0,str(I/'film108'))
from mix108 import fade,ix,integrated,gain,rms
def segment(f,at,n):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-ss',str(at),'-i',str(f),'-map','0:a:0','-t',str(n/48000),'-ar','48000','-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2)[:n].copy()
def mix():
 x=segment(walk['video'],a0/24,(lead+20)*2000)
 b=x[n1*2000:]
 y,_=sf.read(F/'mix.wav',start=start*2000,dtype='float32')
 print(len(x),len(b),len(y),integrated(x),integrated(b),integrated(y[:ix(34)]))
 s=np.vstack([np.zeros((lead*2000,2),'f'),fade(y,.69,.13)])
 s[:len(x)]+=fade(x,.15,1.21)
 assert len(s)==length*2000
 cues=[];offset=(start-lead)/24
 for i,(a,z,txt) in enumerate(read(F/'cues.json')):
  if i<45 or '（心声）' in txt: continue
  cues.append(dict(t=round(a-offset,4),end=round(z-offset,4),text=txt))
 vo=A/'inner/ranges.json'
 if vo.exists():
  raw=read(A/'inner/src.json');assert sha(raw['src'])==raw['sha']
  u=read(F/'cues.json')
  for (k,txt),(a,z) in zip(read(A/'inner/lines.json').items(),read(vo),strict=True):
   vv=segment(raw['src'],a,ix(z-a))
   l,r,_=u[int(k)]
   n=ix(l-offset+.02);m=n+len(vv)
   assert m<ix(r-offset+.25)
   vv=fade(vv,.03,.05)
   vv*=gain(min(-21-rms(vv),-2-20*np.log10(abs(vv).max())))
   window=s[n-ix(.16):m+ix(.2)]
   window*=1-.39*fade(np.ones_like(window),.16,.2)
   s[n:m]+=vv
   cues.append(dict(t=n/48000,end=m/48000,text='（心声）'+txt))
  s=np.tanh(s*.96)/.96
 cues.sort(key=lambda x:x['t'])
 save(A/'captions.json',cues)
 print(len(cues),rms(s),np.max(np.abs(s)),flush=True)
 sf.write(A/'board.wav',s,48000,subtype='FLOAT')
 run('-i','board.wav','-map','0:a:0','-vn','-af','alimiter=limit=0.75:attack=5:release=90:level=0:latency=1','-c:a','aac','-b:a','224k','-movflags','+faststart','board.m4a')
 save(A/'levels.json',dict(sha=sha(A/'board.m4a'),duration=length/24,source=[walk['video'],rel(F/'mix.wav')],meters=integrated(segment(A/"board.m4a",0,len(s)))))
 print(read(A/'levels.json')['meters'])
if __name__=='__main__':mix()
