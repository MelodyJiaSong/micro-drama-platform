from guardbattle import *
parts=[('pre',pre),('fight',fight),('post',post)]
allshots={};count=0
for label,p in parts:
 recs,n=timing(p);assert (ed/(label+'.mp4')).exists()
 meta=rd(ed/(label+'.json'))
 for k,r in recs.items():
  assert all(v==meta[k][j]for j,v in r.items())
  allshots[k]=dict(meta[k],start=r['start']+count,stop=r['stop']+count,t=(r['start']+count)/24,end=(r['stop']+count)/24)
 count+=n
def start(k):return allshots[k]['t']
a,b,c,d,walk=[start(key)for key in ('A','B','C','D','air')]
end=count/24
def smooth(x,lo,hi,l,r,g):
 z=x[max(0,tick(lo-l)):tick(hi+r)]
 l1=min(tick(l),len(z));l2=min(tick(r),len(z))
 z[:l1]*=np.linspace(1,g,l1,dtype='f')[:,None];z[l1:len(z)-l2]*=g
 z[-l2:]*=np.linspace(g,1,l2,dtype='f')[:,None]
def build():
 y=np.concatenate([loadf(ed/(k+'stem.wav')) for k,p in parts])
 assert y.shape==(count*2000,2)
 cues=[]
 # Competing music and score hits on location tracks.
 for t,e,db0 in [(a+.015,a+.88,-5),(c+.25,c+2.08,-5),(17.676,18.23,-20),(41.72,48,-4),(56.48,57.51,-8),(64.59,66.58,-16),(walk+14.79,walk+15.1,-12),(start('pond')-.085,end+.1,-90)]:
  smooth(y,t,e,.12,.19,10**(db0/20))
 def put(track,k,src,t,level,fi=.01,fo=.045,span=None,pan=0):
  q=src[:min(len(track)-tick(t),len(src) if span is None else tick(span))].copy()
  if q.ndim==1:q=np.stack((q*(1-pan),q*(1+pan)),1)
  n=len(q);assert n>1100
  g=gain(q,level);q*=g
  track[tick(t):tick(t)+n]+=fade(q,min(n/150000.,fi),min(n/120000.,fo))
  cues.append(dict(k=k,t=t,d=n/48000,gain=g,db=level))
 def fx(k,t,level,span=None,lr=0):
  q=stock(k)
  level-= {219:10.6,256:8.2,258:4.8,69:2,103:2.5,70:3.3,261:2.2}.get(k,0)
  if k==219:q=q[:tick(.335)]
  if k==261:span=.39
  put(y,'game'+str(k),q,t,level,.006 if k not in (255,103,256) else .18,.07 if k not in (255,103,256) else .45,span,lr)
 def sync(at,events):
  for ix,t,level,*opt in events:fx(ix,at+t,level,*opt)
 fx(255,20.66,-36);fx(255,24.43,-38);fx(103,26.45,-39);fx(103,46.32,-37);fx(103,66.48,-35)
 sync(0,[(255,13.9,-37),(255,17.01,-34),(69,31.77,-37),(256,37.35,-34),(103,40.94,-34),(135,46.42,-33,.44,.22),(256,50.63,-35),(103,54.21,-34),(256,59.63,-35),(135,61.65,-28,.86,.18),(103,63.84,-31)])
 sync(walk,[(256,.006,-35),(69,4.87,-36),(255,5.44,-35),(103,10.06,-35),(255,13.91,-33),(70,17.26,-35),(255,21.41,-32),(69,24.99,-36),(256,28.56,-35)])
 sync(start('pond'),[(255,-.09,-33),(103,.77,-33),(69,1.75,-38),(255,2.56,-34),(256,3.1,-38)])
 for k,events in foley.items():sync(start(k)-allshots[k]['cut'][0]/24,events)
 music=np.zeros_like(y);lib={r['n']:r for r in rd(I/'rim/score.json')['score']}
 def score(k,t,secs,level,l,r):
  p=R/lib[k]['file'];assert sha(p)==lib[k]['sha']
  x,h=sf.read(p,always_2d=True,dtype='float32')
  put(music,'score'+str(k),resample_poly(x,48000,h,axis=0),t,level,l,r,secs)
 score(70,16.35,48.22,-25.94,.011,4.22)
 score(37,a+3.74,33.706,-24.05,.01,.045)
 score(37,a+37.406,walk-(a+37.406)+.06,-24.05,.04,2.10)
 score(77,walk+7.68,end-walk-7.68,-24.73,1.89,2.53)
 lines=[(8.3,10.76,'瞧前头，快到了！'),(23.55,24.9,'总算靠岸了。'),(24.935,27.02,'逍遥老弟，你可要早去早回啊！'),(27.073,28.30,'谢谢啦！')]
 for t,u,x in lines:smooth(music,t,u,.285,.42,.61)
 y+=music
 del music
 spoken=loadf(W/'dialogue.wav')
 tr=rd(W/'mix.json')['voice'][3:];assert len(tr)==5
 times=[42.22,55.965,a+.21,a+1.51,b-1.02]
 for line,t in zip(tr,times):
  x=spoken[tick(line['at']):tick(line['stop'])];u=t+len(x)/48000
  if line['text']=='拼了！':
   ff(['-ss',line['at'],'-t',line['stop']-line['at'],'-i',W/'dialogue.wav','-af','atempo=0.865,aecho=1:0.86:65|135|185:0.18|0.11|0.07','-c:a','pcm_f32le','alt.wav'])
   x=loadf(ed/'alt.wav');u=t+.623
  smooth(y,t,u-.04,.19,.33,.41)
  put(y,'inner '+line['text'],x,t,-15.85,.007,.024)
  lines.append((t-.045,t+max(len(x)/48000+.08,1.149),'（心声）'+line['text']))
 assert np.isfinite(y).all()
 sf.write(ed/'mix.wav',fade(y,.13,1.64),48000,subtype='FLOAT')
 render_srt(lines,ed,'guard')
 wr(ed/'mix.json',dict(voices=tr,cues=cues,titles=lines,shots=allshots,frames=count))
 print('mixed',count,end,a,b,c,d,walk,flush=True)
def master():
 ff(['-threads',3,'-i','pre.mp4','-threads',3,'-i','fight.mp4','-threads',3,'-i','post.mp4','-i','mix.wav','-filter_complex','[0:v][1:v][2:v]concat=n=3:v=1:a=0,settb=1/24,setpts=N,subtitles=guard.ass,format=yuv420p[v]', '-map','[v]','-map','3:a','-r',24,'-c:v','libx264','-threads:v',8,'-crf',14,'-preset','veryfast','-g',24,'-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709', '-af',f'loudnorm=I=-17.9:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.738:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample={count*2000},asetpts=N/SR/TB','-c:a','aac','-b:a','256k','-movflags','+faststart','final5.mp4'])
 titlecheck.C=ed; titlecheck.check(5,count,rd(ed/'guard.json'))
if __name__=='__main__':
 if 'encode' not in sys.argv:build()
 if 'mixonly' not in sys.argv:master()
