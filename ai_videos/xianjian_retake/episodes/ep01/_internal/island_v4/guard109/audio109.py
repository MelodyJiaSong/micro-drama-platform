from base109 import *
import struct,io,soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0,str(F))
from mix108 import fade,rms,gain,integrated,ix,SR,samples,env
bank=(G/'hold/Sounds.mkf').read_bytes()
def stock(n):
 a,b=struct.unpack_from('<II',bank,n*4)
 x,h=sf.read(io.BytesIO(bank[a:b]),dtype='float32',always_2d=True)
 return resample_poly(x.mean(axis=1),SR,h).astype('float32')[:,None]
def put(y,z,t,db=None,l=.012,r=.045):
 n=ix(t);z=z[:len(y)-n].copy()
 if not len(z):return
 if db is not None:z*=gain(db-rms(z))
 y[n:n+len(z)]+=fade(z,l,r)
def piece(k,a,b):return samples(F/('G%02d'%k)/'original.mp4')[ix(a):ix(b)]
def audio():
 # Keep timing through G09. Recut the original wide angle and bus in place.
 start=2117/24
 assert abs(start-rd(F/'edit.json')[9]['t'])<.0001
 duration=start+11
 n=np.zeros((ix(duration),2),'f')
 n[:ix(start)]=sf.read(F/'native.wav',dtype='float32')[0][:ix(start)]
 a=65;b=72.625
 n[ix(a):ix(b)]=0
 put(n,piece(7,39/24,222/24)*gain(-.8),a,l=.026,r=.02)
 last=n[ix(start-.118):ix(start)];fade(last,0,.118)
 y=n[ix(start):]
 # Only editing existing field sound, no speech generation or replacement.
 old=samples(F/'G10/original.mp4')
 fx=old[ix(.835):ix(4.335)]
 fast=sp.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af','atempo=1.30','-ar','48000','-ac','2','-f','f32le','-'],input=fx.tobytes(),capture_output=True,check=True)
 whoosh=np.frombuffer(fast.stdout,dtype='<f4').reshape(-1,2)
 put(y,whoosh,0,-24,.055,.08)
 put(y,old[ix(1.55):ix(3.24)],2.49,-22,.16,.31)
 put(y,old[ix(3.38):ix(6.92)],3.59,-25,.32,.38)
 put(y,stock(15),2.678,-22)
 put(y,piece(6,5.64,6.9),2.685,-24.5,.025,.21)
 put(y,piece(7,.26,.76),3.44,-24,.018,.10)
 put(y,stock(15),3.62,-27)
 put(y,old[ix(164/24):ix(200/24)],5.5,None,.065,.009)
 # Spoken words are native. The previous shot reverses screen direction. Keep audio only for the rough cut.
 put(y,piece(11,.456,1.143),7,-28,.008,.07)
 put(y,piece(6,.295,.66),7.26,-28,.02,.042)
 put(y,piece(11,2.66,3.22),7.592,-25,.03,.138)
 put(y,piece(11,4.07,4.67),8.224,-19,.02,.08)
 put(y,stock(1),8.351,-26)
 put(y,stock(186),8.51,-25)
 put(y,piece(11,1.87,2.544),8.57,-30,.04,.137)
 put(y,piece(11,4.757,6.0),9.29,-21,.2,.12)
 put(y,piece(7,9.07,10),10.067,-30,.13,.12)
 put(y,piece(6,.23,4.43),6.79,-42,.45,.19)
 # Keep the established game score, original downbeat and sample-accurate loop.
 music=np.zeros_like(n)
 mi=rd(F/'mix.json')
 enter=ix(mi['attack'])
 music[:enter]=sf.read(F/'music.wav',dtype='float32')[0][:enter]
 g=D/'_internal/music/original/037.wav';assert sha(g)==mi['source'][rel(g)]
 score=samples(g);pos=enter;length=ix(33.671);ov=ix(.014)
 while pos<len(n):
  z=score[:min(length+ov,len(n)-pos)].copy();z*=gain(-24.8-rms(score))
  fade(z,0 if pos==enter else .014,.014 if pos+len(z)<len(n)else 1.74)
  music[pos:pos+len(z)]+=z
  pos+=length
 for l,h,lev in [(83.087,84.697,-6),(start+.2,start+4.6,-2.3),(start+5.93,start+7.08,-9)]:
  env(music,[(l-.29,1),(l,gain(lev)),(h,gain(lev)),(h+.46,1)])
 z=n+music
 from scipy import ndimage
 z*=gain(-17.82-integrated(z)['LUFS'])
 mx=ndimage.maximum_filter1d(abs(z).max(axis=1),ix(.027))
 sm=ndimage.gaussian_filter1d(np.minimum(1.,.82/np.maximum(mx,.00001))[::48],sigma=4)
 z*=np.interp(np.arange(len(z)),np.arange(0,len(z),48),sm)[:,None]
 fade(z,.035,.15)
 for file,pcm in [('premix',z),('direct',n),('music',music)]:sf.write(W/(file+'.wav'),pcm,SR,subtype='FLOAT')
 print(integrated(z));save(W/'audio.json',dict(src=sha(F/'G10/original.mp4'),music=sha(g),native=[164/24,200/24],at=start+5.5,time=duration,stock=hashlib.sha256(bank).hexdigest(),loudness=integrated(z)))
if __name__=='__main__':audio()

