from common111 import *
sys.path.insert(0,str(I/'guard109'))
from audio109 import stock,put,fade,rms,gain,ix,SR,integrated,samples,env
from base109 import G
import numpy as np,soundfile as sf
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
def protect(y):
 m=maximum_filter1d(np.max(abs(y),axis=1),ix(.034))
 v=gaussian_filter1d(np.minimum(1.,.78/np.maximum(m,.00001))[::48],sigma=4)
 y*=np.interp(np.arange(len(y)),np.arange(len(v))*48,v)[:,None]
def tail():
 x=sf.read(V/'mix.wav',dtype='float32',start=94*SR)[0]
 m=read(E/'previews/ep03_spell_game111/_internal/replays.json')['actions'][2]['events']
 assert m==[[1000228,5],[1000348,1],[1000708,186]]
 key=(m[2][0]-m[1][0])/1000
 hit=3+38/24
 t=hit+key
 env(x,[(0,0),(hit,.0),(hit+.22,-1.7),(t-.04,-6.8),(t+.26,-8.3),(t+.65,-5.9),(t+1.1,-2),(t+1.44,-.9),(t+1.68,0)],True)
 call=stock(186)
 put(x,call,t,-24.5,.004,.07)
 protect(x)
 sf.write(W/'tail.wav',x,SR,subtype='PCM_24')
 print(t+94,integrated(x),rms(call),np.max(np.abs(x)))
 save(W/'cry.json',dict(bank=sha(G/'hold/Sounds.mkf'),event=186,length=len(call)/SR,attack=hit+94,cry=t+94,lag=key,source=m,sha=sha(W/'tail.wav')))
if __name__=='__main__':tail()
