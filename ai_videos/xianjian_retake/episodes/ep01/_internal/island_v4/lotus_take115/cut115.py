from select115 import *
import numpy as np,soundfile as sf
sys.path.insert(0,str(H))
from stems114 import direct,put,fade,rms,gain,ix,SR,samples,integrated,env
def mix(count):
 root=W/('edit%02d'%count);slots=read(root/'timeline.json')
 assert slots==select(count)
 stop=slots[-1]['t1']/24
 z=np.zeros((ix(stop),2),'f'); score=np.zeros((SR*209,2),'f')
 mixsheet=read(H/'sound.json')
 for bed,db,l,r in zip(mixsheet['score'],[-27.85,-26.9,-27.1],[3.4,4.48,3.95],[4.65,5,3.37]):
  path=bed['src']; assert sha(path)==bed['sha']
  a,b,s=bed['entry'],bed['stop'],bed['offset']
  piece=samples(path)[ix(s):ix(s)+ix(b-a)]
  put(score,piece,a,db,l,r)
 env(score,[(0,1),(141,1),(148,.76),(151,.5),(156,.5),(158,.1),(161,.1),(166,.98),(180,1),(201,.95),(203,.75),(206,.38)])
 def map_t(t):
  n=t*24
  for slot in slots:
   a,b=slot['expected']
   if a<=n<b:return (slot['t0']+(n-a)*slot['n']/(b-a))/24
  return stop+(n-slots[-1]['expected'][1])/24
 cues=[]
 for c in P['cues']:
  if map_t(c['t'])>=stop:continue
  p=dict(t=map_t(c['t']),end=min(stop,map_t(c['end'])),text=c['text'].replace('〔待配音〕',''))
  cues.append(p)
 for s in slots:
  f=samples(s['source']);start=s['origin']*2000;end=s['srcEnd']*2000
  clip=f[start:end].copy();assert len(clip)==s['n']*2000
  if s['key']=='S35-G02-2':
   strike=samples(W/'S34-G04-2/original.mp4')[:13*2000]
   clip=np.vstack([fade(strike.copy(),.005,.024),fade(f[20*2000:75*2000].copy(),.02,0)])
  if s['key']=='S37-G06-1':
   before=fade(f[5*2000:158*2000].copy(),0,.041)
   after=fade(f[183*2000:264*2000].copy(),.041,0)
   clip=np.vstack([before,after])
  if s['key']=='S36-G01-2':
   clip=np.vstack([fade(f[:62*2000].copy(),0,.05),fade(f[117*2000:192*2000].copy(),.05,0)])
  speak=s['key']in P['newSpeech']+['S38-G01']
  act=s['key']in ['S34-G04-2','S35-G02-1','S35-G02-2','S35-G02-3','S36-G03-1','S36-G04-2','S37-G01','S37-G06-1']
  goal=-20.8 if speak else -23.2 if act else -26.2
  db=min(6.,goal-float(rms(clip)))
  db=s['adjustments'].get('gain',db)
  clip*=gain(db)
  if s['adjustments'].get('tail'):
   clip=np.vstack((clip,f[end:end+ix(.12)]*gain(db)))
  fade(clip,.007 if s['key']=='S35-G02-2' else .023 if speak else .069,.012 if speak else .095)
  at=s['t0']*2000
  z[at:at+len(clip)]+=clip[:len(z)-at]
  s.update(volume_dB=round(db,3),rms=round(float(rms(clip)),2))
 # Only the three existing off-screen memories are carried over. Never lay a temp reading over sync.
 for cue,(a,b) in zip(mixsheet['cues'][:3],[(43.15,47.01),(188.10,191.83),(280.88,282.69)]):
  t=map_t(cue['t'])
  if t>=stop:continue
  lead=t-.25;span=min(stop-lead,b-a+.62)
  env(z[ix(lead):ix(lead+span)],[(0,1),(.19,.34),(span-.32,.34),(span,1)])
  put(z,direct(a-.18,b+.24),t-.18,-21.2,.095,.175)
 for c in cues:
  lo=max(0,c['t']-.32);hi=min(c['end']+.51,209)
  if hi-lo>.68:env(score[ix(lo):ix(hi)],[(0,1),(.28,.5),(hi-lo-.45,.5),(hi-lo,1)])
 bedding=np.zeros_like(z);n=min(len(score),len(z));bedding[:n]=score[:n]
 y=fade(z+bedding,.06,.85);y*=gain(-20.5-integrated(y)['LUFS'])
 sf.write(root/'native.wav',z,SR,subtype='FLOAT')
 sf.write(root/'mix.wav',y,SR,subtype='FLOAT')
 mp=root/'cut.mp4'
 sp.run(['ffmpeg','-v','error','-y','-nostdin','-i',root/'picture.mp4','-i',root/'mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af','alimiter=limit=0.79:level=0:attack=5:release=85:latency=1','-c:a','aac','-b:a','256k','-movflags','+faststart',mp],check=True)
 levels=integrated(samples(mp));tracks=probe(mp)
 assert all(abs(float(st['duration'])-stop)<.06 for st in tracks['streams']),tracks
 save(root/'cut.json',dict(slots=slots,hash=sha(mp),levels=levels,cues=cues,duration=stop,tracks=tracks))
 print(root.name,levels,stop,flush=True)
if __name__=='__main__':
 n=int(sys.argv[1]);assemble(n);mix(n)
