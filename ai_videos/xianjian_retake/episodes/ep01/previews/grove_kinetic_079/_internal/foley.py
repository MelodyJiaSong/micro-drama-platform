"""Cut and mix existing on-location-style effects from the project's unscored takes."""
from pathlib import Path
import numpy as np, math, subprocess as sp, json
from scipy import signal as sig
from functools import lru_cache
import soundfile as sf
from geo import HERE,OUT,ROOT
F=HERE.parents[2]/'_internal/island_v4'
SR=48000
def frame(t):return round(t*SR)
def amp(db):return 10**(db/20.)
def db(v):return 20*np.log10(np.maximum(1.e-9,v))
@lru_cache(18)
def original(k):
    folder='film108' if k<20 else 'film109' if k<40 else 'double110'
    src=F/folder/f'G{k%20:02}'/'original.mp4'
    args=['ffmpeg','-v','error','-nostdin','-i',str(src),'-vn','-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(sp.check_output(args),'<f4').reshape(-1,2).astype('f8')
def detail(k,start=0.,end=16.,step=.05):
    y=original(k)[frame(start):frame(end)]
    n=round(1./step)
    print('take',k)
    for i in range(0,len(y),SR):
        ts=(i/SR)+start
        def rms(a):return int(round(db(np.sqrt(np.mean(a*a)))))
        line=[rms(y[j:j+frame(step)]) for j in range(i,min(i+SR,len(y)),frame(step))]
        print(f'{ts:5.2f}',' '.join('%02d'%(-v) for v in line))
def grit():
    for k in [6,7,8,9,10,11,30,31,52]:detail(k)

