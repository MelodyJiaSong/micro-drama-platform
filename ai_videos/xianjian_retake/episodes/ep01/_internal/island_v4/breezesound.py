from breezecut import *
def voice_at(k):
 x=wav(str(getsource(k)))
 n=positions[k]['duration']*B*24
 assert abs(len(x)-n)<sr*.17
 if len(x)<n:x=np.pad(x,[(0,n-len(x)),(0,0)])
 return np.concatenate([edge(x[a*B:b*B],.037,.064) for a,b in window(k)])
def cuewords():
 words=rd(T/'head/voice.json')['subs']
 for k in keys:
  pos=positions[k]['first']/24
  words.extend([pos+a,pos+b,z]for a,b,z in speech(k))
 for a,b,txt in subs:words.append([a+3905/24,b+3905/24,'（心声）'+txt])
 seen=[];origin=master['items']
 for x in origin:
  txt=x.get('subtitle','');s=int(x['chapter'][1:])
  if not txt or s<34 or (s>=38 and not txt.startswith('（心声）')):continue
  if seen and txt in seen[-1][-1] and x['t']<=seen[-1][1]+.05:
   seen[-1][1]=x['end'];continue
  seen.append([x['t'],x['end'],txt])
 for a,b,txt in seen:
  if txt.startswith('拿这柄'):a,b=219.40,223.26
  if txt.startswith('我绝不会'):a,b=364.35,368.08
  if txt.startswith('通路自然'):a,b=457.13,458.94
  mid=(a+b)/2;half=min((b-a)/2,.45+len(norm(txt))*.142)
  if b-a>2*half:a,b=mid-half,mid+half
  for prefix,l,r in [('（心声）止血草',553.67,557.08),('（心声）怎么又绕',557.30,560.06),('（心声）糟了，她一定',607.07,609.60),('（心声）怎么打雷',627.69,629.25)]:
   if txt.startswith(prefix):a,b=l,r
  words.append([a,b,txt])
 words.sort()
 result=[]
 for j,(a,b,z)in enumerate(words):
  b=max(b,a+min(4,max(.96,len(norm(z))*.16)))
  if j+1<len(words):b=min(b,words[j+1][0]-.046)
  if b<=a+.19:print('cue overlap',a,b,z);continue
  result.append([a,b,z])
 save(cut/'cues.json',result)
 captions('full45',result)
 shutil.copy2(W/'full45.ass',cut/'zh.ass')
 return result
def mix():
 total=17594*B
 music,s=sf.read(T/'underscore.wav',dtype='float32')
 assert len(music)==total and s==sr
 head,s=sf.read(T/'head/direct.wav',dtype='float32');assert len(head)==3905*B
 direct=np.zeros_like(music);direct[:len(head)]=head
 history=[]
 def at(x,t,db=None,duck=.0):
  start=round(t*sr);buf=direct[start:start+len(x)]
  if duck:buf*=1-duck*edge(np.ones((len(buf),1),'f'),.082,.215)
  buf+=x[:len(buf)]*(gain(x,db)if db!=None else 1)
 def aside(x,t,db,l=.03,r=.125,duck=.0):at(edge(x,l,r),t,db,duck)
 for k in keys:
  q=positions[k];x=voice_at(k);at0=q['first']/24;assert len(x)==(q['last']-q['first'])*B
  speak=bool(speech(k))
  db=-17.8 if speak else -25.6 if q['scene']in (34,35,36,37,38) else -22.9
  if k=='ep1_s31_st2':db=-32
  if k=='ep1_s31_st5':db=-27
  if k=='ep1_s27_st9':db=-24
  if k=='ep1_s40_g1':
   x[:int(8.65*sr)]*=.25
   x[int(8.65*sr):int(9.10*sr)]*=np.linspace(.25,1,int(9.1*sr)-int(8.65*sr))[:,None]
  db=notes().get(k,{}).get('db',db)
  at(x,at0,db)
  history.append((k,q['first'],q['last'],window(k),db))
 # The three recollections are pulled from the matching original production sound, without any guide music.
 for src,t,d in [(103.5,219.40,3.86),(80.79,364.35,3.74),(107.68,457.13,1.64)]:
  x=head[round(src*sr):round((src+d)*sr)].copy()
  wet=np.zeros((len(x)+8240,2),'f');wet[:len(x)]+=x
  wet[4930:4930+len(x)]+=.147*x;wet[8240:]+=.095*x
  aside(wet,t,-20,.036,.2,.67)
 # The original PAL sound stream carries 7 chase impacts, then the separate battle cast.
 storm=game/'_internal/game.wav';assert sha(storm)==rd(I/'reeds/audiolog.json')['game']
 x=wav(str(storm))[round(8.862*sr):round((8.862+9.03)*sr)]
 strike=rd(cut/'storm.json');first=positions['ep1_s40_g1']['first']
 hits=[first-14+i for i in strike['strike']]
 assert window('ep1_s40_g1')[0][0]==14
 for j,(frm,actual) in enumerate(zip(plan['hits'],hits)):
  end=plan['hits'][j+1] if j<6 else frm+17
  dur0=hits[j+1]-actual if j<6 else 19
  v=x[(frm-plan['hits'][0])*B:(min(frm+dur0,end)-plan['hits'][0])*B]
  aside(v,actual/24,-20 if j in [0,1,2,6] else -22,.003,min(len(v)/sr*.32,.09))
 # Light ambience underneath the cuts between woods, rocks and the peach grove.
 for k,off,t,d,db in [('31_g1',.36,161.52,2.82,-30.5),('38_g1',1.0,200.12,4.21,-31),('38_g1',2.25,544.7,3.7,-30),('38_g1',7.23,569.45,1.54,-26.4),('38_g1',2.75,573,2.16,-26),('38_g1',.23,623.8,3.31,-30),('38_g1',3.62,635.48,4.0,-31),('41_g1',1.34,665.67,2.93,-32),('42_g1',.25,685.88,2.68,-34)]:
  aside(wav(files[k])[round(off*sr):round((off+d)*sr)],t,db,.34,.55)
 voice=W/'performance/cuts.json'
 if voice.is_file():
  for (a,b,t),(p,u,n)in zip(subs,rd(voice),strict=True):
   assert n<b-a+.2
   aside(wav(p)[round(u*sr):round((u+n)*sr)],3905/24+a,-15,.015,.056,.7)
 save(cut/'mix.json',dict(parts=history,fightvoice=voice.exists(),score=sha(T/'underscore.wav'),game=sha(storm),thunder=hits))
 full=music+direct
 full[-sr:]*=np.linspace(1,0,sr)[:,None]
 assert np.isfinite(full).all()
 sf.write(cut/'live_mix.wav',full,sr,subtype='FLOAT')
 run(['-i','live_mix.wav','-af',f'loudnorm=I=-17.5:LRA=10:TP=-1.8,aresample=48000,apad,atrim=end_sample={total},asetpts=N/SR/TB','-c:a','aac','-b:a','224k','live.m4a'],cut)
if __name__=='__main__':
 print('captions',len(cuewords()),flush=True)
 if 'words'not in sys.argv:mix()

