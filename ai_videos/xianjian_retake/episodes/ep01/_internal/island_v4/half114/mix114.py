from common114 import *
from stems114 import direct,stock,put,fade,rms,gain,ix,SR,samples,integrated,env
from design114 import order,look
import soundfile as sf,numpy as np
d=read(W/'draft.json')
assert d['order']==order
N=ix(d['duration']);assert N==209*SR
z=np.zeros((N,2),'f');score=z.copy()
T0=lambda i:look[i]['t']
use=[];cues=[];pending=[]
# Re-use continuous sources from the project's local album and existing mix. Nothing is synthesized here.
beds=read(I/'production45/score_plan.json')['beds']
for n,a,b,s,db,l,r in [(3,.32,63.85,0,-27.85,3.4,4.65),(4,59.91,183.85,23.4,-26.9,4.48,5.0),(5,179.68,208.98,4.18,-27.1,3.95,3.37)]:
 q=beds[n];assert sha(q['path'])==q['sha']
 piece=samples(q['path'])[ix(s):ix(s)+ix(b-a)]
 assert len(piece)==ix(b-a)
 put(score,piece,a,db,l,r)
 use.append(dict(src=q['path'],sha=q['sha'],entry=a,stop=b,offset=s))
# Existing field recordings, in sync with the change of footing, splashes and six strikes.
parts=[]
def add(a,b,t,db,left=.08,right=.16):
 seg=direct(a,b);pre=float(rms(seg))
 if pre<-75:raise ValueError((a,b,pre))
 put(z,seg,t,db,left,right);parts.append([a,b,round(t,4),db])
def fx(a,b,i,dt,db,l=.07,r=.15):add(a,b,T0(i)+dt,db,l,r)
# Opening only uses the tail of the already edited arrival.
z[:ix(5.7)]=fade(sf.read(L/'master.wav',frames=ix(5.7),dtype='float32')[0],.16,1.2)*.75
for a,b,i,dt,db in [
(26.85,30.1,6,-.26,-32),(30.64,33.4,8,-.19,-38),(34.1,36.13,11,-.1,-30),(35.95,37.6,12,0,-32),
(31.41,32.52,14,.02,-31),(35.1,37.0,16,-.16,-29),(39,41,18,-.22,-34),
(31.31,33.44,20,.27,-36),(36.05,38.87,21,.27,-30),(31.1,33.67,23,.27,-37),(351.7,353.68,24,.12,-33),
(32.45,34.0,25,.55,-34),(42.01,42.99,29,.45,-29),(47.16,48.45,30,.0,-31),
(52.38,56.89,33,-.31,-22.8),(353.4,355.4,38,-.14,-33),(81.2,82.45,42,-.29,-43),
(31.37,34.96,43,.31,-33),(372.1,373.6,45,.42,-35),(36.26,38.78,55,-.13,-28),
(132.6,135.25,59,-.17,-22.8),(144.63,147.7,64,-.31,-22.7),(42.03,42.99,65,.15,-26),
(351.41,354.85,68,-.15,-31),(337.6,339.15,73,-.32,-34),(372.36,374.08,75,.13,-35),
(27.34,30.28,77,-.15,-41),(338.02,339.37,80,.3,-31),
(35.27,38.51,83,-.31,-31),(210.36,212.04,87,-.11,-23.4),(31.1,33.98,88,.1,-34),
(364.9,365.4,89,-.04,-30),(351.6,354.22,91,-.1,-30),(36.14,38.77,92,.48,-29),
(38.82,39.85,94,-.18,-32),(47.36,48.23,96,.06,-31),(231.78,234.45,98,.09,-23.6),
(42.0,43.06,99,.44,-33),(337.8,339.07,101,-.12,-32),
(350.7,353.36,104,-.36,-34),(370.1,371.84,106,.12,-36),(32.1,34.56,108,.2,-35),
(364.92,366.3,110,.04,-30),(271.34,274.75,112,-.28,-21.9),(337.38,339.3,114,.17,-32),
(351.1,354.73,117,.14,-36),(31.25,34.24,120,.1,-30),(352.18,354.64,124,-.44,-35),
(370.21,371.16,126,.18,-40),(38.86,40,128,.11,-33),(35.08,38.04,129,-.02,-30),
(31.35,34.18,133,-.27,-33),(47.46,48.77,134,.09,-31),(350,356.72,135,-.19,-27),
(355.1,357.66,137,.29,-30),(351.69,354.3,137,2.27,-30),(364.67,366.13,138,-.13,-28),
(365.5,367.9,139,0,-27.9),(370.05,371.87,140,.35,-32),(372.28,374.1,141,-.2,-30),
(380.26,381.6,144,-.63,-38),(358.53,361.29,144,-.09,-31),(377.15,379.01,145,.06,-36)]:
 fx(a,b,i,dt,db)
put(z,stock(260),T0(135)+.68,-35,.016,.19)
def cue(i,t,dur,missing=False):
 text=d['lines'][str(i)]
 info=dict(t=round(t,4),end=round(t+dur,4),text=('〔待配音〕'if missing else '')+text)
 (pending if missing else cues).append(info)
for a,b,i,offset,db in [(43.15,47.01,31,-.13,-21.1),(188.10,191.83,79,-.36,-21.4),(280.88,282.69,115,.39,-22.1),(374.34,375.73,142,.43,-21.6)]:
 t=T0(i)+offset
 add(a-.18,b+.24,t-.18,db,.09,.17);cue(i,t,b-a)
for base,ns,durs in [(Q/'leafvoice',[13,15,22,23,25,47],[1.54,1.66,1.02,1.55,1.96,2.22]),(W/'lastvoice',[102],[2.55])]:
 new=(W/base.name/'ranges.json')
 in_track=new.is_file()
 if in_track:
  meta=read(base/'src.json')
  assert sha(meta['src'])==meta['sha']
  raw=samples(meta['src']);ranges=read(new);assert len(ranges)==len(ns)
 for j,(num,w) in enumerate(zip(ns,durs)):
  t=T0(num)+(.32 if num==102 else .14)
  if in_track:
   a,b=ranges[j];sound=raw[ix(a):ix(b)]
   assert b-a<=look[num]['end']-t+.12
   put(z,sound,t,-20.8,.012,.052);cue(num,t,b-a)
  else:cue(num,t,w,True)
for v in cues:
 start=v['t']-.31;end=v['end']+.53
 env(score[ix(start):ix(end)],[(0,1),(.28,.58),(end-start-.49,.58),(end-start,1)])
env(score,[(0,1),(141,1),(148,.76),(151,.5),(156,.5),(158,.1),(161,.1),(166,.98),(180,1),(201,.95),(203,.75),(206,.38)])
y=fade(z+score,.05,.99)
integ=integrated(y);y*=gain(-21-integ['LUFS'])
sf.write(W/'short.wav',y,SR,subtype='FLOAT')
sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',W/'short.wav','-vn','-af','alimiter=limit=0.78:level=0:attack=5:release=90:latency=1','-c:a','aac','-b:a','224k','-movflags','+faststart',W/'short.m4a'],check=True)
level=integrated(samples(W/'short.m4a'))
save(W/'sound.json',dict(score=use,cues=sorted(cues,key=lambda c:c['t']),pending=pending,level=level,direct=parts,sha=sha(W/'short.m4a'),duration=len(y)/SR,game=260))
print(level,len(cues),len(pending),len(y)/SR)

