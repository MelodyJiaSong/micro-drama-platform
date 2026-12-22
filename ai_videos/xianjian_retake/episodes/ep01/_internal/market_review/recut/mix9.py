from timeline9 import *
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from picture9 import ff
def dec(f,t=0,n=0):
 cmd=['ffmpeg','-v','error','-nostdin','-ss',str(t),'-i',str(f)]
 if n:cmd+=['-t',str(n)]
 return np.frombuffer(subprocess.check_output(cmd+['-vn','-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2).copy()
def loud(a):
 data=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-v','info','-f','f32le','-ar','48000','-ac','2','-i','-','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],input=a.astype('float32').tobytes(),stderr=subprocess.PIPE,check=True)
 s=data.stderr.decode('utf8','replace').split('Summary:')[-1]
 return float(re.search(r'I:\s+(-?[\d.]+) LUFS',s)[1]),float(re.search(r'Peak:\s+(-?[\d.]+) dBFS',s)[1])
def smooth(a,f=.025,t=.03):
 for x,d in [(a,f),(a[::-1],t)]:
  z=min(len(x),round(d*48000))
  if z:x[:z]*=(np.sin(np.linspace(0,np.pi/2,z))**2)[:,None]
 return a
def rms(y):return max(-95,float(10*np.log10(1.e-10+(y*y).mean())))
def amp(db):return 10**(db/20)
def gain(x,db):return x*amp(min(db-rms(x),10))
def filt(x,lo,hi):
 return sosfilt(butter(2,[lo,hi],btype='bandpass',fs=48000,output='sos'),x,axis=0).astype(np.float32)
def memory(x):
 z=filt(x,260,4930)
 z=gain(z,-24)
 res=z.copy()
 for delay,g in [(3360,.18),(6160,.13),(9840,.1),(13200,.065),(17600,.05)]:
  res[delay:]+=z[:-delay]*g
 return res
def run(o):
 n=o['frames']*2000;dx=np.zeros((n,2),'float32');amb=np.zeros_like(dx);music=np.zeros_like(dx)
 stems=[sf.read(rd/f'dx{i}.wav',dtype='float32')[0]for i in range(18)]
 cues={u['id']:u for u in o['cues']}
 def time(k):return cues[k]['a']
 def end(k):return cues[k]['b']
 def begin(ns):return next(z['t']for z in o['chapters']if z['id']=='s'+str(ns))
 def put(bus,t,y):
  start=round(t*48000);stop=min(n,start+len(y));bus[start:stop]+=y[:stop-start]
 def smp(i,a,b):return stems[i][round(48000*a):round(48000*b)].copy()
 # Coalesce all adjacent production audio segments before adding fades.
 chunks=[]
 # Leave a look after the hesitant reply, and silence the premature till sound before the price.
 st=stems[6];a=round(8.98*48000);tail=st[a:].copy()
 st[a-23808:]=0
 st[a-23808:a-23808+len(tail)]=smooth(tail,.028,.03)
 st=stems[16];st[279*2000:round(12.28*48000)]=0
 for z in o['clips']:
  start=z['at'];cnt=z['count']
  if z['audio'] is not None:
   if chunks and chunks[-1][0]==z['ix']and chunks[-1][1]+chunks[-1][3]==z['audio'] and chunks[-1][2]+chunks[-1][3]==start:chunks[-1][3]+=cnt
   else:chunks.append([z['ix'],z['audio'],start,cnt])
 for i,a,at,cnt in chunks:
  y=stems[i][a*2000:(a+cnt)*2000].copy()
  if len(y)<cnt*2000:y=np.pad(y,((0,cnt*2000-len(y)),(0,0)))
  smooth(y,.018,.025);put(dx,at/24,y)
 fxmeta=[]
 for z in o['clips']:
  if '_st' not in z['key']:continue
  i=z['ix'];a,bb=z['frames'];start=z['at']/24
  y=dec(z['path'],a/24,(bb-a)/24);target=-37 if z['audio'] is not None else -31.5
  if z['ix']==16:target=-38
  if z['ix']==17:target=-32
  if i==8:target=-39
  if i==3:target-=3
  if i in (9,17):target-=5
  if i==10:target-=4
  y=gain(filt(y,76,13500),target);put(amb,start,smooth(y,.058,.085));fxmeta.append((z['key'],round(start,2),round(rms(y),1)))
 # Quiet spill from water, the field and the market runs underneath dialogue cuts.
 for pos,src,a,h,db in [(begin(8)-.6,2,.25,3.1,-39),(begin(9)-.52,6,.11,2.1,-40),(begin(10)-1.05,9,10.99,12.94,-40),(begin(11)-.8,10,.25,2.22,-40),(begin(14)-.8,14,.1,3.56,-37),(begin(15)-1,14,.8,3.3,-40),(begin(16)-.45,16,5.78,7.56,-41)]:
  put(amb,pos,smooth(gain(smp(src,a,h),db),.31,.41))
 # At the dock retain its own water and labour ambience.
 t=next(x['at']/24 for x in o['clips']if x['key']=='ep1_s14_g1')
 put(amb,begin(16)+7.6,smooth(gain(smp(16,5.5,6.68),-41),.15,.15))
 put(amb,t,smooth(gain(smp(14,.16,3.7),-33.5),.16,.31))
 for k in (38,41,52):
  a=round((time(k)-.064)*48000);stop=round((end(k)+.29)*48000)
  x=dx[a:stop].copy();new=memory(x);mask=smooth(np.ones_like(new),.064,.15)
  dx[a:stop]=x*(1-mask)+new*mask
 x=smp(4,1.237,2.79)
 put(dx,time(93),smooth(memory(x)*.89,.042,.056))
 t=next(x['at']/24 for x in o['clips']if x['key']=='ep1_s16_st5')
 put(amb,max(t+1.89,end(58)+.11),smooth(gain(sf.read(rd/'dx16.wav',dtype='float32',start=round(9.51*48000),stop=round(12.24*48000))[0],-31.8),.16,.095))
 # No electronic ostinato under the family discussion. Original tune is a low, short quotation outside.
 songs=read(b/'mix.json')['tracks'];tracks=[]
 def song(ix,st,en,offset,db,attack,tail,lpf=None):
  r=songs[ix];assert sha(r['file'])==r['sha']
  x=dec(r['file'],offset,en-st)
  assert len(x)>=(en-st)*48000-3700,(ix,len(x),en-st)
  if lpf:x=filt(x,88,lpf)
  y=gain(x,db);smooth(y,attack,tail)
  put(music,st,y)
  tracks.append(dict(id=ix,path=r['file'],sha=r['sha'],start=st,end=en,offset=offset,gain=round(db-rms(x),2),filter=lpf))
 song(3,0,begin(8)+3,3,-37.1,.61,3.8)
 song(1,begin(8)-1.34,begin(8)+14,.78,-42,1.52,4.1,1650)
 song(3,begin(8)+10.3,begin(9)+2.4,35,-36.3,2.8,3.95)
 song(2,begin(9)-.8,time(23)+1.2,11,-36.3,2.3,2.2)
 song(4,time(23)-1.38,begin(10)+.38,1.36,-36,2.12,2.6)
 song(2,begin(10)+.48,begin(11)+3.09,49,-38.1,2.4,3.24)
 song(3,begin(11)-.56,begin(12)+1.58,89,-36,2,3.1)
 song(2,begin(12)-.95,begin(13)+1.03,73,-37.8,2.33,2.61)
 song(3,begin(13)-1.23,begin(14)+4.4,122,-35.8,1.98,3.12)
 song(1,begin(14)-.65,begin(14)+17,.8,-42.1,2.3,4.5,1370)
 song(3,begin(14)+6.6,begin(15)+2.02,166,-38.5,3.98,3.22)
 song(4,begin(15)-.82,begin(16)+14.94,0,-36,1.82,4.23)
 song(2,begin(16)+10,n/48000,3.8,-34.3,5.94,2.1)
 mask=np.ones(n,dtype='float32')
 for c in o['cues']:mask[round(48000*c['a']):round(48000*c['b'])]=0
 music*=(1+.31*uniform_filter1d(mask,48481))[:,None]
 z=dx+amb+music;smooth(z,.034,.32)
 a,b0=loud(z);z*=amp(-16.8-a);mx=np.abs(z).max(axis=1)
 z*=uniform_filter1d(1/np.maximum(1,maximum_filter1d(mx,size=3751)/.745),1961)[:,None]
 il,tp=loud(z);print('sound',il,tp,fxmeta,flush=True);assert -18.4<il<-15.4 and tp<-.85
 sf.write(rd/'mix.wav',z,48000,subtype='PCM_24')
 save(rd/'mix.json',dict(edl=sha(rd/'edit.json'),sha=sha(rd/'mix.wav'),tracks=tracks,bridges=fxmeta,dialogue=chunks,lufs=il,peak=tp))
if __name__=='__main__':run(read(rd/'edit.json'))
