from rimplay import *
import scipy.signal as sg
library={x['id']:x for x in rd(D/'_internal/music/catalog.json')['tracks']}
def source(k):
 r=library[k];p=R/r['file'];assert sha(p)==r['sha256'];return p
def read(p):
 assert p.suffix.lower()in {'.wav','.mp3','.flac','.m4a','.aac'}
 if p.suffix.lower()!='.wav':
  return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',p,'-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2).copy()
 y,h=sf.read(str(p),dtype='float32',always_2d=True)
 if h!=48000:y=resample_poly(y,sr,h,axis=0)
 if y.shape[1]==1:y=np.tile(y,(1,2))
 return y
def gain(y,l):
 flat=y.flatten();step=min(len(flat),4800)
 bins=flat[:len(flat)//step*step].reshape(-1,step)
 return float(10**np.clip((l-np.percentile(10*np.log10(np.mean(bins*bins,1)+1e-11),89))/20,-1.5,1))
def fade(y,attack,release):
 y=y.copy();a=min(span(attack),len(y)//2);d=min(span(release),len(y)//2)
 if a:y[:a]*=np.linspace(0,1,a)[:,None]
 if d:y[-d:]*=np.linspace(1,0,d)[:,None]
 return y
def cutmix():
 bed,atmo,voice=[np.zeros((N*B,2),'f')for _ in range(3)]
 log=dict(score=[],fx=[],cast=[],library=sha(I/'lotus2/guard/Sounds.mkf'))
 def add(buf,when,y,lv,f1,f2,pan=0.):
  l=span(when);m=buf[l:l+len(y)]
  y0=fade(y,f1,f2)[:len(m)]
  m[:]+=y0*gain(y,lv)*np.array([1-max(0,pan),1+min(0,pan)])
 def raw(k,when,d,lv,r):
  path=source(k);y=read(path)[:span(d)]
  assert len(y)>=span(d)-1
  add(bed,when,y,lv,.008,r)
  log['score'].append(dict(n=k,file=rel(path),sha=sha(path),start=when,duration=d,offset=0))
 def fx(k,when,lv,pan=0.,off=0.,dur=99.,l=.007,r=.066):
  q=stock(k)[span(off):span(off+dur)];assert len(q)>4,k
  add(atmo,when,np.stack([q,q],1),lv,l,r,pan)
  log['fx'].append(dict(k=k,at=when,duration=len(q)/sr,gain=lv))
 def duck(buf,control):
  times,values=zip(*sorted(control))
  buf*=10**(np.interp(np.arange(len(buf))/sr,times,values)[:,None]/20)
 # Each original melody begins on its first note. Wind and water bridge the two changes.
 m0=t['b1']-.07;m1=t['f4']+.31;m2=t['w1']-.27
 raw(70,m0,t['e3']+1.78-m0,-25.5,4.4)
 raw(37,m1,33.69,-23.9,.065)
 raw(37,m1+33.65,t['u4']+.69-(m1+33.65),-23.9,1.38)
 raw(77,m2,N/24-m2,-23.65,1.6)
 duck(bed,[(0,0),(t['b2']-.1,0),(t['b2']+.5,-3),(t['b4']+.14,-3),(t['b4']+1.2,0),(t['d1']-.4,0),(t['d1']+.91,-5.2),(t['c3'],-4.6),(t['c3']+1.4,-2),(t['e2'],-2),(t['f1'],0),(t['g1']-.81,0),(t['g2'],-1.7),(t['g4'],-2.45),(t['l1']-.52,-2.45),(t['l1'],0),(t['m3'],0),(t['i3'],-2.5),(t['i4'],-2.5),(t['t4'],0)])
 fx(103,.0,-27.9,.08,0,4.7,.6,1.24)
 fx(255,.08,-28.4,-.13,0,6.42,.38,1.07)
 fx(256,5.4,-31,.19,0,5.,.78,.83)
 fx(103,8.1,-32,-.09,0,4.8,1.06,1.2)
 fx(256,9.9,-35,.06,0,4.82,.62,1.53)
 fx(255,13.43,-36,-.1,.9,5.46,1.03,1.86)
 fx(94,t['b2']-.013,-27.1,.09,0,.31,.005,.08)
 fx(69,t['b4']+.61,-32,-.22,0,1.68)
 fx(70,t['c1']+1.25,-30,.33,0,1.37)
 fx(68,t['c2']+.21,-33,-.41,0,1.12)
 fx(256,t['d2']-.035,-34,.32,.08,.69,.045,.35)
 fx(78,t['d3']+.013,-32,.15)
 fx(103,t['e1']-.8,-33,.24,0,4.72,1.05,.92)
 fx(256,t['e2']+1.91,-39,-.15,0,3.4,.95,1.23)
 fx(103,t['e4']-.65,-39,.34,.31,4.05,.95,.68)
 fx(256,t['f1']+.23,-37,.35,.07,5.,.67,1.3)
 fx(103,t['f2']+1.31,-35,-.13,.4,3.21,.57,.67)
 fx(135,t['f4']+.045,-22.5,-.29)
 fx(219,t['g2']-.84,-19.3,.44);fx(15,t['g2'],-15.7,-.06)
 fx(92,t['g3']+.08,-23.6,-.29)
 fx(219,t['l1']-.017,-18.45,.37)
 fx(1,t['l2']-.093,-18.9,-.23)
 fx(37,t['l3']-.17,-18.3,-.22);fx(1,t['l3']+.024,-17.6,-.09)
 fx(91,t['l3']+.21,-17.3,.15);fx(186,t['l3']+.35,-21.3,.15)
 fx(256,t['o2']-.01,-28,.11,0,.75,.004,.39)
 fx(258,t['m2']+.06,-19.2,.38)
 fx(103,t['m3']-.2,-29,.3,0,4.52,.73,.58)
 fx(101,t['i3']+.027,-17.7,.14)
 fx(103,t['i3']+.65,-25,-.23,0,3.55,.35,.94)
 fx(261,t['i4']-.045,-21.8,-.26,0,.82,.005,.36)
 fx(1,t['y1']+.12,-21,.4);fx(261,t['y2']+.1,-24,-.22,0,.58)
 fx(1,t['y3']+.1,-23,-.16);fx(92,t['y4']+.08,-20,-.22)
 fx(256,t['y4']+.04,-31,.21,.22,2.3,.08,.55)
 fx(37,t['r2']-.41,-22,-.13);fx(1,t['r2']-.15,-20,.14);fx(261,t['r2'],-20,.11,.08,.58)
 fx(94,t['r3']+.44,-28);fx(94,t['s1']+.04,-32);fx(94,t['s1']+.41,-33);fx(1,t['s2']-.25,-19.2)
 fx(15,t['s2'],-18);fx(1,t['s3']-.09,-20);fx(91,t['s3']+.18,-18)
 fx(92,t['s4']-.07,-21)
 fx(103,t['t1']-.45,-22.9,.2,0,5.2,.46,1.24);fx(101,t['t1']+.19,-20.15,-.25)
 fx(261,t['t2']+.23,-18,-.26);fx(103,t['t3']-.91,-26,.03,.1,4.85,.68,1.82)
 fx(256,t['t4']+.12,-35,.04,0,3.75,.06,.85)
 fx(94,t['u1']+.05,-28);fx(94,t['u1']+.43,-27);fx(94,t['u1']+.81,-26)
 fx(37,t['u2']+.15,-18);fx(1,t['u2']+.42,-19);fx(91,t['u3'],-18)
 fx(261,t['u3']+.18,-20,.22,0,.75);fx(186,t['u4']-.15,-19,.15);fx(256,t['u4']-.08,-33,.32,0,3.71,.09,1.23)
 fx(94,t['w2']+.88,-33);fx(94,t['w2']+1.56,-34)
 fx(255,t['j4']-.69,-40,.25,.74,4.47,.95,1.53)
 fx(70,t['j4']+2.09,-33,.25)
 fx(78,t['w4']+.86,-37,.18)
 fx(69,t['v4']+1.11,-32,-.29)
 dry=E/'audio/preview/yu_hang_voice/s31/lines'
 for k,a in [(3,t['b2']+.12),(4,t['b3']+3.43)]:
  p=dry/f's31_0{k}.wav';v=read(p)
  add(voice,a,v,-16.5,.035,.052)
  log['cast'].append(dict(file=rel(p),sha=sha(p),start=a))
 log['pending']=[0,4,5,6,7,8]
 if (U/'delivery.json').exists():
  for z in rd(U/'delivery.json'):
   p=R/z['file'];i=z['line'];a,b,text=words[i]
   assert z['sha']==sha(p)and z['text']==text
   v=read(p)[span(z['in']):span(z['out'])]
   assert len(v)<span(b-a+.16)
   add(voice,a,v,-16.2,.012,.053);log['cast'].append(z);log['pending'].remove(i)
 for label,buf in [('bed',bed),('atmo',atmo),('voice',voice),('mix',fade(bed+atmo+voice,.12,.42))]:
  sf.write(U/(label+'.wav'),buf,48000,subtype='FLOAT')
 for row in log['score']:
  x=read(R/row['file'])[span(.03):span(.63)].flatten()
  y=bed[span(row['start'])+span(.03):span(row['start'])+span(.63)].flatten()
  row['corr']=float(np.corrcoef(x,y)[0,1]);assert row['corr']>.999
 wr(U/'score.json',log);print('score',[(r['n'],ts(r['start']))for r in log['score']],len(log['fx']))
if __name__=='__main__':board();cutmix()

