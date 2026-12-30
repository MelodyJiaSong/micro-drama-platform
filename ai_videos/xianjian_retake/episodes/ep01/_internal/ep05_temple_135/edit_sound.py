"""Edit only local, supplied takes. This is a mix, never a synthesis, transcription or music reconstruction."""
from timeline import *
import wave, subprocess, numpy as np
from functools import lru_cache
from stage import T
SR=48000
N=int(SR*END)
CUE=Z/'sound'
AUX=E/'_internal'
GAME=D/'0_research/game_capture/_internal'
MUSIC={f['id']:f for f in get(D/'_internal/music/catalog.json')['tracks']}
mtrack=np.zeros((N,2),'f'); lines=np.zeros_like(mtrack);fx=np.zeros_like(mtrack)
events=[];matrix={};duck=np.ones(N,'f')
def samples(t):return int(round(SR*t))
def fade(q,sin,sout):
 n=min(len(q)//2,samples(sin));m=min(len(q)//2,samples(sout))
 if n:q[:n]*=np.linspace(0,1,n,dtype='f')[:,None]
 if m:q[-m:]*=np.linspace(1,0,m,dtype='f')[:,None]
def db(k):return 10.**(k/20.)
def loud(x):
 x=x.mean(1);n=480
 return np.sqrt(np.mean(x[:len(x)//n*n].reshape(-1,n)**2,axis=1)+1e-11)
@lru_cache(maxsize=30)
def load(path):
 matrix[path.as_posix()]=sha(path)
 return np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-threads','1','-i',str(path),'-vn','-ac','2','-ar',str(SR),'-f','f32le','pipe:1']),'<f4').reshape(-1,2)
def add(track,who,path,t,start,dur,target,fi=.015,fo=.042,pan=0,trim=False):
 y=load(path)
 if trim:
  lv=loud(y); good=np.flatnonzero(lv>max(.0001,np.quantile(lv,.96)*.033))
  start=max(0,(good[0]-9)/100.0)
  assert len(y)/SR>=start+dur-.045,who
 a=samples(t);i=samples(start)
 sample=y[i:i+min(samples(dur),len(track)-a)].copy()
 assert len(sample)>1000,(who,path)
 rms=np.quantile(loud(sample),.90)
 assert rms>1.e-6,who
 gain=min(db(target)/rms,db(-1.8)/max(.001,np.max(np.abs(sample))))
 sample*=gain
 sample[:,0]*=np.sqrt(1-pan);sample[:,1]*=np.sqrt(1+pan)
 fade(sample,fi,fo)
 track[a:a+len(sample)]+=sample
 events.append(dict(label=who,source=path.as_posix(),inSec=float(start),outSec=float(start+len(sample)/SR),at=t,duration=len(sample)/SR,level=round(float(20*np.log10(gain)),2),pan=pan))
 return sample
def music(track,t,start,dur,db,up=.43,down=.54):
 m=MUSIC[track];path=Path(m['file']);assert sha(path)==m['sha256']
 add(mtrack,'实录独立声道 '+str(track).zfill(3),path,t,start,dur,db,up,down)
def mute(t,end,level=-8.,attack=.212,release=.396):
 a=max(0,samples(t-attack));b=samples(t);c=samples(end);d=min(N,samples(end+release))
 e=db(level);q=np.interp(np.arange(a,d),[a,b,c,d],[1,e,e,1])
 duck[a:d]=np.minimum(duck[a:d],q)
def dialogue():
 assert sha(ARC7['audio'])==SPEECH['output']
 for item in CUT:
  for q in item['dialogue']:
   name=q['track'];take=SPEECH['takes'][name];p=Path(take['path'])
   assert sha(p)==take['sha'] and take['speed']==1
   at=item['t']+q['startMs']/1000
   sec=take['seconds']
   pan={'李逍遥':-.07,'醉道士':.068,'白苗使者':.06}[q['actor']]
   # 058_2 contains one isolated tick after the silence following “来”. Trim just that tail.
   voiced=sec-.139 if name=='058_2' else sec
   sample=add(lines,name,p,at,0,voiced,-16.6 if not q['voiceOver'] else -18,.008,.058 if name=='058_2' else .021,pan,True)
   mute(at,at+sec,-9.3 if not q['voiceOver'] else -7.)
   if q['voiceOver']:
    # Only delayed room reflections of the same dialogue. No new speech.
    for dt,att in [(.09,.106),(.137,.069),(.211,.042),(.311,.017)]:
     a=samples(at+dt);lines[a:a+len(sample)]+=sample[:,::-1]*att
def effects():
 road=GAME/'G053/r01/sfx.mp3';bees=GAME/'G054/r01/sfx.mp3'
 step=AUX/'market_review/recut/tenth/steps.wav'
 gust=AUX/'island_v4/wind111/lift.wav'
 foley=E/'previews/g001_v1/_internal/stems/foley.wav'
 air=E/'previews/g001_g002_v2/_internal/stems/fx.wav'
 def hit(k,name,f,x,d,l=-24,pan=0,fi=.009,fo=.041):
  add(fx,name,f,k,x,d,l,fi,fo,pan)
 # Dry clips were auditioned separately. Keep vocal fight samples out.
 for i,p in enumerate([.29,.815,1.34,1.88,2.411,2.927]):
  hit(p,'土路步点',step,.263+.018*(i%3),.245+.014*(i%2),-33.4+i*.53-1.31*(i%2),.19-.062*i,.044,.065)
 for i,t in enumerate([4.62,6.22,6.965,7.892]):
  hit(t,'近蜂翅声',road,.644,.55,-32+i*2.35,.52-i*.27,.046,.082)
 hit(9.85,'拦路近掠',bees,15.17,.52,-26,.22,.041,.067)
 hit(11.49,'左侧错身',bees,15.18,.467,-25,-.55,.034,.072)
 hit(13.47,'横起木剑',gust,1.009,.459,-24,-.22,.06,.077)
 hit(15.612,'蜂巢落地',foley,8.218,.439,-24.5,0)
 hit(16.08,'回滚停住',foley,15.505,.22,-28,.15)
 hit(18.91,'草间停步',step,.30,.215,-32)
 hit(22.152,'转上山脊',step,.30,.215,-30.6)
 hit(24.5,'掠过树梢',air,7.318,1.47,-32,.37,.23,.4)
 # A bed cut from existing low wind. Dialogue in the court stays deliberately close.
 for j in range(7):
  hit(26.8+3.96*j,'檐下风底',air,8.205,4.824,-36-(j%3),0,.54,.72)
 hit(49.32,'道士跨下石沿',step,.295,.24,-30,.22)
 hit(50.068,'石沿下承重',foley,8.241,.426,-32,.10)
 for j in (0,1,2):
  hit(50.78+.51*j,'让出前坪',step,.297,.211,-32,-.22*j)
 def mark(k,*a):hit(MASTER+k,*a)
 mark(3.512,'起身带风',gust,1.012,.474,-25,.25,.048,.073)
 mark(5.468,'旋落',air,12.901,.944,-25,.2,.172,.146)
 mark(6.055,'双脚承重',foley,8.229,.539,-21.8)
 mark(9.008,'酒壶贴地',foley,15.497,.338,-24,.49)
 mark(9.283,'壶身回弹',step,.315,.172,-31,.48)
 mark(10.052,'首剑显锋',foley,59.014,.681,-28.6,-.01,.016,.192)
 for t in (11.903,12.781):mark(t,'剑尖横过前侧',gust,.975,.515,-22.5,-.15,.071,.075)
 mark(13.61,'剑光内聚',air,12.973,.868,-22,.01,.096,.26)
 for t,x in [(14.671,-.43),(15.405,.37)]:
  mark(t-.148,'腕力带出',gust,1.022,.452,-24.2,x,.033,.076)
  mark(t+.04,'裂痕触地',foley,8.254,.349,-23.2,x)
 mark(16.466,'分剑',foley,59.022,.582,-28.5,.09,.022,.195)
 mark(18.405,'阵心收空',air,13.088,.785,-24,.06,.056,.161)
 mute(MASTER+19.221,MASTER+19.592,-4,.118,.10)
 # Four leftward-moving banks, with a short, discrete contact at every hilt. No extra voices.
 for j in range(4):
  mark(19.694+j*.337,'落剑掠过',gust,1.032+j*.012,.359-j*.013,-28.8-j*.593,.61-.39*j,.074,.068)
 for slot,frame,k,x,z,pos in get(PARTIAL/HERO/'keyframes.json')['impacts']:
  mark(k,'落点 '+str(slot),foley,59.031+.007*(slot%3),.097,-36+(slot%5==1)*2.7,(pos-.5)*2.23,.006,.055)
 mark(22.616,'收向足下',air,12.967,.971,-25,-.08,.22,.225)
 mark(25.053,'翻身离剑',gust,1.016,.473,-24.2,-.34,.04,.09)
 mark(26.024,'送剑向左上',gust,1.027,.43,-26,-.46,.057,.083)
 mark(26.128,'再着地',foley,8.237,.432,-26,.06)
 mark(26.848,'顶上收剑',foley,59.044,.68,-31.3,.00,.019,.21)
 mark(28.545,'余气',air,8.672,3.78,-34.2,-.13,.61,.76)
 hit(CUT[15]['t']-.146,'上前拜师',step,.276,.236,-29,-.23)
 hit(CUT[16]['t']+1.2,'道士转身',step,.292,.23,-30,.11)
 hit(CUT[17]['t']+7.78,'天亮',air,7.101,1.23,-32,.05,.18,.2)
 hit(CUT[18]['t']-.761,'山道来人',step,1.416,1.44,-30.6,.21,.2,.27)
def save(path,x):
 path.parent.mkdir(parents=True,exist_ok=True)
 with wave.open(str(path),'wb') as w:
  w.setparams((2,2,SR,0,'NONE','none'));w.writeframes(np.rint(32767*np.clip(x,-1,1)).astype('<i2').tobytes())
def render():
 CUE.mkdir(exist_ok=True,parents=True);put(Z/'exposures.json',CUT)
 # Original, user-supplied recordings only. 086 plays in its recorded order in a single uninterrupted pass.
 music(36,0,0,9.626,-22,.34,.69)
 music(37,9.16,0,8.44,-22,.46,1.0)
 music(36,17.41,9.66,10.682,-24,.732,1.56)
 music(86,MASTER+3.08,0,48.837,-21.8,.36,1.32)
 music(70,CUT[18]['t']-.24,0,END-CUT[18]['t']+.24,-24.5,.854,1.45)
 dialogue(); effects()
 x=mtrack*duck[:,None]+lines+fx
 # Look-ahead peak limiter and loudness normalization on the combined, edited timeline.
 def master(x):
  raw=subprocess.run(['ffmpeg','-v','error','-nostdin','-threads','2','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','volume=1.1,alimiter=limit=0.843:attack=6:release=120:level=false:latency=1','-f','f32le','-'],input=x.astype('<f4').tobytes(),stdout=subprocess.PIPE,check=True).stdout
  out=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
  assert len(out)==N
  return out
 signal=master(x)
 save(CUE/'full.wav',signal)
 clip=signal[samples(MASTER):samples(MASTER+30)].copy();fade(clip,.069,.171);save(CUE/'lesson.wav',clip)
 put(CUE/'edit.json',dict(rate=SR,samples=N,inputs=matrix,clocks=events,sourceMix=sha(ARC7['audio']),outputs={n:sha(CUE/n) for n in ('full.wav','lesson.wav')}))
 print('Mix',END,MASTER,np.max(np.abs(signal)),len(events),len(matrix))
if __name__=='__main__':render()
