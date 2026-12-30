from breezerefs import *
from breezeintro import dest,edits
def lay():
 a=rd(T/'timing.json');N=a['edit'][-1]['stop']
 scoremix=np.zeros((N*B,2),'f')
 intro,s=sf.read(dest/'music.wav',dtype='float32');assert len(intro)==3905*B and s==sr
 scoremix[:len(intro)]+=intro
 hist=[]
 def bed(path,at,until,lv,fadein,fadeout,offset=0):
  raw=wav(str(path));start=round(at*sr);stop=round(until*sr);p=round(offset*sr)
  chunk=raw[p:p+stop-start];assert len(chunk)>=stop-start-1,(path,len(chunk),start,stop)
  y=scoremix[start:start+len(chunk)]
  y+=edge(chunk,fadein,fadeout)[:len(y)]*gain(chunk,lv)
  hist.append(dict(path=rel(path),sha=sha(path),start=at,end=until,source=offset,db=lv))
 t=a['groups']['ep1_s32_g1']['first']/24
 bed(score(70,'A'),t-.63,t+9.26,-25,1.05,.97,2.37)
 bed(score(37,'game'),t+7.73,t+16.85,-23.2,1.3,1.26,.5)
 bed(score(37,'B'),t+15.11,t+36.99,-22.7,1.25,1.39,4.4)
 bed(score(77,'game'),t+35.25,t+43.42,-25,.93,2.2,2.35)
 tm=a['groups']['ep1_s34_g1']['first']/24
 ts=a['groups']['ep1_s38_g1']['first']/24
 bed(I/'lotus2/study.wav',tm+1,tm+1+341+11/24,-23.5,1.2,1.6)
 bed(score(77,'A'),ts-6,ts+39.22,-27,2.25,1.83)
 bed(score(65,'game'),ts+37.34,ts+70.77,-29,1.53,1.61)
 bed(score(65,'B'),ts+68.54,ts+79.33,-28.5,1.43,.77,6)
 bed(score(65,'B'),ts+90.31,ts+121.38,-30.3,1.4,1.6)
 bed(score(77,'game'),ts+119.44,ts+151.42,-28.7,1.5,1.58)
 bed(score(12,'A'),ts+149.52,N/24,-28.4,1.77,2)
 for begin,end,ratio in [(t+u,t+v,.49) for u,v,_ in subs]+[(tm+239.4,tm+243.7,.28),(tm+251,tm+255.75,.36),(tm+278.6,tm+281.4,.25)]:
  y=scoremix[round((begin-.29)*sr):round((end+.29)*sr)]
  y*=1.-ratio*edge(np.ones((len(y),1),dtype='float32'),.31,.35)
 assert np.isfinite(scoremix).all()
 sf.write(T/'underscore.wav',scoremix,sr,subtype='FLOAT')
 assert sf.info(str(T/'underscore.wav')).frames==N*B
 wr(T/'score_plan.json',dict(sha=sha(T/'underscore.wav'),frames=N,opening=edits['music'][:4],beds=hist,windVoices=subs,lightning=a['hits'],note='第一个雷击前交给现场声，最后一声雷和求饶之后再起音乐。未混临时对白或白模声轨。'))
 print('music ready',N,'frames',N/24,'seconds',flush=True)
if __name__=='__main__':lay()
