from inkrefs import *
import io,soundfile as sf, numpy as np,struct
from scipy.signal import resample_poly
from functools import lru_cache
bank=(I/'lotus2/guard/Sounds.mkf').read_bytes()
@lru_cache(75)
def stock(k):
 a,b=struct.unpack_from('<2I',bank,k*4)
 x,r=sf.read(io.BytesIO(bank[a:b]),dtype='float32',always_2d=True)
 return resample_poly(x.mean(axis=1),48000,r).astype('f')
def sample(keys):
 y=np.zeros((len(keys),48000),'f')
 for i,k in enumerate(keys):
  try:
   a=stock(k);v=a[:43300];y[i,:len(v)]=v/max(.001,float(abs(v).max()))*.78
  except:continue
 return y.flatten()
if __name__=='__main__':
 for i,keys in enumerate([[255,73,349,256,103,343,62,329,72,336,214,339,65,302,64,69,338,70,78,98,135],list(range(54,78)),list(range(95,119))]):
  sf.write(U/f'listen{i}.wav',sample(keys),48000)
