from harbourview import *
from guestcut import gain,loadf,tick,fade,mux,sf
import sys
j0=8889;j1=9155
trims=[(6,238),(1,207),(7,407)]
off=np.cumsum([0]+[v-u for u,v in trims]).tolist()
nf=off[-1];delta=nf-(j1-j0);count=9578+delta
def ts(i,f=0):return (off[i]+f-trims[i][0])/24
def prep():
 assert sha(mov2)==b['sha256']
 for k in keys:assert sha(path(k))==rd(C/(k+'.json'))['sha']
 aud=rd(C/'ep1_s30_g1-words.json')['actual_transcription']
 assert '仙灵岛四面都是暗流'in aud['text']
 cuts=[[ts(2)+l,ts(2)+r,tx]for l,r,tx in [(1.73,2.77,'救人如救火！'),(2.83,4.07,'带我上仙灵岛吧！'),(5.03,7.2,'仙灵岛四面都是暗流，'),(7.32,9.94,'就是上了岸，也找不到通道。'),(11.69,12.51,'水生叔！'),(13.045,14.88,'风浪这么大，你不要命了？')]]
 render_srt(cuts,C,'run')
 old=rd(I/'crossing/lines.json')
 shift=(317+delta)/24
 lines=[x for x in old if x[0]<363]+[[8717/24+l,8717/24+r,tx]for l,r,tx in rd(I/'ferry/02.json')['cues'][:2]]+[[j0/24+l,j0/24+r,tx]for l,r,tx in cuts]+[[l+shift,r+shift,tx]for l,r,tx in old if l>=368.3]
 render_srt(lines,C,'two')
 wr(C/'harbour.json',dict(start=j0,end=j1,insert=nf,delta=delta,frames=count,seconds=count/24,orders=[dict(key=k,frames=trims[i],source=rel(path(k)),sha=sha(path(k)))for i,k in enumerate(keys)],base=b['sha256']))
 print('count',count,nf,off,delta,lines[-6:],flush=True)
def picture():
 adjust=['eq=saturation=0.915:brightness=-0.008,colorbalance=rm=-0.019:bm=0.029','eq=saturation=0.966:brightness=0.011','eq=saturation=0.954:brightness=0.002,colorbalance=rm=0.011:bm=-0.022']
 vf='';cmd=[]
 for i,k in enumerate(keys):
  u,v=trims[i];cmd+=['-threads',3,'-i',path(k)]
  vf+=f'[{i}:v]trim=start_frame={u}:end_frame={v},settb=1/24,setpts=N,{adjust[i]},setsar=1,format=yuv420p,settb=1/24,setpts=N[z{i}];'
 vf+='[z0][z1][z2]concat=n=3:v=1:a=0,settb=1/24,setpts=N,subtitles=run.ass,format=yuv420p[v]'
 fexec([*cmd,'-filter_complex',vf,'-map','[v]','-an','-c:v','libx264','-r','24','-threads',8,'-preset','medium','-crf','13','-g','42','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','newdock.mp4'])
 fexec(['-i',mov2,'-map','0:v','-c:v','copy','-frames:v',j0,'head2.mp4'])
 fexec(['-ss',j1/24,'-i',mov2,'-map','0:v','-c:v','copy','back2.mp4'])
 def get(v):
  return int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',C/v]).strip())
 names=['head2.mp4','newdock.mp4','back2.mp4'];counts=list(map(get,names));print('join',counts,flush=True)
 assert counts==[j0,nf,9578-j1]
 (C/'dock.ffconcat').write_text(''.join(f"file '{f}'\nduration {q/24:.9f}\n"for q,f in zip(counts,names)),'utf8')
 fexec(['-f','concat','-safe',0,'-i','dock.ffconcat','-map','0:v','-c:v','copy','picture2.mp4'])
 assert get('picture2.mp4')==count
def sound():
 old=loadf(I/'ferry/02mix.wav')
 assert len(old)==9578*2000
 arr=np.concatenate([old[:j0*2000],np.zeros((nf*2000,2),dtype='float32'),old[j1*2000:]])
 rec=[]
 def lay(f,at,t0,d,db,l,r,vol=None):
  data=loadf(f);buf=data[tick(t0):tick(t0+d)].copy()
  assert len(buf)>tick(d-.05),(f,d,t0,len(buf)/48000)
  g=gain(buf,db);buf=fade(buf,l,r)*g
  if vol:
   buf*=np.interp(np.arange(len(buf))/48000,[x[0] for x in vol],[10**(x[1]/20)for x in vol])[:,None]
  st=j0*2000+tick(at)
  arr[st:st+len(buf)]+=buf
  rec.append(dict(src=rel(f),at=at,offset=t0,duration=d,gain=g,db=db,envelope=vol))
 sch=rd(I/'ferry/02.json')['music'][-2:]
 for n,m in enumerate(sch):
  fexec(['-i',R/m[0],'-ar',48000,'-ac',2,'-c:a','pcm_f32le',f'cue{n}.wav'])
 # Preserve the score phase around the two splices, including the original crossfade.
 L=off[-1]/24
 arr[j0*2000-tick(.046):j0*2000]*=np.linspace(1,0,tick(.046))[:,None]
 arr[(j0+nf)*2000:(j0+nf)*2000+tick(.066)]*=np.linspace(0,1,tick(.066))[:,None]
 lay(C/'cue0.wav',-.046,sch[0][2]+(j0-8717)/24-.046,19.16,-28.55,.046,1.5,[(0,0),(3,1.25),(11.4,1),(16,-1.2),(19,-4)])
 lay(C/'cue1.wav',L-sch[1][3],0,sch[1][3]+.066,-27.8,1.07,.066)
 lay(C/(keys[0]+'.wav'),0,.25,9.914,-23.2,.167,.39)
 lay(C/(keys[1]+'.wav'),off[1]/24-.0416,0,8.82,-22.86,.108,.43,[(0,0),(2.7,0),(4.3,-2),(7.2,-3),(8.8,-2)])
 lay(C/'water.wav',off[1]/24+2.86,.33,6.81,-28.75,1.53,1.36)
 lay(C/(keys[2]+'.wav'),ts(2)+.079,.079,16.913,-16.45,.23,.257,[(0,-2),(1.24,-1),(1.78,.2),(3.73,.3),(4.01,-3.8),(4.87,0),(10,0),(12.11,.7),(12.45,-2.1),(13,0),(14.68,0),(15.09,-3.7)])
 lay(C/'water.wav',L-1.01,2.12,5.12,-31.6,.92,2.11)
 wr(C/'mix2.json',rec)
 sf.write(C/'restored2.wav',arr,48000,subtype='FLOAT')
 mux(2,count,'picture2.mp4','restored2.wav')
if __name__=='__main__':
 prep()
 if 'mix'not in sys.argv:picture()
 sound()
