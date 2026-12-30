"""水阵补测。拉开压板侧面的退距，把全身尺度替身放回画幅内。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from shoals import *
if __name__=='__main__':
    src,ver,*keys=sys.argv[sys.argv.index('--')+1:]
    folder=D/ver;folder.mkdir(exist_ok=True)
    for k in keys:
        _,m,s=load(src,k)
        lens(s,m,k)
        m['守阵足位']=feet(s,m,False)
        persist(folder,k,s,m)
