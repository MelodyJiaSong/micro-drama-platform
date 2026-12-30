from common114 import *
import numpy as np,soundfile as sf
sys.path.insert(0,str(I/'guard109'))
from audio109 import stock,put,fade,rms,gain,ix,SR,samples,integrated,env
U=I/'production45'
def direct(a,b):
 a=ix(a)+4230*2000;b=ix(b)+4230*2000
 return sf.read(U/'assembly/live_mix.wav',start=a,stop=b,dtype='float32')[0]-sf.read(U/'underscore.wav',start=a,stop=b,dtype='float32')[0]
if __name__=='__main__':
 takes=[(42,48),(187.6,192.3),(280,283.42),(374.42,376.36),(52.2,57.1),(131,134.38),(144,148.75),(209,212.1),(229,234.2),(269,274.9),(350,357)]
 parts=[fade(direct(a,b),.014,.045)for a,b in takes];print([round(float(rms(i)),2)for i in parts])
 sf.write(W/'rush.wav',np.vstack(parts),SR)

