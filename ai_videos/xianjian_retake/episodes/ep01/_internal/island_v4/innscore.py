from innsound import *
def deliver_audio(n,frm,pic,withsub=False,amp=0.):
 run(['-i',n+'mix.wav','-af',f'volume={amp}dB,alimiter=limit=0.733:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample={frm*B},asetpts=N/SR/TB','-c:a','aac','-b:a','288k',n+'.m4a'],Y)
 run(['-i',pic,'-i',n+'.m4a','-map','0:v:0','-map','1:a:0',*(['-map','0:s:0']if withsub else []),'-c','copy','-movflags','+faststart',n+'.mp4'],Y)
 stats=info(Y/(n+'.mp4'));print(stats,flush=True)
 assert int(stats[0]['nb_frames'])==frm and abs(float(stats[1]['duration'])-frm/24)<.045
 assert len(stats)==(3 if withsub else 2)
def doinn():
 x=wav(str(Y/'sync.wav')).copy()
 assert len(x)==8319*B
 s=np.zeros_like(x)
 cuts=[]
 def bed(file,t,u,off,target,l,r,points=[]):
  p=R/tracks[file]['file'] if isinstance(file,int) else file
  v=portion(s,t,u)
  b0=original(str(p))[span(off):span(off)+len(v)]
  assert len(b0)==len(v)
  v+=applycurve(edge(b0,l,r),points)*gain(b0,target)
  cuts.append(dict(start=t,end=u,offset=off,bed=rel(p),sha=sha(p),level=target,fade=[l,r],shape=points))
 bed(score(37,'B'),0,31.44,.36,-23.2,.18,.94,[(0,1),(24,0),(30.4,1)])
 bed(6,38.2,96.4,0,-27.7,3.35,2.45,[(0,0),(24,0),(26.9,-4),(30.2,-1.5),(31.4,0),(33,0),(43.1,0),(46.7,-5),(51,-4),(54,0)])
 bed(43,93.25,150.75,0,-27.2,2.4,2.7)
 bed(42,148.05,201.35,0,-27.3,2.65,3.15)
 bed(43,198.25,303.2,57.50,-27.6,3.25,3.15,[(0,0),(24,0),(34,-1.5),(72,-1.5),(79,1.2),(96,1.2),(104,0)])
 bed(49,300,346.625,0,-26.7,3.16,2.2,[(0,-1),(12,0),(32,0),(40,0),(44,2)])
 applycurve(x,[(0,-5),(1.36,-5),(2,-2.2),(9.8,-2.2),(10.76,-4),(14,-3.5),(18.6,-4.5),(19.7,-1),(30.8,-1),(31.67,0),
 (51.7,0),(51.95,-3),(52.28,-3),(52.36,-13),(52.52,-13),(52.68,0),
 (63.9,0),(64.5,-4),(65.66,-2.1),(68.64,-2.1),(69.08,-2.7),(69.41,-10),(70.25,0),
 (83.45,0),(84.33,-1.8),(91.58,-1.8),(92.38,-7),(93.71,-13),(94.21,-15),(94.59,-14),(94.75,0),
 (125.61,0),(125.82,-10),(126.05,-15),(127.61,-15),(127.96,-4),(128.3,0),
 (137.15,0),(137.52,-3),(138.1,0),(346.16,0),(346.624,-51)])
 d=E/'audio/preview/doorstep_v1'
 f=d/'lines/s4_17.wav';meta=rd(d/'_internal/s4_17.json')
 assert sha(f)==meta['sha256']==rd(d/'qa/s4_17-words.json')['sha256'] and meta['code']=='C4'
 c4=wav(str(f))
 # Keep the two halves of the actor's take. Trim the long pause and its stray bird call.
 p1=edge(portion(c4,.377,1.014),.022,.058)
 p2=edge(portion(c4,1.545,2.69),.035,.099)
 for u,v in [(271.799,272.421),(272.72,273.949)]:
  target=portion(x,u,v);target*=1-edge(np.ones((len(target),1),'f'),.045,.064)
 for p,t in [(p1,271.812),(p2,272.766)]:
  x[span(t):span(t)+len(p)]+=p*gain(np.concatenate([p1,p2]),-17.7)
 f15=d/'lines/s4_15.wav';voice15=rd(d/'_internal/s4_15.json')
 assert voice15['options']==meta['options'] and voice15['sha256']==sha(f15)
 y=wav(str(f15))
 replies=[(265.856,.262,1.205,1.075),(266.878,1.684,2.847,.955),(268.13,2.900,4.117,1.0)]
 muted=portion(x,265.81,269.369)
 muted*=1-edge(np.ones((len(muted),1),'f'),.06,.057)
 for t,l,r,rate in replies:
  v=edge(speedmap(portion(y,l,r),rate),.043,.071)
  x[span(t):span(t)+len(v)]+=v*gain(y,-17.05)
 writewav(Y/'01beds.wav',s);writewav(Y/'01mix.wav',s+x)
 save(Y/'01.json',dict(beds=cuts,c4=meta,c4response=voice15,source=sha(m1),sync=sha(Y/'sync.wav'),mix=sha(Y/'01mix.wav')))
 deliver_audio('01',8319,m1,True)
if __name__=='__main__':doinn()
