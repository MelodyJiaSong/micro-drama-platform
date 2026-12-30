"""现有录音的剪辑单。照成片帧索引，环境声延伸至下场之前或之后；声音来自带授权回执的既有素材。没有新音合成。"""
from ears import *
from score_mix import ff,loud
from collections import defaultdict
import functools
from scipy.signal import butter,sosfilt,resample_poly
M=selections()
cuts=get(V/'timeline.json'); qsid={q['sid']:q for q in cuts}
N=cuts[-1]['frame']+cuts[-1]['frames'];assert N==18025 and A%24==0
frames=N*(A//24);duration=N/24;start={k:q['frame']/24 for k,q in qsid.items()};start['end']=duration
DUB=E/'cue/_internal/v3/mix';DUB.mkdir(exist_ok=True,parents=True)
@functools.lru_cache(None)
def src(k):
 m=M[k];p=R/m['file']
 assert m['sha256']==sha(p) and m['rate']>=16000,(k,m['rate'])
 return read_audio(p)
def gain(db):return 10**(db*.05)
def db(x):return round(20*math.log10(x+1e-12),2)
def fades(length,rise,fall):
 win=np.ones(length,'f')
 for q,b in ((win,rise),(win[::-1],fall)):
  amount=min(round(A*b),len(q)//2)
  if amount:q[:amount]*=np.sin(np.linspace(0,math.pi/2,amount,dtype='f'))
 return win
def panit(w,p):
 if isinstance(p,tuple):
  el=np.linspace(*p,len(w),dtype='f');w[:,0]*=np.sqrt(1-el);w[:,1]*=np.sqrt(1+el)
 elif p:
  w[:,0]*=(1-p)**.5;w[:,1]*=(1+p)**.5
def rateshift(a,speed):
 if speed==1:return a
 if len(a)>A*35:raise ValueError('avoid long stretch')
 return resample_poly(a,100,round(speed*100),axis=0)
def filterit(w,hz,lo=37):
 if not hz and not lo:return w
 if hz>0:sos=butter(2,(lo,hz),'bandpass',fs=A,output='sos')
 else:sos=butter(2,lo,'highpass',fs=A,output='sos')
 return sosfilt(sos,w,axis=0).astype('f')
events=[];tracks={}
def lay(role,kind,clip,sid,offset,at,ln,level,p=0,speed=1,ii=.008,oo=.045,hz=0,lo=37):
 target=start[sid]+offset;f=round(target*A)
 if f<0:raise ValueError((role,sid,f))
 file=src(clip);x=round(at*A);dur=round(ln*A)
 part=file[x:x+dur]
 if not len(part) or len(part)<dur-A*.13:raise ValueError((sid,clip,at,ln,len(file)/A))
 w=rateshift(part,speed)
 w=filterit(w,hz,lo)[:frames-f].copy()
 w*=fades(len(w),ii,oo)[:,None]
 peak=getpeak(w);power=volume(w)
 active=role=='spot'
 if peak<1e-5:raise ValueError((clip,at,'静音'))
 if active:
  # Impulses referenced to peak dBFS, then constrained by short RMS.
  mult=min(gain(level)/peak,gain(level-7.1)/max(power))
 else:
  mult=min(gain(level)/float(np.sqrt(np.mean(power**2))),gain(-17)/peak)
 if mult>100:print('高增益，复查',sid,clip,round(at,2),round(db(mult)),flush=True)
 w*=mult;panit(w,p)
 tracks[role][f:f+len(w)]+=w
 events.append(dict(index=len(events)+1,layer=role,cue=kind,tag=sid,time=round(f/A,6),frame=round(f*24/A),samples=[f,len(w)],level=level,trim=db(mult),peak=db(float(getpeak(w))),file=clip,source=[round(at,6),len(part)/A],speed=speed,fades=[ii,oo],pan=p,band=[lo,hz]))
def env(tag,key,first,until,x,rms,pre=0,post=0,pan=0,fadein=.55,fadeout=.72,hz=0,low=44):
 a=start[first]-pre;b=start[until]+post;full=len(src(key))/A
 while a<b-.012:
  left=min(b-a,full-x-.04)
  if left<min(4,b-a):x=.38;continue
  lay('field',tag,key,first,a-start[first],x,left,rms,pan,1,fadein,fadeout,hz,low)
  if b-a-left<.012:break
  x=.32;a+=left-fadeout;fadein=fadeout
# libraries point to performances / individual ranges of recorded takes, never sound labels alone
B={
 '竹板':('woodpole',.026,.38,1.06,10000),'木':('woodpole',1.21,.41,.78,5200),'木闷':('woodpole',1.78,.53,.57,3500),
 '拍案':('debris',.48,.43,.74,3600),'板落':('debris',.98,1.54,.75,3500),'竹跌':('piece',.31,.84,.82,7100),
 '杯触':('cutlery',.426,.374,.86,8100),'杯落':('cutlery',.834,.549,.78,6400),'杯响':('pottery',.0,1.37,.88,8000),
 '瓷响':('shatter',.094,.536,1.08,7100),'锅':('cabinet',36.91,1.44,.95,3800),
 '金':('chime',.247,1.54,.71,9100),'刃':('cabinet',53.09,.88,.82,8700),'亮剑':('cabinet',13.974,.971,1.05,7800),
 '碰铁':('metalpot',44.064,.59,.57,7200),'划':('pickup',1.31,.65,.83,6500),'擦':('clips',7.23,.79,.64,6600),
 '撞':('heavy',.00,.38,.85,4800),'闷':('heavy',.013,.36,.58,1900),'跌地':('purse',35.33,.60,.86,3500),
 '震':('metal',.28,.85,.72,2400),'断':('broken',24.37,.62,.92,6100),'折':('breakstick',.187,.51,.74,7200),
 '落枝':('snap',.06,.62,1,9600),'弦':('breakstick',1.67,.56,1.12,10000),'箭羽':('rope',5.20,.59,1.56,10100),
 '拂袖':('rope',12.03,.86,1.12,8400),'掠':('rope',5.219,.658,.84,6300),'挥':('rope',6.847,.723,.82,6300),
 '衣料':('rope',12.55,.58,.87,3400),'擦身':('rope',16.96,.87,.88,4800),'拖':('forest',11.59,.9,.65,2900),
 '提':('pickup',.04,.89,.89,5900),'布包':('pickup',.72,.85,.95,4000),'书':('page',.62,1.84,.97,7700),
 '纸':('cover',34.08,.919,1.05,9100),'袋':('purse',36.35,1.37,.89,6100),'扯':('rope',13.2,1.05,.61,5200),
 '兵甲':('chain',12.03,1.27,.97,5600),'单甲':('chain',5.337,.756,.83,4900),'铁坠':('chain',21.84,.93,.82,7400),
 '铜':('cast',.772,.669,.93,8300),'钱袋':('coins',.846,1.827,.92,7500),'碰银':('coins',1.27,.609,.67,5600),
 '钥匙':('clothrustle',43.8,1.2,.72,7000),'银落':('cast',1.764,.703,.72,7900),'银响':('bag',41.5,.878,.8,8000),
 '敲门':('knock',4.398,1.09,.92,7000),'拍门':('handle',.18,.78,.686,3900),
 '转锁':('bolt',19.96,.972,1,6800),'推门':('creakwood',5.58,1.964,.82,2900),'合门':('creakwood',6.787,.966,.846,3950),
 '开门':('shut',.153,1.776,.94,3900),'门闩':('crash',3.69,.871,.83,6100),'栅':('oldhinge',1.57,.87,.75,3000),
 '倒酒':('pouring',3.114,1.815,.956,8300),'倒汤':('pouring',10.298,1.814,.913,5600),
 '咽':('drink',3.108,.805,.87,4300),'溅':('water',9.18,.803,.95,5900),'一点水':('river',2.306,.98,1.09,7500),
 '远鸡':('cluck',1.776,2.76,.97,5700),'鸡叫':('alarmhen',2.13,1.947,1,7800),'鸡动':('cluck',8.64,1.689,1,8100),
 '枝头':('hoof',84.91,1.84,.933,7900),'雀':('hoof',70.55,1.68,1,6800),
 '踩':('dirtstep',3.911,.571,1,8900),'雪步':('forest',11.74,.71,.868,3800),'后步':('night',6.51,.617,.96,5100),
 '进步':('night',27.5,.55,1.16,5800),'急停':('forest',6.902,.803,1.065,4000),'碎叶':('night',22.41,.76,.92,7200),
 '快步':('dirtstep',.88,2.366,1.59,5100),'雪擦':('night',8.536,.88,.86,3500),'投沙':('broken',43.908,1.22,.66,2300),
 '马鼻':('hoof',12.08,1.291,.949,5100),'鼻气':('hoof',50.37,1.73,.91,5500),
 '嘶':('hoof',.41,2.38,1,7700),'惊嘶':('hoof',146.9,2.577,.92,8200),'短鸣':('hoof',165.435,1.641,.86,7900),
 '远骑':('hoof',72.883,3.783,1,4800),'路马':('hoof',157.12,2.982,1.04,4700),'轻骑':('fleet',12.73,3.086,.887,4700),
 '过马':('fleet',6.03,5.78,1.085,6500),'近骑':('fleet',7.84,2.644,.933,7900),'跑马':('fleet',3.05,3.836,.877,4700),
 '来骑':('fleet',.314,8.761,1,4600),'马去':('fleet',9.36,8.5,1.025,4600),
 '马停':('fleet',13.902,1.9,.708,4900),'远蹄':('fleet',15.35,4.695,.855,2600),
 '失蹄':('fleet',9.26,.801,.816,4800),'火苗':('hot',24.606,1.39,.91,5700),'雨雷':('spring',7.46,4.686,.93,1400)}
def spot(q,t,k,lev,p=0,spd=1):
 r=B[k];tag,head,span,s,high=r;fade=.083 if tag in ('hoof','fleet','hot','spring')else .004
 lay('spot',k,tag,q,t,head,span,lev,p,s*spd,fade,min(span*.34,.388 if span>1.1 else .098),high,55)
def do_spots(block):
 for ln in block.strip().splitlines():
  if not ln.strip()or ln.startswith('#'):continue
  sid,*bits=ln.strip().split();assert sid in start,sid
  for word in bits:
   vals=word.split('/');time,name,level=vals[:3];balance=vals[3]if len(vals)>3 else '0'
   if '~'in balance:p=tuple(map(float,balance.split('~')))
   else:p=float(balance)
   spd=float(vals[4])if len(vals)>4 else 1
   spot(sid,float(time),name,float(level),p,spd)
def make_field():
 # Geography leads the picture. In the flight the sound of the same troupe travels to the opposite side of the frame.
 env('江岸','river','a01','a10',5,-34,post=.63,pan=-.29,fadein=.168)
 env('河边风','leaf','a01','a21',3,-43,post=.4,hz=5100)
 env('酒铺门外','water','a10','a21',16,-44,.35,.21,.33,hz=1750)
 env('炉火','hot','a11','a20',1,-45,.29,0,.1,hz=4900,low=79)
 env('院墙风','leaf','a21','a27',82,-37,.29,.44,0,.6,.65,8100)
 env('院虫','bugs','a21','a27',2.3,-48,0,0,.19,.6,.84,10400)
 env('密林','wood','a27','a41',41,-37,.73,.21,-.08,.74,.8,6300)
 env('虫鸣','bugs','a27','a30',4,-39,.49,.05,.31,.52,.25)
 env('复起','bugs','a34','b01',.79,-44,.09,-.19,-.21,2.33,.37)
 env('风雪','cold','b01','b06',20,-33,.61,.38,-.17,.56,1.58,4900)
 env('隔窗','inside','b03','b09',.3,-42,0,.36,.22,hz=1700)
 env('暖炉','hot','b06','b09',17,-38,.21,.48,.19,.4,.5,5500,150)
 env('院前积雪','wood','b09','b13',26,-37,.49,.54,-.11,.47,.53,3300)
 env('塞风','cold','b09','b13',.67,-33,.7,.24,.22,.64,.37,4700)
 env('桌前','inside','b13','b20',21,-43,.17,.14,-.17)
 env('炉上酒','hot','b13','b20',3,-38,.11,.21,.26,.7,.35,7600,120)
 env('院中雪','cold','b20','b29',36,-34,.33,.25,.07,.25,.4,4600)
 env('深巷','wood','b20','b29',54,-41,.35,.45,-.37,.3,.48,3900)
 env('解剑后','inside','b29','c01',33,-40,.2,.12,-.1)
 env('酒炉','hot','b29','b32',9,-41,0,0,.1,.21,.35,4500,96)
 env('屋前劲风','wood','c01','c13',17,-36,.58,.3,-.02,.36,.42,3400)
 env('内室','inside','c13','c21',.7,-43,.16,.42,.23,.34,.58)
 env('取名时','hot','c14','c20',.03,-43,0,0,-.14,.57,.44,4300,159)
 env('离去','cold','c21','c22',62,-33,.4,.49,-.36,.33,.41,3400)
 env('邻宅','inside','c22','c27',5,-43,.07,.41,.21,.42,.54,1700)
 env('后院','cold','c27','c34',54,-34,.46,.54,-.13,.6,.5,4700)
 env('林风','wood','c28','c31',30,-42,.14,.84,.25,.3,1.4,5600)
 env('柴门背风','inside','c34','c40',22,-37,.31,.53,0,.3,.44,2200)
 env('雪止','leaf','c39','c41',15,-37,.24,.51,-.24,.69,.29,5100)
 env('早饭','hot','c41','d04',5,-43,.18,.02,.16,.33,.66,5800,160)
 env('雨夜','windrain','d04','d09',19,-39,.51,.59,.31,.57,.57,5100)
 env('堂中','inside','d09','d13',53,-38,.25,.33,-.13,.31,.43,5400)
 env('屋前','wood','d11','d12',97,-35,.26,.42,.08,.31,.46,3900)
 env('火夜','wood','d13','d35',42,-35,.11,.29,.08,.33,.72,4900)
 env('火近左檐','hot','d13','d28',9,-31,.11,.8,-.35,.35,1.8,9600,60)
 env('火至右檐','hot','d15','d35',.47,-34,.36,.77,.36,.48,1.5,6400,81)
 env('火远人静','hot','d35','e01',11,-43,.62,.37,.1,.88,.92,4500,84)
 env('岔口风','leaf','e01','e09',31,-39,.33,.26,-.26,.47,.38,5800)
 env('柳林','wood','e09','e23',62,-36,.36,.15,.16,.45,.52,6400)
 env('陌生客店','inside','e23','e30',38,-43,.12,.02,-.37,.56,.36,1640)
 env('门帘漏风','leaf','e31','f03',104,-44,.14,.38,.38,.58,.44,1600)
 env('草铺风声','inside','f03','f08',47,-40,.21,.74,-.12,.54,.64,1400)
 env('江边','river','f08','f14',14,-36,.51,.24,-.27,.51,.4,4800)
 env('堤柳','leaf','f08','f15',2.6,-41,.34,.34,.17,.52,.76,7300)
 env('嘉兴窗外','water','f15','end',6,-44,.31,0,.15,.67,1.75,2100)

def cueGain(w,t,db,h=.11,pad=.12):
 lo=max(0,round((t-h)*A));end=min(len(w),round((t+pad)*A))
 return lo,end
def smooth(anchors):
 pts=sorted(anchors.items());tmp=np.zeros(frames,'f')
 assert min(anchors)==0 and max(anchors)==duration
 for (a,db0),(b,db1)in zip(pts,pts[1:]):
  lo,hi=round(a*A),round(b*A)
  tmp[lo:hi]=np.linspace(gain(db0),gain(db1),hi-lo,dtype='f')
 return tmp
def render():
 print('开场',frames,duration,flush=True)
 tracks.update({k:np.zeros((frames,2),'f')for k in ('spot','field')})
 make_field()
 print('环境入',len(events),flush=True)
 do_spots((V/'spot.txt').read_text('utf8'))
 events.sort(key=lambda r:r['time']);used=sorted(set(q['file']for q in events));print('用音',len(used),'剪辑',len(events),flush=True)
 dump(DUB/'sources.json',{k:M[k]for k in used})
 dump(DUB/'edits.json',events)
 for k in tracks:
  peak=getpeak(tracks[k]);print('轨道',k,db(float(peak)),flush=True)
  assert peak<1.
  edit_wav(tracks[k],DUB/(k+'.wav'))
  print('轨',loud(DUB/(k+'.wav'),k+'-loud')['input_i'],flush=True)
 # Use original music premix before AAC, not a lossy retranscode. Equal-power spotlight fades at key actions.
 music=read_audio(V/'bed.wav')
 assert len(music)==frames
 anchors={0:-1.9,duration:-11.7}
 for sid,before,base,hold,target,after in [
  ('a02',.43,-2.54,.63,-4.66,.62),('a05',.43,-2.73,.95,-4.27,.88),('a13',.94,-2.75,1.93,-4.09,1.25),
  ('a18',.73,-2.31,1.16,-5.9,.68),('a28',.51,-2.45,.57,-6.39,1.2),('a31',.45,-2.35,2.78,-4.43,.62),
  ('b01',.82,-2.39,1.94,-5.81,.72),('b16',.33,-2.36,1.64,-7.47,.78),('b24',.65,-2.5,.89,-8.72,.75),
  ('c01',1.29,-2.6,6.81,-5.27,.99),('c12',.8,-1.9,1.98,-3.35,.57),('c19',.55,-2.37,2.8,-5.31,1.38),
  ('c31',.55,-2.31,2.1,-3.43,.56),('c35',.45,-2.33,1.6,-4.69,.96),('c40',1.02,-1.94,1.67,-6.03,.82),
  ('d04',.79,-2.39,1.32,-5.94,1.01),('d09',1.03,-2.46,3.7,-5.31,1.01),('d13',.59,-2.4,1.9,-4.13,.67),
  ('d25',.61,-2.06,2.35,-5.43,1.2),('d30',.85,-2.19,1.99,-6.68,1.11),('d37',1.3,-1.9,2.45,-4.24,.6),
  ('e14',.43,-2.16,4.36,-3.78,.45),('e16',.39,-2.87,1.44,-8.6,1.08),('e22',1.18,-2.1,2.67,-6.47,1.12),
  ('e30',.64,-2,2.11,-5.71,1.16),('e36',.6,-2.43,2.3,-5.15,.86),('f06',.91,-2.34,2.38,-4.77,.79),
  ('f12',1.41,-2.17,2,-3.18,.9),('f20',.75,-2.8,2.21,-7.93,.82)]:
  t=start[sid]
  anchors.update({t-before:base,t:target,t+hold:target,t+hold+after:base})
 dump(DUB/'music.automation.json',sorted(anchors.items()))
 total=tracks['spot']+tracks['field']
 total+=music*smooth(anchors)[:,None]
 print('混音峰',db(float(getpeak(total))),flush=True)
 # Allow ample space between the mix and digital full scale before measuring loudness.
 edit_wav(total*.70,DUB/'premix.wav')
 meters=loud(DUB/'premix.wav','field-mix0')
 change=min(-2.43-float(meters['input_tp']),-21.15-float(meters['input_i']))
 ff('-i',DUB/'premix.wav','-af',f'volume={change:.3f}dB,afade=t=in:d=0.103,afade=t=out:st={duration-.45:.8f}:d=0.442','-ar',48000,'-c:a','pcm_s24le',DUB/'mix.wav')
 ff('-i',DUB/'mix.wav','-c:a','aac','-b:a','288k','-movflags','+faststart',V/'soundtrack.m4a')
 final=loud(V/'soundtrack.m4a','field-mix')
 check=read_audio(V/'soundtrack.m4a');assert frames<=len(check)<frames+2049,(frames,len(check))
 assert float(final['input_tp'])< -1.79 and -24<float(final['input_i'])< -19.6
 dump(DUB/'binding.json',dict(files={rel(p):sha(p) for p in [V/'fields.py',V/'spot.txt',V/'bed.wav',V/'timeline.json',DUB/'sources.json',DUB/'edits.json',DUB/'music.automation.json',DUB/'field.wav',DUB/'spot.wav',DUB/'premix.wav',DUB/'mix.wav',V/'soundtrack.m4a']},index=sha(V/'voices.json'),voices=0,foley=len(events),used=len(used),sampleCount=frames,rate=A,channels=2,meter=final))
 print('OK',sha(V/'soundtrack.m4a'),flush=True)
if __name__=='__main__':render()