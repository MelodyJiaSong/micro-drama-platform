from sluice_tools import *
C=Cut();marks=[];cues=[];layers=[];offset={}
def prior(key,ending):
    return rel(next((pack('ep1_s1_'+key).parent/'renders').glob('*/*_'+ending+'.mp4')))
def mark(n,t,title,detail,photo=None):
    assert not marks or t>marks[-1]['t'],(marks[-1],n,t)
    marks.append(dict(shot='st'+str(n),t=round(t,5),title='S1 · st%d · '%n+title,detail=detail,chapter='s1',flag='pending',photoAt=photo))
def shot(k,i,o,why,db=None,*,length=None,grade='',zoom=1,pan=.5,tilt=.5,inf=.035,outf=.035,points=None):
    time=C.put(k,i,o,grade=grade,zoom=zoom,pan=pan,tilt=tilt,comment=why,length=length)
    if db is not None:
        l=frames(i)/24;r=frames(o)/24
        speed=(r-l)/(C.total-time)
        if abs(speed-1)<1e-5:speed=1
        layers.append(((k,time,l,r-l,db,(inf,outf)),dict(speed=speed,why=why,points=points)))
    return time
def sound(*a,**kw):layers.append((a,kw))
def push(n,amount,x=.5,y=.5):
    return f",scale=2880:1620:flags=bicubic,format=yuv444p,zoompan=z='1+{amount}*(1-cos(PI*min(1,on/{n})))*0.5':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d=1:s=1280x720:fps=24,format=yuv420p"
light='eq=saturation=.945:brightness=.002:contrast=1.018,colorbalance=rm=-.008:bm=.010'
bed='eq=saturation=.908:brightness=.004:contrast=1.003,colorbalance=rm=-.014:bm=.013'
