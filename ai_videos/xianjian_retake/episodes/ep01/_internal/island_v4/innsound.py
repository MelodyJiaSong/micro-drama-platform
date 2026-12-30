from ferrycam import *
from functools import lru_cache
from scipy.ndimage import maximum_filter1d,uniform_filter1d
links=rd(P/'ep01_gaze_cut/_internal/mix.json')
tracks=links['tracks']
capt=rd(P/'ep01_gaze_cut/_internal/edl.json')['subs']
def db(d):return 10**(d/20)
def span(t):return round(t*sr)
def portion(x,l,r):return x[span(l):span(r)]
@lru_cache(5)
def original(f):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-threads','2','-i',str(R/f),'-vn','-af','highpass=f=56','-ac','2','-ar',str(sr),'-f','f32le','pipe:1']),np.float32).reshape(-1,2)
def speedmap(x,rate):
 if rate==1:return x
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-af',f'atempo={rate:.8f}','-f','f32le','-'],input=x.astype('float32').tobytes()),np.float32).reshape(-1,2).copy()
def applycurve(x,points):
 if points:
  a,b=zip(*sorted(points))
  x*=10**(np.interp(np.arange(len(x))/sr,a,b)[:,None]/20.)
 return x
def writewav(p,x):
 assert np.isfinite(x).all()
 sf.write(p,x,sr,subtype='FLOAT')
def rebuild():
 assert a['sha256']==sha(m1)
 dry=np.zeros((8319*B,2),'f')
 log=[];j=0
 for sn,path in enumerate(links['scenes']):
  scene=rd(path);off=span(a['chapters'][sn]['t']);last=span(a['chapters'][sn+1]['t']) if sn<5 else len(dry)
  buf=dry[off:last]
  for r in scene['tracks']:
   assert tracks[j]['file']==r['file'] and abs(span(tracks[j]['at'])-off-span(r['at']))<=1
   t=j;j+=1
   if '/renders/'not in r['file']or t in [29,30]:continue
   raw=original(r['file']);start=span(r['source']);n=span(r['duration'])
   data=raw[start:start+n].copy()
   if len(data)<n:data=np.pad(data,[(0,n-len(data)),(0,0)])
   v=speedmap(data,r['speed']);v=edge(v,*r['fade']);applycurve(v,r['envelope'])
   i=span(r['at']);assert i>=0;tar=buf[i:i+len(v)]
   tar+=v[:len(tar)]*db(scene['gain']+r['adjustment'])
   log.append([t,r['file'],off+i,len(tar),r['source'],r['speed'],r['why']])
  print('scene',sn+1,flush=True)
 assert j==len(tracks)
 save(Y/'production.json',log)
 writewav(Y/'sync.wav',dry)
 print('ready',len(log),flush=True)
if __name__=='__main__':rebuild()

