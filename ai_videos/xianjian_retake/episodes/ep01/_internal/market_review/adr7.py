from ingest7 import *
def patch(k,x):
 if k=='ep1_s8_g1':
  r=next(v for v in read(b/'mix.json')['voices'] if v['id']=='s8_02')
  f=root/r['path'];assert sha(f)==r['sha']
  new=mix.rate(mix.decode(f,2.04,1.94),1.112)
  st=round(9.94*48000);portion=x[st:st+len(new)]
  db=mix.level(portion)-mix.level(new)
  amt=np.ones_like(portion);mix.fades(amt,.069,.077)
  portion[:]=portion*(1-amt)+new*mix.amp(db)*amt
  save(cut/'adr.json',dict(source=r['path'],sha=sha(f),target=k,inpoint=st,source_t=2.04,source_duration=1.94,speed=1.112,level=db,note='现场误称嫂子，改用听审通过的来福婶同一句。'))
 if k=='ep1_s13_g1':
  r=next(v for v in read(b/'mix.json')['voices'] if v['id']=='s13_02')
  f=root/r['path'];assert sha(f)==r['sha']
  new=mix.decode(f,3.82,2.17)
  st=round(4.215*48000);portion=x[st:st+len(new)]
  db=mix.level(portion)-mix.level(new)
  amt=np.ones_like(portion);mix.fades(amt,.075,.041)
  portion[:]=portion*(1-amt)+new*mix.amp(db)*amt
  save(cut/'adr13.json',dict(source=r['path'],sha=sha(f),target=k,inpoint=st,source_t=3.82,level=db,note='用听审版香兰的后半句，修正腊八粥读音。'))
 if k=='ep1_s14_g1':
  new=sound('ep1_s7_g1')[round(9.45*48000):round(11.61*48000)].copy()
  st=round(22.04*48000);portion=x[st:st+len(new)]
  db=mix.level(portion)-mix.level(new)-.8
  amt=np.ones_like(portion);mix.fades(amt,.095,.101)
  portion[:]=portion*(1-amt)+new*mix.amp(db)*amt
 return x
if __name__=='__main__':
 k='ep1_s8_g1';sf.write(cut/'adr8.wav',patch(k,sound(k)),48000,subtype='PCM_24')
