from common108 import *
import numpy as np, soundfile as sf, re
from scipy import ndimage
SR=48000
def ix(t):return round(t*SR)
def rms(y):return 10*np.log10(1e-12+np.mean(y*y))
def samples(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-i',str(f),'-map','0:a:0','-ar',str(SR),'-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2).copy()
def audit_audio(f,print_detail=True):
 y=samples(f)
 step=.25
 db=[int(round(rms(y[n:n+ix(step)])))for n in range(0,len(y),ix(step))]
 if print_detail:print(Path(f).parent.name,round(rms(y),1),'peak',round(20*np.log10(max(abs(y).max(),1e-7)),1),' '.join(str(-i)for i in db))
 return db
def gain(db):return np.power(10.,np.asarray(db)/20.)
def env(y,points,db=False):
 t=np.arange(len(y),dtype='f')/SR
 a=np.interp(t,*zip(*points))
 y[:]*=(gain(a) if db else a)[:,None]
def fade(y,l,r):
 if l:
  n=min(len(y),ix(l));y[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]
 if r:
  n=min(len(y),ix(r));y[-n:]*=np.cos(np.linspace(0,np.pi/2,n))[:,None]
 return y
def integrated(a):
 result=sp.run(['ffmpeg','-nostdin','-hide_banner','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],input=a.astype('<f4').tobytes(),capture_output=True,check=True)
 data=result.stderr.decode(errors='replace').split('Summary:')[-1]
 return {k:float(re.search(pattern,data).group(1))for k,pattern in [('LUFS',r'I:\s+([-\d.]+) LUFS'),('peak',r'Peak:\s+([-\d.]+) dBFS')]}
def mix(edl,controls):
 dur=edl[-1]['end'];u={e['id']:e['t'] for e in edl}
 sources={};native=np.zeros((ix(dur),2),'f');music=native.copy();measures={}
 for row in edl:
  k=row['id'];fv=W/k/'original.mp4';sources[rel(fv)]=sha(fv)
  raw=samples(fv)
  for part in row['segments']:
   pos=ix(part['t']);length=ix(part['end'])-pos;begin=ix(part['src']);end=begin+length
   head=min(begin,ix(part.get('pre',.074)),pos)
   tail=max(0,min(len(raw)-end,ix(part.get('post',.085)),len(native)-pos-length))
   y=raw[begin-head:end+tail].copy()
   lev=controls['levels'].get(k,0)
   if isinstance(lev,list):env(y,[(max(0,t-part['src']+head/SR),db)for t,db in lev],True)
   else:y*=gain(lev)
   fade(y,head/SR+.012,tail/SR+.026)
   native[pos-head:pos-head+len(y)]+=y
  measures[k]=round(float(rms(native[ix(row['t']):ix(row['end'])])),2)
 # Both cues are exact clips from the user's local game library.
 info=read(I/'rim/score.json')['score']
 def cue(n):
  meta=next(c for c in info if c['n']==n);file=Path(meta['file']);assert meta['sha']==sha(file)
  sources[rel(file)]=sha(file)
  return samples(file)
 water=cue(70);fight=cue(37)
 start=ix(max(u['G02']-1.1,u['G06']-50.95));stop=ix(u['G05']+controls['padEnd'])
 water=water[:stop-start].copy()
 water*=gain(controls['shore']-rms(water))
 fade(water,2.05,3.6)
 music[start:start+len(water)]+=water
 enter=ix(u['G06']+controls['attack'])
 size=ix(33.671);overlap=min(len(fight)-size,ix(.014))
 while enter<len(native):
  y=fight[:min(size+overlap,len(native)-enter)].copy()
  y*=gain(controls['fight']-rms(fight))
  if enter!=ix(u['G06']+controls['attack']):fade(y,overlap/SR,0)
  fade(y,0,overlap/SR if enter+len(y)<len(native) else controls.get('out',1.65))
  music[enter:enter+len(y)]+=y
  enter+=size
 for k,a,b,db in controls['duck']:
  aa=u[k]+a;bb=u[k]+b;env(music,[(aa-.34,1),(aa,gain(db)),(bb,gain(db)),(bb+.54,1)])
 y=native+music
 report=integrated(y);overall=-17.8-report['LUFS']
 y*=gain(overall)
 peak=np.max(np.abs(y),axis=1)
 mx=ndimage.maximum_filter1d(peak,size=ix(.027))
 limiter=np.minimum(1.,.82/np.maximum(mx,.00001))
 smooth=ndimage.gaussian_filter1d(limiter[::48],sigma=4)
 y*=np.interp(np.arange(len(y)),np.arange(0,len(y),48),smooth)[:,None]
 fade(y,.035,.22)
 report=integrated(y)
 if report['peak']>-1.05:
  y*=gain(-1.15-report['peak']);report=integrated(y)
 for name,signal in [('native',native),('music',music),('mix',y)]:sf.write(W/(name+'.wav'),signal,SR,subtype='FLOAT')
 mixinfo=dict(duration=dur,source=sources,dialogue='同期原声，仅本轮 Seedance 生成片自带音轨，不加配音。',measures=measures,master=report,shore=start/SR,attack=u['G06']+controls['attack'],mix=sha(W/'mix.wav'),controls=controls)
 save(W/'mix.json',mixinfo);print('mix',report,measures,flush=True)
if __name__=='__main__':
 for k in sys.argv[1:] or keys:
  f=W/k/'original.mp4'
  if f.is_file():audit_audio(f)

