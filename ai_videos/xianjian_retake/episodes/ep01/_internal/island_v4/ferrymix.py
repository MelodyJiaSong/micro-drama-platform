from ferrypatch import *
def mix2():
 last=wav(str(Q/'02mix.wav'))
 patch=np.zeros((nr*B,2),'f')
 record=[]
 def lay(src,st,a,d,level,l=.055,r=.11,memory=False):
  x=wav(str(src))[span(a):span(a)+span(d)]
  assert abs(len(x)-span(d))<3000,(src,len(x),d)
  z=gain(x,level)*edge(x,l,r)
  start=span(st);buf=patch[start:start+len(x)]
  buf+=z[:len(buf)]
  if memory:
   for delay,f in [(.088,.15),(.162,.089)]:
    i=start+span(delay);buf=patch[i:i+len(x)]
    buf+=z[:len(buf)]*f
  record.append([rel(src),st,a,d,level,l,r])
 s=[t/24 for t in starts]
 lay(cam('27_st9'),0,0,s[1],-23.5,.045,.17)
 lay(cam('18_g3'),s[1]-.12,87/24-.12,s[2]-s[1]+.12,-17.75,.12,.095,True)
 lay(cam('27_st9'),s[2]-.08,63/24-.08,s[3]-s[2]+.1,-24.8,.09,.093)
 lay(cam('22_g2'),s[3]-.052,.52,s[4]-s[3]+.38,-23.9,.075,.32)
 lay(cam('31_g1'),s[4]-.49,4.48,s[5]-s[4]+.74,-26.6,.64,.29)
 lay(cam('30_g1'),s[5],0,1.852,-23.7,.045,.295)
 lay(cam('30_g1'),s[6]-.10,176/24-.10,s[8]-s[6]+.10,-16.85,.09,.065)
 lay(score(87,'A'),0,(F0-L)/24-114.92+8.45,11.56,-28.7,.014,2.1)
 lay(score(70,'A'),nr/24-(F1-L)/24+128.748333333,0,(F1-L)/24-128.748333333,-27.8,1.07,.012)
 full=np.concatenate([edge(last[:F0*B],0,.018),patch,edge(last[F1*B:],.014,0)])
 assert len(full)==frames*B
 writewav(Y/'02mix.wav',full)
 save(Y/'02.json',dict(parent=sha(oldmov),frames=frames,span=[F0,F1],insertFrames=nr,picture=pieces,music=record,cues=lines2(),mix=sha(Y/'02mix.wav')))
 deliver_audio('02',frames,'02pic.mp4')
if __name__=='__main__':mix2()
