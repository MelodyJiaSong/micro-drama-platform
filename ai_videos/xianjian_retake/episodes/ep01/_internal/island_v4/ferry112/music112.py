from common112 import *
import soundfile as sf
sys.path.insert(0,str(I/'film108'))
from mix108 import gain,rms,fade,env,integrated,samples,SR,ix
base=read(L/'sound.json')
assert sha(L/'maze.m4a')==base['sha']
lines=read(W/'leafvoice/lines.json')
timecode=[32.9,36.16,52.01,54.32,58.23,128.74]
length=[1.61,1.55,1.05,1.56,2.12,2.19]
pending=[dict(t=t,end=t+l,text='〔待配音〕'+line) for t,l,line in zip(timecode,length,lines.values())]
if (W/'leafvoice/edl.json').exists():
 src=read(W/'leafvoice/src.json');assert sha(src['src'])==src['sha']
 takes=read(W/'leafvoice/edl.json');assert len(takes)==6
 z=sf.read(L/'master.wav',dtype='float32')[0]
 s=samples(src['src']);stats={}
 for (k,line),t,(a,b,db)in zip(lines.items(),timecode,takes):
  clip=s[ix(a):ix(b)].copy();fade(clip,.016,.045);clip*=gain(db-rms(clip))
  gap=.15
  seg=z[ix(t)-ix(gap):ix(t)+len(clip)+ix(gap)]
  stats[k]=dict(voice=float(rms(clip)),ambience=float(rms(seg)))
  env(seg,[(0,1),(.15,.59),(len(seg)/SR-.16,.59),(len(seg)/SR,1)])
  z[ix(t):ix(t)+len(clip)]+=clip
  base['voice'].append(dict(t=t,end=t+b-a,text=line))
 base['voice'].sort(key=lambda x:x['t'])
 save(W/'leafvoice/levels.json',stats)
 sf.write(W/'mix.wav',z,SR,subtype='FLOAT')
 sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',W/'mix.wav','-vn','-af','alimiter=limit=0.75:level=0:attack=5:release=90:latency=1','-c:a','aac','-b:a','224k','-movflags','+faststart',W/'maze.m4a'],check=True)
 base.update(level=integrated(samples(W/'maze.m4a')),sha=sha(W/'maze.m4a'),source=src['sha'])
else:
 shutil.copyfile(L/'maze.m4a',W/'maze.m4a')
 base.update(pending=pending)
save(W/'sound.json',base)
print(base['level'],len(base['voice']))
