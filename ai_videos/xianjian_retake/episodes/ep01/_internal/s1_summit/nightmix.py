from nightfall import *
from editing import Cut, SR, amp, fades, envelope, read_audio, rate,add,level,decode,loud,outputwav,ffcmd
import numpy as np
from scipy.ndimage import maximum_filter1d,uniform_filter1d
mix=read(work/'edit/mix.json')
movie=film/'s1_summit_cut.mp4'
def edit():
 pad=28
 music=np.zeros((SR*pad,2),np.float32);fx=np.zeros_like(music)
 for i,t in enumerate(mix['tracks']):
  if t['at']>=pad:continue
  start=t['at'];pos=t['source'];duration=t['duration'];points=t['envelope'];slope=t['fade'];dest=fx
  if '两崖之间'in t['why']:
   dest=music;start=0;pos=43.11;duration=11.49;points=[(0,5.3),(1.18,5.5),(2.42,4.6),(4,6.3),(5.32,6.8),(8.8,6.1),(10.25,4.5),(11.44,-2)]
   slope=(.085,.71)
  elif t['file']=='Pal98/3.AVI':
   if start>=24:continue
   dest=music;start=10.95;pos=10.45;duration=13.65;slope=(.4,1.18)
   points=[(0,1.0),(1.2,3.2),(2.5,4.3),(4,3.5),(5,3.5),(8.5,4.8),(11.3,4.3),(13.5,1)]
  else:
   if start>=24.4:continue
   dim=-5.6 if start<10 else -2.0
   if i==6:duration=31/24
   if i==7:start=493/24;pos=11;duration=3.875
   points=[(0,dim)]
  data=rate(read_audio(t['file'],pos,duration),t['speed'])
  add(dest,start,envelope(fades(data,*slope),points)*amp(t['adjustment']+mix['gain']))
 y=music+fx
 peak=np.max(abs(y),axis=1)
 gain=1/np.maximum(1,maximum_filter1d(peak,size=3101)/.76)
 y*=uniform_filter1d(gain,size=3051)[:,None]
 original=decode(work/'edit/mix.wav',duration=26)
 # enter the existing waterfall track just after the outgoing wind ends
 o=int(SR*24.32);l=int(SR*.29)
 blend=np.linspace(0,1,l)[:,None]
 original[:o]=y[:o]
 original[o:o+l]=original[o:o+l]*blend+y[o:o+l]*(1-blend)
 outputwav(original[:25*SR],folder/'opening.wav')
 print('first', loud(original[:25*SR]),'music',loud(music[:SR*10]),'fx',loud(fx[:SR*10]),flush=True)
 save(folder/'mixcheck.json',dict(sources=[x['file']for x in mix['tracks'] if x['at']<24.4],music_start=0,opening=43.11,music_in_10=loud(music[:SR*10]),ambience_in_10=loud(fx[:SR*10]),blendAt=24.32,cut=25,original=sha(movie)))
if __name__=='__main__':edit()
