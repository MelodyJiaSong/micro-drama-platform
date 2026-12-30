from fullmiddle import *
from functools import lru_cache
one=rd(r/'preview.json');three=rd(spring/'preview.json');middle=make()
start2=round(one['duration']*24)-15-19;start3=start2+middle.n-22;length=start3+round(three['duration']*24)
def mixdown():
 # One continuous 48k stereo mix. No synthetic sound is generated locally.
 y=np.zeros((length*B,2),dtype='float32')
 hist=[]
 @lru_cache(9)
 def source(p):return wav(p)
 def layer(p,a,dest,n,level=None,attack=.08,release=.12,kind='环境'):
  par=rel(p)
  t=round(dest*sr);e=round((dest+n)*sr)
  assert t>=0,(dest,n)
  index=round(a*sr);data=source(par)[index:index+e-t].copy();assert len(data)>sr//10,(par,a)
  if level!=None:data*=gain(data,level,18)
  data=edge(data,attack,release);trg=y[t:t+len(data)];trg+=data[:len(trg)]
  hist.append(dict(path=par,src=a,t=dest,duration=len(trg)/sr,db=level,attack=attack,release=release,kind=kind))
 t2=start2/24;t3=start3/24
 layer(R/one['video'],0,0,one['duration']-.61,None,.02,1.01,'救婶、出海与林战')
 layer(R/three['video'],0,t3,three['duration'],None,.18,.51,'初遇和取药')
 layer(I/'lotus2/study.wav',0,t2,middle.t,-22.6,1.74,1.97,'莲池配乐')
 # sparse original swells and water at the edge of the leaf raft
 for src,offset,duration,at,level,fade in middle.fx:
  voice=src==one['video']
  if voice:
   left=round((t2+at-.32)*sr);right=round((t2+at+duration+.42)*sr)
   y[left:right]*=1-.51*edge(np.ones((right-left,1),dtype='float32'),.31,.4)
  layer(R/src,offset,t2+at,duration,level,fade,fade,'回忆'if voice else'动作同期')
 # Carry the existing game and filmed sound across cuts.
 ambient=[
 ('34_g1',.35,-3.59,4.21,-29),('38_g1',4.83,9.93,4.21,-29),
 ('35_g1',.36,25.21,5.52,-28),('34_g1',5.08,32.66,3.47,-26),
 ('41_g1',1.92,38.96,5.28,-32),('37_g1',.61,45.72,3.46,-29),
 ('34_g1',17.96,52.81,.81,-26),('35_g1',.53,57,5.03,-29),
 ('36_g1',13.96,65.73,2.14,-26),('38_g1',4.76,70.9,3.41,-29),
 ('34_g1',5.48,83.46,2.92,-26),('34_g1',8.58,91.7,3.73,-27),
 ('35_g1',8.74,104.13,2.62,-24),('35_g1',2.21,108.64,3.46,-28),
 ('41_g1',1.78,120.7,5.63,-31),('35_g1',.9,127.92,4.75,-29),
 ('42_g1',2.09,139.26,5.9,-30),('41_g1',2.8,148.12,4.37,-30),
 ('35_g1',1.33,155.61,3.62,-29),('38_g1',4.36,165.04,4.87,-31),
 ('37_g1',.45,173.64,3.43,-25),('34_g1',5.35,189.56,3.02,-24),
 ('35_g1',2.9,194.04,3.29,-28),('41_g1',1.9,212.76,4.72,-29),
 ('34_g1',4.11,218.6,3.82,-27),('36_g1',9.69,224.2,1.85,-25),
 ('37_g1',14.94,250.63,3.31,-26),('34_g1',5.76,258.97,2.75,-25),
 ('41_g1',1.2,265.91,6.51,-30),('35_g1',8.71,273.56,2.7,-22),
 ('38_g1',5.19,278.75,3.9,-28),('36_g1',14.6,283.84,2.2,-28),
 ('35_g1',.2,288.81,5.32,-27),('41_g1',2.04,297.29,5.55,-29),
 ('35_g1',8.84,305.05,2.49,-26),('34_g1',5.49,309.24,2.92,-25),
 ('38_g1',4.86,314.93,3.69,-27),('37_g1',.1,322.08,3.95,-26),
 ('37_g1',14.96,327.8,3.22,-24),('35_g1',.23,333.41,4.93,-29)]
 for k,a0,t,d,level in ambient:layer(raw(k),a0,t2+t,d,level,min(.24,d*.12),min(.54,d*.22))
 # Make space around the sixth blow and the pause after the hammer.
 for f in [(239.4,243.7,.26),(251,255.75,.36),(278.6,281.4,.25)]:
  a0,t,amt=f;v=y[round((t2+a0)*sr):round((t2+t)*sr)];v*=1.-amt*edge(np.ones((len(v),1),dtype='float32'),.71,.94)
 for k,a0,t,d,l in [('38_g1',.12,-.98,5.7,-27),('38_g1',7.05,6.8,2.79,-26),('41_g1',1.91,10.66,5.73,-26),('35_g1',.57,16.3,4.96,-29),('42_g1',1.18,20.22,7.71,-24),('38_g1',9.12,27.72,1.16,-24),('36_g1',10.42,35.14,2.2,-29),('36_g1',11.13,50.64,2.25,-27),('38_g1',.36,57.26,4.06,-26),('41_g1',4.4,64.25,3.05,-30),('41_g1',1.21,84.08,5.38,-33),('38_g1',1.51,104.4,6.76,-26),('42_g1',3.,124.63,7.55,-25),('36_g1',10.85,139.25,2.13,-28),('42_g1',.94,161.5,6.43,-33)]:
  layer(raw(k),a0,t3+t,d,l,.13,.4)
 sf.write(Z/'full_mix.wav',y,sr,subtype='FLOAT')
 wr(Z/'mix_plan.json',dict(events=hist,frames=length,start2=start2,start3=start3))
 del y
 subprocess.run(['ffmpeg','-y','-v','error','-i','full_mix.wav','-af',f'loudnorm=I=-17.5:LRA=10.5:TP=-1.9,aresample=48000,apad,atrim=end_sample={length*B},asetpts=N/SR/TB','-c:a','aac','-b:a','224k','final.m4a'],cwd=Z,check=True)
 print('audio',start2/24,start3/24,length/24,flush=True)
if __name__=='__main__':mixdown()
