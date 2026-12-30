from innsound import *
import crosscheck,shutil
H=I/'classic_inn';H.mkdir(exist_ok=True)
baseline=Y/'01.mp4'
catalog={z['id']:z for z in rd(D/'_internal/music/catalog.json')['tracks']}
def game(n):
 p=R/catalog[n]['file'];assert sha(p)==catalog[n]['sha256']
 return p
def do():
 assert sha(baseline)==rd(Y/'checka.json')['sha']
 old=rd(Y/'01.json')
 assert old['mix']==sha(Y/'01mix.wav')
 x=wav(str(Y/'01mix.wav')).copy();y=wav(str(Y/'01beds.wav'))
 bed=np.zeros_like(x)
 oldbed=np.ones((len(x),1),'f');oldbed[:span(68.15)]=0
 oldbed[span(68.15):span(70.94)]=np.linspace(0,1,span(70.94)-span(68.15))[:,None]
 dry=x-y*(1-oldbed)
 p=R/tracks[16]['file']
 assert p.name=='track31.wav'
 dur31=sf.info(str(p)).duration
 inn=900/24
 tune=wav(str(p)).copy()
 a0=np.max(abs(tune),axis=1)
 first=int(np.flatnonzero(a0>.019*a0.max())[0])
 print('first on',first/sr,'s',dur31,flush=True)
 t0=span(inn);j=tune[first:]
 l=applycurve(edge(j,.009,2.67),[(0,2.1),(.49,1.98),(.84,-2),(3.41,-2),(4.14,1.1),(6.14,.86),(6.85,-.75),(11,-.8),(13,0),(16,-1),(25,0),(30.08,-1.2)])
 bed[t0:t0+len(j)]+=l*gain(j,-26.85)
 out=H/'cue31.wav';writewav(out,bed[:span(73.2)])
 cuts={}
 for name,src,vol,off in [('pulse',game(38),-25.7,.0),('low',score(86,'B'),-25,.08),('thread',game(86),-25.6,1.16)]:
  b=bed.copy(); start=span(.045)
  music=wav(str(src))[span(off):span(off+30.99)]
  assert len(music)==span(30.99)
  v=applycurve(edge(music,.36,1.24),[(0,-1.1),(2,.38),(6,0),(7,-2.6),(9,-1.6),(10.6,-1),(13,-2.6),(15.9,-3.2),(18.1,-2.2),(19.6,0),(23,.9),(25.64,0),(28,-1.1),(29.5,-3.3)])
  b[start:start+len(v)]+=v*gain(music,vol)
  cuts[name]=dict(track=rel(src),sha=sha(src),start=start/sr,end=(start+len(v))/sr,offset=off,level=vol)
  writewav(H/(name+'.wav'),(dry+b)[:span(74)])
 save(H/'cues.json',dict(candidates=cuts,inn=dict(at=inn,frame=900,source=rel(p),sha=sha(p),samples=len(j),offset=first/sr,end=inn+len(j)/sr),returnOldAt=70.94,prior=sha(baseline)))
def finish(choice):
 q=rd(H/'cues.json');assert q['prior']==sha(baseline)
 x=wav(str(Y/'01mix.wav')).copy();w=wav(str(H/(choice+'.wav')))
 assert np.array_equal(w[span(71):],x[span(71):len(w)])
 x[:len(w)]=w
 writewav(H/'finished.wav',x)
 run(['-i',baseline,'-i','finished.wav','-map','0:v:0','-map','1:a:0','-map','0:s:0','-c:v','copy','-c:s','copy','-af','alimiter=limit=0.733:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample=16638000,asetpts=N/SR/TB','-c:a','aac','-b:a','288k','-movflags','+faststart','ep01.mp4'],H)
 f=H/'ep01.mp4'
 crosscheck.Q=H;crosscheck.inspect('ep01',f,8319)
 assert len(info(f))==3
 assert crosscheck.digest(f,[])==crosscheck.digest(baseline,[])
 def subdigest(p):return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-map','0:s:0','-c:s','copy','-f','hash','-'])
 assert subdigest(f)==subdigest(baseline)
 s=wav(str(f))
 z=wav(str(H/'cue31.wav'))
 def cc(a,b):
  a=a.ravel().astype('d');b=b.ravel().astype('d')
  return float(np.dot(a,b)/np.linalg.norm(a)/np.linalg.norm(b))
 # Estimate the encoded stem against the same limiter applied to the dialogue and music bus.
 limited=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(H/'finished.wav'),'-t','72','-af','alimiter=limit=0.733:level=false:attack=5:release=88:latency=1','-f','f32le','-']),dtype='f').reshape(-1,2)
 def window(buf):return portion(buf,37.50,70.60)
 scale=np.divide(window(limited),window(x),out=np.ones_like(window(x)),where=abs(window(x))>.00001)
 expected=window(z)*scale
 m=cc(window(s)-window(limited)+expected,expected)
 assert cc(window(s),window(limited))>.997
 assert rd(H/'checkep01.json')['black']==rd(Y/'checka.json')['black']==[3115]
 print('game cue correlation',m)
 assert m>.97
 q.update(choice=choice,selection=q['candidates'][choice],sha=sha(f),unchangedSub=True,unchangedVideo=True,cueRecovered=m)
 save(H/'release.json',q)
if __name__=='__main__':
 if len(sys.argv)>1:finish(sys.argv[1])
 else:do()

