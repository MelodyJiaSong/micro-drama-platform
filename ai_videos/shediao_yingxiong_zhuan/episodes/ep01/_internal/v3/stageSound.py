"""第一集对白试映。只剪辑有回执的录音。保留每一个剪点、干声、带空间对白和两条伴奏轨。"""
from sessionH import *
from score_mix import ff,loud
import fields
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
from pathlib import Path
import wave
from collections import Counter
M=C/'mixE'
def dose(studio):
 path=C/studio
 meta=get(path/'projection.json');job=get(path/'review.json')
 assert len(meta['lines'])==len(job['takes'])==job['available']==207 and not job['missing'] and not job['exceptions'],(studio,'需重听')
 assert meta['notes']==sha(V/'supervision.json') and meta['plan']==sha(C/'sessions.json')
 assert all(h==sha(V/(k+'.py')) for k,h in meta['scripts'].items())
 assert editorial()==meta['changes']
 assert pl==meta['lines']
 return path,meta,job
def join(path,meta,job):
 """将全场剪好的表演对到原底片。场次交插时依实际样本位置相加，禁止逐场首尾串联。"""
 main=np.zeros((T,2),'f');dry=np.zeros_like(main);record=[];sources={}
 for i in job['ready']:
  f=path/f's{i}';d=get(f/'alignment.json')
  assert d['rate']==A==48000
  for file,a in [('dialogue.wav',main),('direct.wav',dry)]:
   y=read_audio(f/file)
   assert len(y)==d['samples'];o=d['position'];assert o>=0 and o+len(y)<=T
   a[o:o+len(y)]+=y
   sources[rel(f/file)]=sha(f/file)
  sources[rel(f/'alignment.json')]=sha(f/'alignment.json')
  for x in d['lines']:
   id=x['id'];plan=lines[id];k=x['take'];start=x['position'];end=start+x['samples']
   assert plan['part']==f's{i}' and x['input']==sha(R/x['audio'])
   assert get(K/k/'request.json')['model']=='seed_audio_1.5'
   z=get(K/k/'actual.json')[0]
   assert z['sha256']==x['input'] and sha(K/k/'slate.json')==x['cast']
   assert get(K/k/'slate.json')['request_id']==get(K/k/'request.json')['request_id']
   note=C/'qc'/('record'+k)/'scribe.json'
   assert sha(note)==x['words']and get(note)['source_sha256']==x['input']
   assert start>=o and end<=o+len(y)
   assert np.max(abs(y[start-o:end-o]))>.011,(id,start,end)
   record.append(x)
 assert record==job['takes'] and set(lines)==set(x['id']for x in record)
 assert getpeak(main)<.999 and getpeak(dry)<.999
 return main,dry,sources
def bind(path,meta,job):
 return dict(studio=path.name,projection=sha(path/'projection.json'),review=sha(path/'review.json'),episode=sha(V/'timeline.json'),script=sha(Path(__file__)),accompaniment=sha(M/'binding.json'))
def fader(x):
 # Dense interpolation on the stereo tracks, 5 ms control points, matched at each block.
 step=240;nb=96*200;idx=np.arange(nb)*(1./step)
 z=np.empty((T,),'f')
 for a in range(0,T,nb):
  n=min(T-a,nb)
  z[a:a+n]=np.interp(a/step+idx[:n],np.arange(a//step,min(len(x),a//step+nb//step+2)),x[a//step:a//step+nb//step+2])
 return z[:,None]
def design(folder,records,speech,dbs):
 # One long ride across close conversations. No ducking for background hiss.
 m=(T+239)//240
 b=np.pad(speech,((0,m*240-T),(0,0))).reshape(m,-1)
 env=np.sqrt((b*b).mean(1)+1e-12)
 ramp=np.zeros(m);front=np.zeros(m);shade=np.zeros(m)
 # Pre-dip the score ahead of quiet lines. Keep Foley present on props and the arrow cut.
 quiet='c33 c34 c35 c36 c37 c38 c40 c42 d03 d07 d34 d35 d36 d37 e23 e25 e26 e27 e29 e32 e33 e35 f02 f13 f15 f17 f18'.split()
 fight='b19 b24 b25 c01 c02 c07 c12 d11 d12 d13 d14 d15 d16 d17 d19 d21 d22 d23 d24 d25 d26 d27 d28 e13 e14 e16 e17'.split()
 for e in records:
  a=round((e['first_word']-.078)*200);z=round((e['last_word']+.134)*200)
  v=lines[e['id']];sid=v['sid']
  amount=1. if sid in quiet else .756 if sid in fight else .875
  ramp[a:z]=np.maximum(ramp[a:z],amount)
  front[a:z]=np.maximum(front[a:z],.95 if sid in quiet else .86 if sid in fight else .75)
  if sid in quiet:shade[a-18:z+67]=1.
 detail=np.clip((maximum_filter1d(env,51,origin=8)-.004)*18.,0,1.)
 ribbon=gaussian_filter1d(maximum_filter1d(ramp,93,origin=22),29.)
 tex=gaussian_filter1d(maximum_filter1d(front,43,origin=7),17.)
 hush=gaussian_filter1d(shade,35)
 speaking=gaussian_filter1d(detail,14)
 auto={'music':dbs['music']-dbs['drop']*ribbon-1.43*speaking-1.6*hush,
       'fx':dbs['fx']-3.14*tex-1.26*speaking-.8*hush,
       'wild':dbs['wild']-1.88*ribbon-1.17*speaking-.31*hush}
 np.savez_compressed(folder/'faders.npz',**{k:v.astype('f') for k,v in auto.items()})
 return auto
def background(folder,control):
 proof=get(M/'binding.json');assert proof['voices']==0
 for p,h in proof['files'].items():assert h==sha(R/p),p
 assert get(V/'field-E0.json')['input_i']=='-25.46'
 # Rebuild the pre-fader mix as a check against the verified music and effects edit.
 w=read_audio(M/'field.wav').copy();fx=read_audio(M/'spot.wav').copy();score=read_audio(V/'bed.wav').copy()
 assert len(w)==len(fx)==len(score)==T
 score*=fields.smooth(dict(get(M/'music.automation.json')))[:,None]
 error=getpeak((fx+w+score)*.70-read_audio(M/'premix.wav'))
 print('既有轨重建误差',float(error),flush=True)
 assert error<1.e-5
 level=.70*lin(4.31)
 for tr,label in [(w,'wild'),(fx,'fx'),(score,'music')]:
  tr*=fader(np.power(10.,control[label]/20)*level)
  tr[:4944]*=np.linspace(0,1,4944,dtype='f')[:,None]
  tr[-21600:]*=np.clip(np.linspace(1,-.018,21600,dtype='f'),0,1)[:,None]
  assert getpeak(tr)<.999
  edit_wav(tr,folder/(label+'.wav'))
 return w+fx+score
def finish(studio,tag):
 pack=C/('mix'+tag);pack.mkdir(parents=True,exist_ok=True)
 wav=pack/'mix.wav';aac=V/('soundtrack_'+tag+'.m4a')
 path,meta,st=dose(studio)
 stamp=bind(path,meta,st)
 receipt=pack/'binding.json'
 if receipt.exists():
  assert get(receipt)['stamp']==stamp and sha(aac)==get(receipt)['files'][rel(aac)]
  print('已封存',tag);return
 voice,dry,originals=join(path,meta,st)
 print('干声峰值',db(getpeak(dry)),'场内峰值',db(getpeak(voice)),flush=True)
 for p,w in [('direct',dry),('dialogue',voice)]:edit_wav(w,pack/(p+'.wav'))
 del dry
 mix=dict(music=-.98,drop=4.88,fx=-.32,wild=.24,voice=-.31)
 rides=design(pack,st['takes'],voice,mix)
 bed=background(pack,rides)
 if getpeak(bed)<.999:edit_wav(bed,pack/'effects_and_score.wav')
 bed+=voice*lin(mix['voice'])
 del voice
 # 4.25 dB of summing headroom. Only catch exceptional coincident transients, link the two channels.
 peak=float(getpeak(bed));print('合成',db(peak),flush=True)
 over=np.max(abs(bed[:(T//240)*240].reshape(-1,480)),axis=1)
 pull=np.maximum(1.,maximum_filter1d(over,11,origin=1)/.838)
 curve=gaussian_filter1d(maximum_filter1d(pull,14,origin=2),3.1)
 print('短时控制',np.round(np.percentile(curve,[90,97,99,100]),4),flush=True)
 bed*=fader(lin(-4.25)/curve)
 assert getpeak(bed)<.999 and bed.shape==(T,2)
 edit_wav(bed,pack/'premix.wav')
 del bed
 a=loud(pack/'premix.wav','qc/'+tag+'-sum')
 adj=min(-2.14-float(a['input_tp']),-17.74-float(a['input_i']))
 print('母带增益',adj,flush=True)
 ff('-i',pack/'premix.wav','-af',f'volume={adj:.4f}dB','-ar',A,'-c:a','pcm_s24le',wav)
 ff('-i',wav,'-map_metadata','-1','-c:a','aac','-b:a','320k','-movflags','+faststart',aac)
 check=read_audio(aac)
 assert T<=len(check)<T+2049 and len(read_audio(wav))==T
 meter=loud(aac,'qc/'+tag+'-aac')
 loudness=float(meter['input_i']);tp=float(meter['input_tp'])
 assert tp < -1.48 and -21.<loudness<-16.45,(loudness,tp)
 proof=[V/'supervision.json',path/'projection.json',path/'review.json',M/'binding.json',pack/'faders.npz',V/'timeline.json',aac,*pack.glob('*.wav')]
 dump(receipt,dict(stamp=stamp,files={rel(p):sha(p)for p in proof},sceneFiles=originals,positions=sha(path/'review.json'),selection=mix,headroom=-4.25,masterGain=adj,decodeSamples=len(check),sampleCount=T,rate=A,channels=2,measuredFile=rel(aac),voices=len(st['takes']),takes=len(set(x['input']for x in st['takes'])),characters=dict(Counter(x['recordAs']for x in pl)),meter=meter))
 print('完成',studio,tag,sha(aac),flush=True)
if __name__=='__main__':finish(*sys.argv[1:])
