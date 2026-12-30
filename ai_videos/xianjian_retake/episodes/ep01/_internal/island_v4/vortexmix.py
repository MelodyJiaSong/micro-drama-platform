from vortexreview import *
from inkmix import read as decode
V=W/'soliloquy'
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
 a,b,c,d=63,75.5,86,97
 q=I/'first_light'
 # Use existing game ambience and tracks from the reviewed island opening, with the eye insert restored.
 at=decode(q/'atmo.wav')
 assert at.shape[0]>=round(59*sr)
 y[:round(45.5*sr)]+=fade(at[:round(45.5*sr)].copy(),.12,.17)
 y[round(49.66667*sr):round(49.66667*sr)+round(13.33333*sr)]+=fade(at[round(45.625*sr):round(45.625*sr)+round(13.33333*sr)].copy(),.145,.36)
 put(103,stock(103)[:round(4.68*sr)],58.086,-34.1,.848,1.002)
 put(256,stock(256)[:round(5.72*sr)],44.44,-35.5,.71,.86)
 fc(0,[(78,46.86,-38),(256,47.84,-37)])
 music(70,12.47166,43.94,.012,4.09,-25.9)
 music(37,a+1.815,32.92,.026,1.81,-25.14)
 music(77,d-.223,12.223,.61,1.84,-25.2)
 put(255,stock(255)[:4*sr],94.78,-39.3,1.1,1.52)
 fc(a,[(69,.16,-37),(103,.036,-33),(135,.68,-24),(219,2.897,-21),(15,3.583,-15),(92,3.711,-21),(94,4.16,-25),(219,4.89,-22),(37,5.36,-20),(91,5.56,-17.9),(186,5.87,-23.6),(135,6.83,-24),(219,7.927,-21),(1,8.346,-23),(92,8.718,-24),(94,8.98,-26),(37,9.271,-20),(91,9.489,-18),(186,9.616,-21.8),(94,10.966,-30),(94,11.477,-29),(256,11.71,-34)])
 fc(b,[(258,.298,-20.6),(1,.743,-21),(15,1.033,-16.5),(1,1.584,-19.4),(92,1.924,-24),(1,2.327,-21),(15,2.574,-17.36),(261,3.033,-21),(92,3.21,-20.2),(91,3.44,-22),(37,4.331,-20),(261,4.562,-18),(94,5.375,-27),(94,6.11,-24.6),(94,6.465,-26),(1,6.598,-19),(15,6.78,-17),(1,7.532,-19.4),(15,7.813,-16.5),(91,8.151,-15.7),(92,8.247,-20),(94,8.582,-26),(94,8.962,-27),(94,9.333,-26)])
 fc(c,[(258,.633,-23),(103,.964,-27),(101,1.719,-19),(92,2.295,-23),(103,2.644,-25),(101,3.11,-22.8),(256,5.535,-37),(94,6.563,-25),(94,7.02,-26),(94,7.375,-26),(94,7.763,-25),(94,8.122,-24),(37,8.585,-19),(91,8.819,-17.5),(261,8.92,-22.5),(186,9.432,-21)])
 fc(d,[(255,.11,-36),(94,.539,-30),(94,1.13,-30),(94,1.731,-30),(94,2.304,-31),(70,3.749,-36),(78,5.025,-37),(255,6.72,-37),(68,8.438,-38)])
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
   p=R/r['src'];assert sha(p)==r['sha'];voice(p,r['begin'],r['end'],r['at'],r['text'])
 else:
  mode='archive'
  lib=rd(W/'audition.json')
  def archive(key,t0,t1,when,words,stretch=1):
   v=lib[key]
   assert t0>=v[0]-.00001 and t1<=v[1]
   voice(R/v[2],t0-v[0],t1-v[0],when,words,amp=stretch)
  archive('065_2',0,.527,43.164,'咦？')

  archive('115_6',7.47,9.18,53.886,'不，不对啊……')
  archive('071_1',9.8,10.611,63.819,'天哪！')
  archive('094_5',18.26,20.204,67.103,'开……什么玩笑！')
  voice(E/'_internal/arc10_v4/speech/095_3_el/result.mp3',1.288,1.622,70.245,'拼了！',amp=1.045)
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
