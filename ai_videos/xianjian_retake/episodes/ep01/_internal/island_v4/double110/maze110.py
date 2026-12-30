from common110 import *
import numpy as np,soundfile as sf,re
from PIL import Image
L=I/'lotus110';X=L/'frames';K=I/'film109/after';U=I/'production45'
old=read(E/'previews/ep03_after_grove109/audio_preview.json')
out=E/'previews/ep03_lotus110';out.mkdir(exist_ok=True)
art=X/'parts';art.mkdir(exist_ok=True)
fps=24
hold=[63,48,61,71,51,52,66,80,50,68,66,68]
extra=sum(hold);ends=9281+extra
def split():
 for p in X.glob('*.png'):
  if p.stem in ('hub','leaf','bridge','idol'):continue
  with Image.open(p)as pic:w,h=pic.size
  for i in range(4):
   dest=art/(p.stem+str(i+1)+'.jpg')
   if dest.is_file():continue
   w2,h2=w//2,h//2
   u,v=(i%2)*w2+5,i//2*h2+5
   sp.run(['ffmpeg','-loglevel','error','-y','-threads','2','-i',str(p),'-vf',f'crop={w2-10}:{h2-10}:{u}:{v},scale=1280:720:force_original_aspect_ratio=increase:flags=lanczos,crop=1280:720','-frames:v','1','-q:v','2',str(dest)],check=True)
def sound():
 sys.path.insert(0,str(I/'guard109'))
 from audio109 import stock,put,fade,rms,gain,ix,SR,samples,integrated,env
 y=sf.read(K/'board.wav',frames=9281*2000,dtype='float32')[0]
 ins=950*2000;extraN=extra*2000
 def direct(a,b):
  a=ix(a)+4230*2000;b=ix(b)+4230*2000
  return sf.read(U/'assembly/live_mix.wav',start=a,stop=b,dtype='float32')[0]-sf.read(U/'underscore.wav',start=a,stop=b,dtype='float32')[0]
 # A single continuous recording of 077 carries the discovery and first crossing.
 orig=D/'_internal/music/original/077.wav'
 assert sha(orig)==next(z['sha']for z in read(I/'rim/score.json')['score']if z['n']==77)
 z=np.zeros((len(y)+extraN,2),'f')
 z[:ins]=y[:ins];z[ins+extraN:]=y[ins:]
 for a,b in [(27.1,950/24),(950/24,50.0)]:
  x=direct(a,b)
  at=ix(a) if a<30 else ins+extraN
  w=z[at:at+len(x)];mask=fade(np.ones_like(w),2.6 if a<30 else 0,0 if a<30 else 3.8)
  w[:]=w*(1-mask)+x*mask
 fade(z[:ins],0,.24);fade(z[ins+extraN:],.23,0)
 song=samples(orig)
 first=ix(27.1);last=ix(50)+extraN
 put(z,song[:last-first],27.1,-27.2,2.95,4.1)
 # Existing isolated location and footstep sounds. No new sound synthesis.
 for a,b,c,db in [(370.4,371.74,.34,-35),(365.01,365.36,3.04,-33),(337.7,339.17,4.45,-32),(27.3,30.12,6.1,-37),(31.31,33.5,10.5,-27),(35.08,37.74,12.64,-23),(36.1,38.51,15.6,-28),(31.07,33.63,17.96,-31),(351.2,353.37,20.28,-27),(31.2,32.4,22.82,-34),(38.97,40.46,24.19,-28),(28.0,30.38,25.61,-39),(35.65,38.06,28.16,-28)]:
  if c+.12<extra/24:put(z,direct(a,b),ins/SR+c,db-.9,.12,.19)
 for dt in (0,5.7,11.5,17.2,23.3):put(z,direct(31.35,38.72),ins/SR+dt,-45.0,1,1.4)
 # The same recording of the mechanism that fired during our replays.
 put(z,stock(260),351.51+extra/24,-38,.016,.2)
 # The edit ends on a look, so the old scene-change sting and running footsteps must end here.
 endbed=z[ix(407):]
 head=ix(407)-extraN+4230*2000
 score=sf.read(U/'underscore.wav',start=head,frames=len(endbed),dtype='float32')[0]
 air=endbed-score
 env(air,[(0,1),(.35,1),(.91,.36),(2.9,.39),(3.3,.8),(5.1,.67),(5.76,.0)])
 endbed[:]=air+score
 put(z,direct(380.26,381.6),411.85,-38,.26,.52)
 put(z,direct(358.53,361.29),412.38,-32,.24,.64)
 put(z,direct(382.80,384.03),414.77,-33,.2,.20)
 put(z,direct(377.15,379.01),415.43,-37,.36,.57)
 fade(z,0,.98)
 sf.write(L/'master.wav',z,SR,subtype='FLOAT')
 sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',L/'master.wav','-vn','-af','alimiter=limit=0.75:level=0:attack=5:release=90:latency=1','-c:a','aac','-b:a','224k','-movflags','+faststart',L/'maze.m4a'],check=True)
 lev=integrated(samples(L/'maze.m4a'))
 print(extra/24,ends/24,lev,flush=True)
 cues=[dict(t=x['t']+extra/24,end=x['end']+extra/24,text=x['text'])for x in old['cues'] if x['end']<=9281/24]
 assert len(cues)==4
 save(L/'sound.json',dict(voice=cues,sha=sha(L/'maze.m4a'),seconds=ends/24,level=lev,mechanism=260,original=sha(orig)))
if __name__=='__main__':
 if 'split'in sys.argv:split()
 if 'sound'in sys.argv:sound()
