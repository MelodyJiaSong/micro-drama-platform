from base import *
import soundfile as sf, cv2
from fractions import Fraction
cv2.setNumThreads(1)
def pcm(path):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(path),'-vn','-ar','48000','-ac','2','-f','f32le','-']),dtype='<f4').copy().reshape(-1,2)
def db(x):return 10*np.log10(1.e-12+float(np.mean(x**2)))
def fade(u,a,b):
 for dur,p in ((a,u),(b,u[::-1])):
  n=round(48000*dur)
  p[:n]*=np.sin(np.linspace(0,np.pi/2,n,dtype='f'))[:,None]
 return u
def packets(p):
 out=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_data_hash','sha256','-show_entries','packet=pts,data_hash','-of','csv=p=0',str(p)])
 data=sorted([(int(a[0]),a[1])for s in out.decode().splitlines() if (a:=s.split(','))])
 assert [q for q,h in data]==list(range(0,len(data)*512,512))
 return [h for q,h in data]
def media(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,duration,sample_rate,channels,start_time,nb_frames,r_frame_rate','-of','json',str(p)]))['streams']
def init():
 assert sha(seq['video'])==seq['sha256']
 run(['-i',seq['video'],'-map','0:v','-frames:v',900,'-c:v','copy',Z/'in.mp4'])
 run(['-ss','41.2083333333','-i',seq['video'],'-map','0:v','-c:v','copy',Z/'out.mp4'])
 src=packets(seq['video'])
 assert len(src)==4170 and packets(Z/'in.mp4')==src[:900] and packets(Z/'out.mp4')==src[989:]
 mix=sf.read(U/'film.wav',dtype='float32')[0]
 assert len(mix)==4170*2000
 slot=read(W/'cutB/slots.json')[19]
 event=next(d for d in read(W/'cutB/audio.json')['sources'] if d['src']=='M020')
 assert (slot['frame']-40,slot['next']-40)==(912,989)
 o=pcm(W/'M020/original.mp4')[slot['src']*2000:slot['end']*2000]
 old=fade(o*10**(event['adjust']/20),.026,.046)
 mix[912*2000:989*2000]-=old
 sf.write(Z/'bed.wav',mix,48000,subtype='FLOAT')
 print('remaining bed',db(mix[912*2000:989*2000]),'old',db(old))
def version(label,first=3,target=-21.4,nframes=89,fx=None):
 k='M020'+label;p=Z/k
 v=p/'original.mp4'
 vmeta=read(p/'video.json')
 assert sha(v)==vmeta['sha']
 cap=cv2.VideoCapture(str(v));fps=cap.get(5);n=round(cap.get(7));cap.release()
 assert 23.95<=fps<=24.25 and 0<=first<=n-nframes and 89<=nframes<=96
 assert not read(p/'qc.json')['black']
 r=next(r for r in p2['rows']if r['group']==k)
 assert hashlib.sha256(r['prompt'].encode()).hexdigest()==vmeta['prompt']
 bed=sf.read(Z/'bed.wav',dtype='float32')[0]
 direct=pcm(v)[first*2000:(first+nframes)*2000]
 assert len(direct)==nframes*2000
 level=db(direct)
 adj=min(12,target-level)
 delta=nframes-89
 i=900*2000;j=989*2000
 if delta:
  stretch=sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-af',f'atempo={89/nframes:.6f}','-f','f32le','-'],input=bed[i:j].tobytes())
  ex=np.frombuffer(stretch,dtype='float32').reshape(-1,2).copy()
  a=np.zeros((2000*nframes,2),'f');m=min(len(ex),len(a));a[:m]=ex[:m]
  n=12000;gain=np.linspace(0,1,n,dtype='f')[:,None]
  a[:n]=gain*a[:n]+(1-gain)*bed[i:i+n]
  a[-n:]=gain*bed[j-n:j]+(1-gain)*a[-n:]
  bed=np.concatenate((bed[:i],a,bed[j:]))
 bed[i:i+len(direct)]+=fade(direct*10**(adj/20),.045,.075)
 sf.write(p/'mix.wav',bed,48000,subtype='FLOAT')
 filt=f"trim=start_frame={first}:end_frame={first+nframes},settb=1/24,setpts=N,"+(fx+',' if fx else '')+"setsar=1,format=yuv420p"
 run(['-i',v,'-map','0:v:0','-vf',filt,'-r','24','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-threads',5,'-g',24,'-crf',13,p/'take.mp4'])
 (Z/(k+'.ffconcat')).write_text(f'ffconcat version 1.0\nfile in.mp4\nduration 37.5\nfile {k}/take.mp4\nduration {nframes/24:.9f}\nfile out.mp4\n','utf8')
 run(['-f','concat','-safe',0,'-i',Z/(k+'.ffconcat'),'-i',p/'mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af','volume=1.1dB,alimiter=limit=0.79:level=0:attack=5:release=85:latency=1','-c:a','aac','-b:a','256k','-movflags','+faststart',p/'cut.mp4'])
 x=packets(p/'cut.mp4');y=packets(seq['video'])
 streams=media(p/'cut.mp4')
 assert len(x)==len(y)+delta and x[:900]==y[:900] and x[989+delta:]==y[989:]
 final=cv2.VideoCapture(str(p/'cut.mp4'));final.set(1,900)
 check=cv2.VideoCapture(str(p/'take.mp4'))
 for nr in range(nframes):
  ok,frame=final.read();ok2,frame2=check.read();assert ok and ok2 and np.array_equal(frame,frame2),nr
 final.release();check.release()
 assert [s['codec_type'] for s in streams]==['video','audio'] and all(abs(float(s['duration'])-len(x)/24)<.023 for s in streams)
 assert min([s['width'] for s in streams if s['codec_type']=='video'])==1280
 write(p/'edit.json',dict(name=k,sourceSha=sha(v),digest=sha(p/'cut.mp4'),delta=delta,trim=[first,first+nframes],otherFramesPreserved=len(y)-89,gain=adj,levels=[level,target],streams=streams,fx=fx))
 print(k,vmeta['frames'],adj,streams,flush=True)
if __name__=='__main__':
 if sys.argv[1]=='init':init()
 else:version(sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]if len(sys.argv)>5 else None)