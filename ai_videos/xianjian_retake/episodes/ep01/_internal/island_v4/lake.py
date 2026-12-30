from leafcut import *
from angles import AA,grid,game
from tidepublish import install,url
from crosspublish import pictures,validate
import copy,crosscheck,shutil
V=I/'mistwater';V.mkdir(exist_ok=True)
current='730ef9aee008ddb396a0fb6842e9f0011733a8df3504f81b334a644362c87058'
ps=[R/x for x in rd(AA/'pond.json')]
total=2140
filmout=V/'draft.mp4'
fd=[*allclips[:2],
(cam('31_g2'),123,28,sea,'回身望向岛内','他向船家道谢，转身望向岸上的路。'),
(cam('31_st5'),0,108,'null','看清林间小径','树根拱起，叶子遮住前方的小路。'),
(cam('31_g2'),151,89,'eq=brightness=-0.031:saturation=0.79,colorbalance=bs=0.043:rm=-0.033','沿小路离开海边','背影走远，海声退到身后。'),
*allclips[5:-1],
(ps[13],213,42,'null','雾里的岔路','视线越过逍遥肩头，雾掩住远处的石柱和水路。'),
(ps[3],405,98,'null','第一片荷叶','从荷叶上的水珠抬眼，几根石柱间只显出一尊模糊的石像。其余水路隐入雾中。')]
assert sum(v[2]for v in fd)==total and sum(v[2]for v in fd[:6])==480 and fd[6:9]==allclips[6:9]
def frame_cut():
 assert rd(tpath/'preview.json')['sha256']==current
 save(V/'before.json',rd(tpath/'preview.json'))
 shutil.copy2(L/'grove.ass',V/'grove.ass')
 cmd=[];vf=''
 for i,(p,l,n,fx,ti,dt)in enumerate(fd):
  v=next(s for s in info(p)if s.get('width'))
  assert int(v['nb_frames'])>=l+n and int(v['width'])>=1280 and int(v['height'])>=720 and 'crop='not in fx
  cmd+=['-threads','2','-i',p]
  vf+=f'[{i}:v:0]trim=start_frame={l}:end_frame={l+n},settb=1/24,setpts=N,{fx},scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,settb=1/24,setpts=N[z{i}];'
 vf+=''.join(f'[z{i}]' for i in range(len(fd)))+f'concat=n={len(fd)}:v=1:a=0,settb=1/24,setpts=N,subtitles=grove.ass,fade=out:{total-13}:12,format=yuv420p[v]'
 run([*cmd,'-filter_complex_threads',3,'-filter_complex',vf,'-map','[v]','-an','-c:v','libx264','-r','24','-threads',8,'-preset','veryfast','-crf','14','-g','24','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','picture.mp4'],V)
 assert int(info(V/'picture.mp4')[0]['nb_frames'])==total
 save(V/'timing.json',dict(frames=total,shots=[[rel(p),l,n,fx,ti,dt] for p,l,n,fx,ti,dt in fd],voice=wordline,assets=[sha(p)for p,*x in fd]))
def score_mix():
 assert sha(L/'draft.mp4')==current
 dialogue,fx,music=[np.zeros((B*total,2),'f') for _ in range(3)]
 for dest,n in [(dialogue,'dialogue'),(fx,'game_ambience')]:
  a=wav(str(L/(n+'.wav')))
  dest[:len(a)]=a
 assert not np.any(dialogue[span(5.71):])
 def ambience(p,at,off,d,lev):
  v=wav(str(p))[span(off):span(off+d)]
  fx[span(at):span(at)+len(v)]+=edge(v,.44,.5)*gain(v,lev)
 ambience(getsource('ep1_s34_g1'),85.68,3.14,3.27,-32.5)
 applycurve(fx,[(0,0),(5.44,0),(5.68,-3),(8,-2.4),(10,0),(31.95,0),(32.97,-1.6),(35,0),(79.5,0),(82.64,-1.8),(83.23,-5.5),(86,-4.3),(88.9,-2.)])
 log=[]
 def use(n,at,d,vol,tail):
  p=game(n);v=wav(str(p));seg=np.tile(v,(2,1))[:span(d)];start=span(at)
  assert len(seg)==span(d)
  level=gain(seg,vol)
  music[start:start+len(seg)]+=edge(seg,.009,tail)*level
  log.append(dict(game=n,sha=sha(p),path=rel(p),start=at,offset=0,ms=d*1000,end=at+d,loop=len(seg)>len(v),gain=float(level)))
 use(70,5.7,22.87,-24.23,3.62)
 use(37,33.08,45.16,-22.72,2.44)
 use(77,82.98,6.18,-23.5,1.21)
 applycurve(music,[(0,-1),(.6,-2.9),(5.36,0),(6.37,0),(18,0),(22,-.8),(29,0),(35.7,0),(36.44,-1.74),(36.8,-1.74),(37.7,0),(54,0),(54.2,-1.6),(55.75,0),(58.87,0),(59,-1.65),(60.2,-1.65),(61.2,0)])
 for n,v in [('music',music),('ambience',fx),('dialogue',dialogue),('full',edge(dialogue+fx+music,.02,.34))]:writewav(V/(n+'.wav'),v)
 save(V/'mix.json',dict(fx=rd(L/'mix.json')['events'],music=log,voice=rd(L/'script.json'),audio=sha(V/'full.wav')))
 run(['-i','picture.mp4','-i','full.wav','-map','0:v:0','-map','1:a:0','-af',f'loudnorm=I=-17.5:TP=-1.9:LRA=10,aresample=48000,alimiter=limit=0.741:level=false:attack=5:release=77:latency=1,apad,atrim=end_sample={total*B},asetpts=N/SR/TB','-c:v','copy','-c:a','aac','-b:a','288k','-movflags','+faststart','draft.mp4'],V)
def verify():
 crosscheck.Q=V;crosscheck.inspect('lake',filmout,total)
 qc=rd(V/'checklake.json')
 assert not qc['black']and not qc['holds']
 assert len(rd(V/'mix.json')['fx'])==21
 assert all(r['sha']==sha(R/r['motion'])for r in rd(BR/'handoff.json')['allowedMotion'])
 assert sha(L/'grove.ass')==sha(V/'grove.ass')
 music=wav(str(V/'music.wav'))
 for j in rd(V/'mix.json')['music']:
  a=span(j['start']);sample=wav(str(game(j['game'])))[span(.02):span(.27)].flatten()
  new=music[a+span(.02):a+span(.27)].flatten()
  cc=np.corrcoef(sample,new)[0,1];print(j['game'],cc);assert cc>.997
 grid(filmout,[(k,str(k))for k in [110,179,180,207,208,290,315,316,390,480,600,815,880,960,1030,1440,1890,1920,1998,2000,2012,2025,2041,2042,2070,2095,2107,2118,2128,2133]],'lakeview',5,233)
 print(sha(filmout),flush=True)
if __name__=='__main__':
 if not(V/'picture.mp4').exists():frame_cut()
 score_mix();verify()
