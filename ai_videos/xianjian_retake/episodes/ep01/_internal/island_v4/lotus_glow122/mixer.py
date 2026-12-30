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
import re
texts=['这么大的雪莲子？','留着，给婶婶。','菩萨恕罪，差点砸错了。','对了，进来时那座石台！']
times=[61.058,62.84,90.55,999]
limits=[1.647,1.87,2.165,2.088]
ch=lambda t:re.sub('[^一-鿿]','',t)
src=H/'mix.m4a';y=audio(src,2)[:track['frames']*2000]
env=np.ones((len(y),1),'f');stem=np.zeros_like(y)
blend=[];available=set()
sources={}
for name,pair in [('pickup',(0,1)),('shrine',(2,3))]:
 tx=H/(name+'-asr.json')
 if not tx.exists():continue
 s=read(tx)['actual_transcription']
 v=next(p for p in (H/name).iterdir() if p.suffix in ('.wav','.mp3','.m4a'))
 assert sha(v)==read(tx)['source_sha256']
 words=[x for x in s['words']if x.get('type')=='word'and ch(x['text'])]
 full=''.join(ch(x['text'])for x in words)
 expected=''.join(ch(texts[i])for i in pair)
 if full not in ({expected,expected+'咦空的'}if name=='pickup'else {expected}):print('needs review',name,full);continue
 starts=np.cumsum([0]+[len(ch(x['text']))for x in words])
 w=audio(v,1);offset=0
 pending={}
 for i in pair:
  l=[x for p,x in enumerate(words)if offset<=starts[p]<offset+len(ch(texts[i]))]
  if not l or ''.join(ch(x['text'])for x in l)!=ch(texts[i]):break
  lo,hi=l[0]['start'],l[-1]['end'];offset+=len(ch(texts[i]))
  try:x=trim(w,lo,hi,limits[i])
  except ValueError:break
  if rms(x)<-52 or len(x)/sr<.62:break
  pending[i]=x,lo,hi
 if len(pending)!=2:continue
 for i,(x,lo,hi)in pending.items():
  if i==3:continue
  x*=gain([-19.9,-20.7,-20.3,-19.35][i]-rms(x))
  amp=np.max(abs(x))
  if amp>.81:x*=.81/amp
  ix=idx(times[i]);end=ix+len(x);stem[ix:end]+=x
  ramp=idx(.165);env[ix:end]=.47
  env[ix-ramp:ix]=np.minimum(env[ix-ramp:ix],np.linspace(1,.47,ramp)[:,None])
  env[end:end+ramp]=np.minimum(env[end:end+ramp],np.linspace(.47,1,ramp)[:,None])
  blend.append({'source':[lo,hi],'line':i,'t':times[i],'end':end/sr,'rms':float(rms(x))})
  available.add(i)
 sources[name]=dict(sha=sha(v),job=read(H/(name+'state.json'))['job'])
assert all(a['end']+.05<b['t']for a,b in zip(blend,blend[1:]))
result=y*env+stem
if blend:
 pk=maximum_filter1d(np.max(abs(result),axis=1),size=idx(.03));result/=np.maximum(1.,pk[:,None]/.87)
 f=H/'voiced.m4a'
 subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ac','2','-ar','48000','-i','pipe:0','-c:a','aac','-b:a','256k',str(f)],input=result.astype('f').tobytes(),check=True)
else:f=src
miss=[i for i in range(3)if i not in available]
write(H/'sound.json',dict(bed=read(H/'bed.json'),frames=track['frames'],fps=24,sha256=sha(f),speechSource=sources,lines=blend,subtitles=miss))
def ass(t):
 t=round(t*100)
 return f'0:{t//6000:02d}:{t//100%60:02d}.{t%100:02d}'
header=(H.parent/'lotus_direct120/dialogue.ass').read_text('utf8').split('Dialogue:')[0]
for i in miss:
 header+=f'Dialogue: 0,{ass(times[i])},{ass(times[i]+limits[i])},Line,,0,0,0,,{{\\fad(80,75)}}{texts[i]}\n'
(H/'dialogue.ass').write_text(header,'utf8')
print('lines',blend,'subtitle markers',miss,flush=True)
folder=H
common=['-map','1:a','-c:v','libx264','-threads','6','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-g','24','-c:a','copy','-movflags','+faststart']
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','6','-framerate','24','-start_number','1','-i',str(H/'both'/'f%04d.png'),'-i',str(f),'-filter_complex','[0:v]split[a][b];[a]crop=960:540:0:0,ass='+H.as_posix()+'/dialogue.ass,split[main][c];[b]crop=960:540:960:0[geo];[c][geo]hstack=inputs=2[pair]','-map','[main]',*common,str(folder/'review.mp4'),'-map','[pair]',*common,str(folder/'paired.mp4')],check=True)
