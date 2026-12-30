from canopyreview import *
from inkmix import read as decode
V=I/'reed2/soliloquy'
def sound():
 y=np.zeros((N*2000,2),'f');spoken=np.zeros_like(y);cues=[];lines=[]
 def put(tag,s,t,lv,l=.006,r=.064,cast=False):
  if s.ndim==1:s=np.stack([s,s],axis=1)
  i=round(t*sr);piece=(spoken if cast else y)[i:i+len(s)];q=s[:len(piece)].copy()
  dur=len(q)/sr
  piece+=fade(q,min(l,.38*dur),min(r,.46*dur))*gain(q,lv)
  cues.append((tag,t,lv))
 def music(idx,t,d,l,r,level):
  f=next(v for v in rd(I/'rim/score.json')['score']if v['n']==idx)
  q=R/f['file'];assert sha(q)==f['sha']
  a,h=sf.read(q,always_2d=True,dtype='float32');a=resample_poly(a,sr,h,axis=0)
  assert len(a)>round(d*sr)-3
  put('track '+str(idx),a[:round(d*sr)],t,level,l,r)
 def fc(offset,events):
  for n,t,db in events:
   effect=stock(n)
   if n==261:effect=effect[:round(sr*.42)]
   put(n,effect,offset+t,db-{69:6,70:6,68:6,261:5.8,219:2,258:3,15:1.6,256:3}.get(n,0),.008,.144 if n==261 else .072)
 e,a,f,c,walk,d=72,87,99.5,113,123,152
 q=I/'first_light'
 # Use existing game ambience and tracks from the reviewed island opening, with the eye insert restored.
 at=decode(q/'atmo.wav')
 assert at.shape[0]>=round(59*sr)
 y[:round(45.5*sr)]+=fade(at[:round(45.5*sr)].copy(),.12,.21)
 put('forest',at[round(38.86*sr):round(45.407*sr)],45.13,-35,.31,.41)
 put('forest bridge',at[round(45.625*sr):round(58.958*sr)],56.1,-34.45,.145,.48)
 put(103,stock(103)[:round(4.68*sr)],66.996,-34.6,.84,1.002)
 put(256,stock(256)[:round(5.72*sr)],50.83,-35.5,.71,.86)
 fc(0,[(78,52.93,-38),(256,54.18,-37),(256,64.091,-37)])
 music(70,12.47166,50.97,.012,4.41,-25.9)
 music(37,e+4.135,33.702,.012,.037,-25.45)
 music(37,e+37.805,13.423,.034,2.41,-25.5)
 music(77,walk+8.66,39.34,1.547,2.21,-25.24)
 put(255,stock(255)[:sr*4],149.39,-35.8,1.1,1.52)
 fc(e,[(103,.04,-34),(94,.692,-31),(256,1.002,-35),(135,1.83,-26),(94,2.54,-30),(135,3.412,-26),(219,4.58,-22),(15,5.374,-16),(92,5.628,-23),(94,6.345,-26),(94,6.78,-27),(219,7.963,-23.8),(1,8.323,-22),(92,8.736,-24),(91,8.948,-20.8),(261,8.998,-24),(94,10.041,-29),(1,11.52,-21),(15,11.994,-18.5),(37,12.121,-24),(94,12.892,-25),(94,13.783,-27),(94,14.54,-29)])
 fc(f,[(256,.024,-33),(94,.643,-29),(258,1.237,-22),(94,1.827,-25),(1,2.951,-19),(15,3.364,-16),(94,3.657,-25),(256,4.376,-34),(103,5.211,-27.1),(101,6.03,-19.4),(91,6.862,-21.5),(92,7.033,-23.2),(94,7.473,-25),(103,7.763,-26),(101,8.092,-22.3),(94,8.293,-25),(256,9.814,-35),(94,11.536,-28),(94,12.447,-27),(258,12.799,-24)])
 fc(walk,[(256,.11,-38),(103,1.019,-32),(69,4.53,-34),(70,6.89,-33),(255,7.41,-35),(78,9.732,-36),(103,11.044,-34),(255,12.987,-32),(68,15.931,-36),(256,17.224,-38),(255,18.24,-31),(70,21.135,-32),(255,22.441,-30),(256,24.312,-37),(255,26.379,-32)])
 for hit in [8.71,9.31,9.89,10.455,11.067,11.681,12.366,13.019,13.542,14.116,14.641,15.208,15.78,16.26,16.793,17.496,18.151,18.799,19.379,19.982,20.6,21.215,21.817,22.448,23.122,23.785,24.465,25.028,25.624,26.231,26.857,27.468,28.02,28.64]:
  put(94,stock(94)[:11065],walk+hit+(.796 if hit<28.1 else .57),-34.15+1.44*np.sin(hit*5)+4.8*np.exp(-((hit-13.22)/1.16)**2),.004,.083)
 fc(a,[(103,.036,-34),(135,.68,-27),(219,2.897,-21),(15,3.583,-15),(92,3.711,-21),(94,4.16,-25),(1,5.11,-19.4),(37,5.36,-20),(91,5.56,-17.9),(186,5.87,-23.6),(135,6.83,-24),(219,7.927,-21),(1,8.346,-23),(92,8.718,-24),(94,8.98,-26),(37,9.271,-20),(91,9.489,-18),(186,9.616,-21.8),(94,10.966,-30),(94,11.477,-29),(256,11.71,-34)])
 fc(c,[(94,.531,-29),(219,1.009,-22),(1,1.932,-21),(15,2.465,-16.3),(91,2.507,-19),(94,2.875,-28),(91,3.52,-21),(94,4.247,-26),(1,5.092,-21),(15,5.535,-16.3),(92,5.812,-23),(94,6.306,-26),(94,6.776,-25),(94,7.174,-25),(37,7.962,-19),(1,8.063,-20.5),(91,8.249,-17.4),(261,8.344,-22.5),(186,8.685,-21),(91,9.339,-24)])
 fc(d,[(255,.11,-36),(94,.539,-30),(94,1.13,-30),(94,1.731,-30),(94,2.304,-31),(70,3.749,-36),(78,5.025,-37),(255,6.72,-37),(68,9.938,-38),(255,11.532,-34),(70,15.662,-37)])
 # Existing breaths from the same character's rushes. No earlier footage or music track.
 for tag,start,stop,at,level in [('32_g1',10.136,12.129,106.526,-21.1),('32_g2',4.445,6.074,122.642,-22.27)]:
  src=I/'rim/film/cut'/(tag+'.wav')
  put('breath:'+tag,decode(src)[round(start*sr):round(stop*sr)],at,level,.07,.193)
 def voice(p,frm,to,when,words,inner=True,level=-15.8,amp=1):
  q=decode(p)[round(frm*sr):round(to*sr)].copy()
  if amp!=1:q=resample_poly(q,round(1000*amp),1000,axis=0)
  if inner:
   q=fade(q,.004,.029)
   # dry centre. Only a quiet tail is spread out, never the consonants.
   v=q.mean(1);q=np.stack([v,v],1)
   tail=np.zeros((len(q)+8400,2),'f');tail[:len(q)]=q
   for n,g in [(3370,.075),(5012,.043),(7251,.028)]:
    for h in [0,1]:tail[n+h*563:n+h*563+len(q),h]+=v*g
   q=tail
  tag='（心声）' if inner else ''
  put(tag+words,q,when,level,.009,.067 if inner else .114,True)
  lines.append(dict(src=rel(p),sha=sha(p),begin=frm,end=to,at=when,stop=when+len(q)/sr,text=words,inner=inner,stretch=amp))
 voice(I/'rim/film/cut/31_g1.wav',8.27,10.498,7.765,'瞧前头，快到了！',False,-15.8)
 for r,text in zip(rd(q/'score.json')['cast'],['总算靠岸了。逍遥老弟，你可要早去早回啊！','谢谢啦！']):
  p=R/r['file'];assert sha(p)==r['sha'];voice(p,0,len(decode(p))/sr,r['start'],text,False,-16.28)
 if (V/'aligned.json').exists():
  mode='retimed'
  for r in rd(V/'aligned.json'):
   p=R/r['src'];assert sha(p)==r['sha'];voice(p,r['begin'],r['end'],r['at']+float(np.interp(r['at'],[24,43,54,63],[0,5.333,7.184,9])),r['text'])
 else:
  mode='archive'
  lib=rd(W/'audition.json')
  def archive(key,t0,t1,when,words,stretch=1):
   v=lib[key]
   assert t0>=v[0]-.00001 and t1<=v[1]
   voice(R/v[2],t0-v[0],t1-v[0],when,words,amp=stretch)
  archive('065_2',0,.527,48.497,'咦？')

  archive('115_6',7.47,9.18,61.07,'不，不对啊……')
  archive('071_1',9.8,10.611,72.311,'天哪！')
  archive('094_5',18.26,20.204,73.744,'开……什么玩笑！')
  voice(E/'_internal/arc10_v4/speech/095_3_el/result.mp3',1.288,1.622,85.95,'拼了！',amp=1.045)
 scale=np.ones(len(y),'f')
 for r in lines:
  lo=round(r['at']*sr);hi=round(r['stop']*sr)
  gain0=.48 if r['inner']else .635
  a=round(.19*sr);b=round(.32*sr)
  duck=scale[lo-a:hi+b]
  duck[:]=np.minimum(duck,np.interp(np.arange(len(duck)),[0,a,a+hi-lo,a+hi-lo+b],[1,gain0,gain0,1]))
 y*=scale[:,None]
 for name,z in [('review',y+spoken),('dialogue',spoken),('backing',y)]:sf.write(W/(name+'.wav'),z,sr,subtype='FLOAT')
 wr(W/'mix.json',dict(mode=mode,voice=lines,cues=cues))
if __name__=='__main__':sound()
