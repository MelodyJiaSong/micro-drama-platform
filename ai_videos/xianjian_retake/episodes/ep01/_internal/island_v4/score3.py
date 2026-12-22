from edit3 import *
from scipy import signal
def db(x):return 10**(x/20)
def rms(a):return 10*np.log10(1e-10+np.mean(np.square(a),dtype=np.float64))
def wav(path):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(path),'-vn','-ac','2','-ar','48000','-f','f32le','-']),np.float32).reshape(-1,2).copy()
def edge(x,d,e=None,power=1.):
 if e is None:e=d
 for y,seconds in [(x,d),(x[::-1],e)]:
  n=min(len(y)//2,round(seconds*sr))
  if n>0:y[:n]*=(np.sin(np.linspace(0,np.pi/2,n))**power)[:,None]
 return x
def gain(y,target,cap=11):
 a=y[:len(y)//2400*2400].reshape(-1,4800)
 r=10*np.log10(1e-10+np.mean(a*a,axis=1))
 return db(np.clip(target-np.percentile(r,90),-16,cap))
def make(o):
 samples=o['frames']*B
 dx=np.zeros((samples,2),'f');music=np.zeros_like(dx)
 log=[];entry={}
 for ix,m in enumerate(o['entries']):
  k=m['key'];entry[k]=m['start']/24
  z=rd(Q/k/'state.json')
  src=wav(m['path']);slices=[]
  for a,b in m['segments']:
   arr=src[a*B:b*B].copy()
   if len(arr)<(b-a)*B:arr=np.pad(arr,((0,(b-a)*B-len(arr)),(0,0)))
   slices.append(edge(arr,.008))
  full=np.concatenate(slices)
  hp=signal.butter(2,56,fs=sr,btype='highpass',output='sos')
  full=signal.sosfilt(hp,full,axis=0).astype('f')
  amp=gain(full,-16.6 if z['expected']else -20.7 if 32<=int(k[5:7])<=37 else -24.)
  if k=='ep1_s23_g1':
   aa,bb=round(5.57*sr),round(6.051*sr)
   full[aa:bb]*=1-edge(np.ones((bb-aa,2),'f'),.045)
   if any(l.get('adr')for l in o['lines']):
    q=rd(I/'adr23/fit.json');path=I/'adr23/fitted.wav';assert sha(path)==q['sha']
    y=signal.sosfilt(hp,wav(path),axis=0).astype('f')
    a=round(q['t']*sr);full[a:a+len(y)]+=edge(y,.036)*gain(y,-16.8,17)/amp
  fadein=max(.016,m['overlap']/24)
  fadeout=max(.016,(o['entries'][ix+1]['overlap']/24) if ix+1<len(o['entries'])else .062)
  start=m['start']*B;dx[start:start+len(full)]+=edge(full*amp,fadein,fadeout)
  log.append(dict(key=k,rms=round(float(rms(full)),2),db=round(float(20*np.log10(amp)),2),fade=[fadein,fadeout]))
 def when(s,j=1):return entry[f'ep1_s{s}_g{j}']
 root=D/'_internal/music';catalog={a['id']:a for a in rd(root/'catalog.json')['tracks']}
 cues=[]
 def lay(track,ver,a,b,level,fi,fo,offset=0):
  if ver=='game':
   q=catalog[track];source=R/q['file'];assert sha(source)==q['sha256']
  else:
   folder=root/'arrangements'/('%03d'%track)/ver
   q=rd(folder/'request.json');receipt=rd(folder/'receipt.json')
   assert q['request_id']==receipt['request_id'] and receipt['track']==track
   source=folder/'music.wav'
  seg=wav(source)
  start=max(0,min(samples,int(round(a*sr))));stop=min(samples,round(b*sr));n=stop-start
  if n<1:return
  seg=seg[int(offset*sr):]
  unit=len(seg);over=min(sr*2,len(seg)//5)
  if n>unit:
   result=np.zeros((n,2),'f')
   for i in range(0,n,unit-over):
    y=seg[:min(n-i,unit)].copy()
    if len(y)<=over and i>0 and i+len(y)<n:continue
    result[i:i+len(y)]+=edge(y,over/sr if i else 0,over/sr if i+unit<n else 0)
   seg=result
  else:seg=seg[:n].copy()
  amp=gain(seg,level,cap=16)
  music[start:stop]+=edge(seg,fi,fo)*amp
  cues.append(dict(track=track,version=ver,source=rel(source),sha=sha(source),start=start/sr,end=stop/sr,target=level,fades=[fi,fo]))
 # Use the game motif across scene boundaries, with room for the pauses at the bedside and the shore.
 lay(87,'game',0,when(24)+2,-30,.88,2.1)
 lay(87,'A',when(24)-1.2,when(26)+.4,-28,1.6,2)
 lay(87,'B',when(26)-1.2,when(27,2)+3,-28,1.4,2.5,2)
 lay(87,'game',when(27,2)+1.4,when(29,2)+2,-31,1.65,2.3)
 lay(87,'B',when(29,2)-1.85,when(31)+1.5,-29,2.3,1.5)
 lay(70,'A',when(31)-1.2,when(32)+5.6,-24.2,2.8,1.2)
 lay(37,'game',when(32)+5.24,when(33)+5.6,-23.5,.19,1.8)
 lay(37,'B',when(33)+3.9,when(34)-.07,-22.4,1.38,1.08)
 lay(77,'A',when(34)-.32,when(37)+7.1,-23.9,1.1,1.42)
 lay(77,'game',when(37)+6.32,when(39)+5.02,-27,.86,2.66)
 lay(65,'B',when(39)+2.65,when(40)+7.9,-30,2.74,3.35)
 lay(12,'A',when(40)+6.85,when(41)+21,-27,3.9,3.34)
 lay(12,'game',when(41)+18.55,when(43)+5.9,-30.5,2.85,2.46)
 lay(12,'B',when(43)+3.57,o['frames']/24,-26,2.48,1.82,1.1)
 # Gentle dialogue duck with a long release, without pumping between phrases.
 duck=np.zeros(math.ceil(samples/480)+1,'f')
 for ln in o['lines']:
  a=int(ln['a']*100);b=math.ceil(ln['b']*100)
  x=np.arange(max(0,a-36),min(len(duck),b+73))
  duck[x]=np.maximum(duck[x],np.interp(x,[a-36,a,b,b+73],[0,1,1,0]))
 for i in range(0,samples,48000):
  m=music[i:i+48000];x=np.linspace(i/480,(i+len(m)-1)/480,len(m))
  m*=db(-4.35*np.interp(x,np.arange(len(duck)),duck))[:,None]
 sf.write(stems/'location.wav',dx,sr,subtype='PCM_24')
 sf.write(stems/'music.wav',music,sr,subtype='PCM_24')
 y=dx+music
 sf.write(stems/'premix.wav',y,sr,subtype='FLOAT')
 fx='loudnorm=I=-17:LRA=11:TP=-1.7:print_format=json'
 cmd=['ffmpeg','-v','info','-y','-i',stems/'premix.wav','-af']
 p=subprocess.run(cmd+[fx,'-f','null','-'],stderr=subprocess.PIPE,check=True)
 report=json.loads(p.stderr[p.stderr.rfind(b'{'):p.stderr.rfind(b'}')+1])
 params=':measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true'.format(**report)
 last=subprocess.run(cmd+[fx+params+',aresample=48000,apad=whole_len=%d,atrim=end_sample=%d'%(samples,samples),'-c:a','pcm_s24le',T/'master.wav'],stderr=subprocess.PIPE,check=True)
 wr(T/'mix.json',dict(music=cues,original=log,stats=json.loads(last.stderr[last.stderr.rfind(b'{'):last.stderr.rfind(b'}')+1]),samples=samples))
 assert sf.info(str(T/'master.wav')).frames==samples
 print('audio',samples/sr,flush=True)
if __name__=='__main__':make(rd(T/'edit.json'))
