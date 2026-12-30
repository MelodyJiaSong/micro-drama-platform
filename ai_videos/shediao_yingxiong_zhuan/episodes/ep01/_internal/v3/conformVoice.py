"""把演员已回收的干声剪到三剪。用停顿、抬头和接话的余量容纳表演，禁止按镜长等比拉慢。"""
from placeVoice import *
from scipy.signal import sosfilt,butter
from scipy.ndimage import uniform_filter1d
from collections import defaultdict
A0=A
def lin(db):return 10**(.05*db)
def db(v):return float(20*np.log10(max(1e-9,float(v))))
def cross(w,z,r=.009):
 n=min(len(w)//3,len(z)//3,round(A*r))
 if n<2:return np.r_[w,z]
 x=np.linspace(0,1,n,dtype=np.float32)
 return np.r_[w[:-n],w[-n:]*np.cos(x*1.570796)+z[:n]*np.sin(x*1.570796),z[n:]]
def active(x):
 # numerical metering only
 w=x[:len(x)//1200*1200].reshape(-1,1200)
 energy=np.sqrt(np.mean(w**2,axis=1)+1e-14)
 cutoff=np.maximum(.0008,max(energy)*.0563)
 voiced=energy[energy>cutoff]
 return (db(np.quantile(voiced,.78)) if len(voiced)else -99,db(max(energy)),db(np.max(abs(x))))
@functools.lru_cache(12)
def source(k):
 t=get(Z/(k+'.json'));p=R/t['source']['file']
 assert sha(p)==t['source']['sha256']and t['cast']==sha(K/k/'slate.json')
 assert sha(C/'qc'/('record'+k)/'scribe.json')==t['transcript']
 a=read_audio(p).mean(axis=1)
 return t,a
def trim(k,id,plan):
 t,x=source(k);e=next(e for e in t['edits']if e['id']==id);assert e['usable']
 start,end=e['open'],e['shut'];left=e['before'];right=e['after']
 bounds=e['chars']
 # The final 啊 belongs to the first question, not to the next speaker's reply.
 if k=='d004':
  if id=='a05_1':end=2.64;right=3.44
  if id=='a06_2':bounds=bounds[1:];start=3.44;left=2.64
 if plan.get('cut'):
  start,end,left,right=plan['cut']
  bounds=[b for b in bounds if b[1]>=start-.04 and b[2]<=end+.05]
 pad=plan.get('breath',.225)
 if id in ('f15_1','c34_1','a02_1','b14_1','c38_1'):pad=max(.57,pad)
 last=len(x)/A
 l=0. if not left and start<=pad+.14 else start-min(max(.0,start-left)*.49,pad)
 r=last if right>=last-.07 and end>last-.352 else end+min(max(.0,right-end)*.49,.248)
 l=max(l,0);r=min(r,last)
 # Preserve a quiet run at a stop. Compress only the middle part, never the sound of the consonant.
 keep=round(.008*A);low=round(A*l);high=round(A*r)
 inx=x[low:high].copy()
 assert len(inx)>.06*A,(k,id,l,r)
 early=round(A*(start-l));late=round(A*(r-end));oldlen=len(inx)
 ratio=(end-start)/e['duration']
 nudge=plan.get('shift',0.)
 expected=e['duration']+plan.get('spare',.033)
 prefer=max(0.,end-start-expected*.985)
 quiet=[]
 ms=240
 vv=inx[:len(inx)//ms*ms].reshape(-1,ms)
 power=np.sqrt(np.mean(vv**2,axis=1)+1e-10)
 gate=min(.012,max(.002,float(np.percentile(power,89)*.023)))
 for first,second in zip(bounds,bounds[1:]):
  p=first[2];q=second[1]
  if q-p<.19:continue
  L=max(0,round((p-l+.013)*200));U=min(len(power),round((q-l-.019)*200))
  if U-L<18:continue
  still=power[L:U]<gate
  changes=np.flatnonzero(np.diff(np.r_[0,still.astype('i'),0]))
  blocks=[(L+a,L+b)for a,b in zip(changes[::2],changes[1::2])if b-a>19]
  if not blocks:continue
  i,j=max(blocks,key=lambda a:a[1]-a[0])
  capacity=min(j-i-6,(q-p)*200-32)
  if capacity<=4:continue
  quiet.append((i*ms,j*ms,int(capacity*ms),first[0]+second[0]))
 med=[]
 factor=min(1.,prefer*A/max(1,sum(x[2]for x in quiet)))
 for i,j,cap,place in reversed(quiet):
  skip=int(round(factor*cap))
  if skip<keep*2:continue
  center=(i+j)//2
  a=center-(skip-keep)//2;b=a+skip-keep
  inx=cross(inx[:a],inx[b:],keep/A)
  med.append([place,round((a+low)/A,4),round((b+low)/A,4),round(skip/A,4)])
 length=end-start-(oldlen-len(inx))/A
 speed=max(1.,length/expected)
 if speed<1.022:speed=1.
 speed=min(plan.get('limit',1.135),speed)
 if plan.get('pace'):speed=plan['pace']
 def stretch(a,s):
  cmd=['ffmpeg','-nostdin','-v','error','-f','f32le','-ar',str(A),'-ac','1','-i','pipe:0','-af',f'atempo={s:.7f}','-ar',str(A),'-ac','1','-f','f32le','pipe:1']
  pad=round(A*.053)
  data=np.pad(a,(0,pad)).astype('f').tobytes()
  out=np.frombuffer(sp.check_output(cmd,input=data),dtype='<f4').copy()
  return out[:round(len(a)/s)]
 if speed!=1:inx=stretch(inx,speed)
 real=len(inx)/oldlen;actual=length/speed
 early=int(early/speed);late=max(0,int(late/speed))
 rmp=max(180,min(2760,round(early*.57)))
 drp=max(172,min(3520,round(late*.66)))
 inx[:rmp]*=np.linspace(0,1,rmp)**.91
 inx[-drp:]*=np.linspace(1,0,drp)**.8
 off=(e['duration']-actual)*(.5 if actual>e['duration']else .35)
 off=max(-.18,min(.29,off))+nudge
 begin=round((lines[id]['enter']/24+off)*A)-early
 info=dict(id=id,take=k,input=t['source']['sha256'],audio=t['source']['file'],source_in=l,source_out=r,edl=list(reversed(med)),tempo=round(speed,6),duration=round(len(inx)/A,5),position=begin,first_word=round((begin+early)/A,6),last_word=round((begin+early)/A+actual,6),error=round(max(0,actual-e['duration']),5),asr=e['diff'])
 return inx,info
def panroom(x):
 room=sids[x['sid']]
 loc=room['actors'].get(str(x['who']),[0,0]);eye=room['eye'];aim=room['at']
 ax=np.array([aim[1]-eye[1],eye[0]-aim[0]]);ax/=max(.1,np.linalg.norm(ax))
 pan=float(np.clip(np.sum(ax*(np.array(loc[:2])-aim[:2]))*.133,-.158,.158))
 d=math.dist(eye[:2],loc[:2])
 stage=room['place']
 return pan,d,stage
# Delays are copies of the recorded voice, each filtered and attenuated. This is a dialogue effects return, not new audio.
rooms={
 'inn':(.068,18,27,43,69,122,183),'last':(.052,22,37,61,71,136,181),'bed':(.041,19,31,54,81,125),'guo':(.053,21,31,48,84,139),
 'shed':(.061,16,28,41,72,99,144),'deal':(.046,13,21,34,68,94,135),'home':(.063,16,26,37,61,94,141),
 'stop':(.054,17,24,45,72,108,167),'shut':(.062,23,36,63,99,152),'raid':(.047,46,88,126,207,346),
 'bank':(.035,71,106,173,316),'snow':(.033,61,122,232,343),'yard':(.048,43,87,165,241),
 'grove':(.027,54,92,177),'pine':(.037,44,128,151,246),'turn':(.033,63,122,176,298),'road':(.039,61,117,153,271)}
def group(ids,plan,target,dry=False):
 first=min(lines[id]['enter']for id in ids)/24;end=max(lines[id]['exit']for id in ids)/24
 region=round(max(0,first-1.)*A);length=round(min(T/A,end+1.2)*A)-region
 mix=np.zeros((length,2),'f');dryL=np.zeros_like(mix);records=[]
 for id in ids:
  x=lines[id];k=plan[id]['take'];options=plan[id]
  v,r=trim(k,id,options)
  pan,d,stage=panroom(x)
  pan=options.get('pan',pan)
  level=options.get('level',0.)-.39*max(-.7,min(2.9,d-1.73))
  # Match actor lines using speech-active 25 ms windows; retain the difference between a whisper, a call and a shout.
  highpass=89 if x['who']in(5,6)else 69
  v=sosfilt(butter(2,highpass,'highpass',fs=A,output='sos'),v).astype('f')
  body=sosfilt(butter(2,255,'lowpass',fs=A,output='sos'),v)
  edge=sosfilt(butter(2,[1350,3650],'bandpass',fs=A,output='sos'),v)
  v+=-.071*body+.053*edge
  before=active(v)
  adj=level-16.65-before[0]
  v*=lin(adj)
  # Soft limit only the tallest peaks
  def soften(y):
   a=np.abs(y)
   return np.where(a<.633,y,np.sign(y)*(.633+.238*np.tanh((a-.633)/.238)))
  v=soften(v);r.update(meter=before,gain=round(adj,2),pan=round(pan,3),place=stage,distance=round(d,3),final=active(v))
  start=r['position']-region
  amps=(np.array([1-pan,1+pan])**.5).astype('f')
  dryL[start:start+len(v)]+=v[:,None]*amps
  send,*taps=rooms.get(stage,(.031,47,81,138,206))
  send*=min(1.08,max(.66,(d+1.8)*.255))*options.get('space',1.)
  band=sosfilt(butter(2,[160,4100],'bandpass',fs=A,output='sos'),v).astype('f')
  for index,ms in enumerate(taps):
   side=[.51,1.]if index%2==0 else [1.,.47]
   s=start+round(ms*A/1000)
   for chan,a in enumerate(side):
    off=s+int(chan*(21-index*9))
    count=min(len(v),len(mix)-off)
    mix[off:off+count,chan]+=band[:count]*send*a*(.71**index)
  r.update(samples=len(v),roomGain=round(send,5));records.append(r)
 mix+=dryL
 if target:
  target.mkdir(parents=True,exist_ok=True)
  edit_wav(mix,target/'dialogue.wav')
  if dry:edit_wav(dryL,target/'direct.wav')
  dump(target/'alignment.json',dict(rate=A,position=region,samples=length,lines=records))
 return region,mix,records
def selections():
 return get(V/'supervision.json')
def default(x,notes):
 n=int(x['slate'][1:])
 take='d%03d'%n
 code=notes.get('slates',{}).get(str(n),take)
 result={'take':code}
 result.update(notes.get('cues',{}).get(x['id'],{}))
 return result
def ordering(notes):
 return {x['id']:default(x,notes)for x in pl}
def errors(recs):
 prev=None;bad=0
 for e in sorted(recs,key=lambda r:r['first_word']):
  if e['error']>.053 or prev and e['first_word']<prev['last_word']+.067 or e['final'][2]<-19 or e['tempo']>1.129:
   msg=round(e['first_word']-prev['last_word'],4)if prev else '-'
   print('复听窗口',e['take'],e['id'],e['error'],e['tempo'],msg,' '.join(lines[e['id']]['words'].split())[:17],flush=True)
   bad+=1
  prev=e
 return bad
def monitor(h,n):
 notes=selections();plan=ordering(notes)
 ids=[x['id']for x in pl if x['part']==f's{n}']
 r,m,z=group(ids,plan,C/h/f's{n}',True)
 reg=[q for q in sids.values()if q['scene']==f's{n}']
 begin=min(q['frame']for q in reg)*2000;end=max(q['frame']+q['frames']for q in reg)*2000
 audio=read_audio(C/'mixE/mix.wav',begin/A,(end-begin)/A)
 contents=np.zeros((len(audio),2),'f')
 s=max(0,r-begin);f=max(0,begin-r)
 zlen=min(len(contents)-s,len(m)-f);contents[s:s+zlen]=m[f:f+zlen]
 both=preview(contents,audio)
 edit_wav(both,C/h/f's{n}'/'play.wav')
 for e in z:print(e['id'],e['take'],round(e['first_word']-begin/A,2),round(e['last_word']-begin/A,2),e['tempo'],e['edl'],round(e['final'][0],2))
 errors(z)
 print('PEAK',db(getpeak(both)),flush=True)
def preview(d,b):
 z=len(d)//480
 r=np.sqrt(np.mean(d[:z*480].reshape(z,-1)**2,axis=1)+1e-9)
 from scipy.ndimage import maximum_filter1d
 duck=uniform_filter1d(maximum_filter1d(np.clip((r-.005)*21,0,1.),68,origin=9),38)
 envelope=np.interp(np.arange(len(b)),np.arange(z)*480,duck).astype('f')
 return (.932*d+b*(.951-.427*envelope)[:,None])*.85
if __name__=='__main__':
 for n in sys.argv[2:]:monitor(sys.argv[1],int(n))
