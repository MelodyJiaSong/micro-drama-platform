from film3 import *
def end(s):
 c=s.c;f=source('s6g2');gr='eq=saturation=.94:brightness=.004'
 a=c.put(f,.12,6.96,grade=gr,comment='坐定不动，直视少年的眼睛。')
 b=c.put(f,8.30,14.99,grade=gr,zoom=1.24,pan=.056,tilt=.18,comment='逍遥掩饰心动，回头偷看。')
 tr=c.put(f,14.99,17,length=2.92,grade=gr,comment='青年回头时老道才起身，一步跨出。')
 x=c.total
 def talk(s0,src,seg):
  c.track(f,a,.12,6.91,-21.37,(.07,.19),why='老道点拨。')
  c.track(f,b,8.30,6.83,-21.49,(.09,.09),why='说起婶婶他就慌了。')
  c.track(f,tr,14.99,2.018,-31,(.12,.26),speed=.74,why='起身时衣摆轻响。')
 s.voice.append((f,None,None,None,None,None,talk))
 s.g[2]=(a,x,lambda t:a+t)
 s.sub.extend([[a+u,a+v,z]for(u,v),z in zip([(.4,4.21),(4.6,6.24),(b-a+.86,b-a+6.56)],makewords('s6g2'))])
 s.marks(2,[(0,2.54),(4.25,5.72),(b-a,b-a+4.67)],{5:('破例','他答应指点几招。'),6:('教我剑法','青年追问，想把话听真切。'),7:('怕婶婶知道','他回身张望的工夫，老道收腿起身。')})
 h=source('s6g3')
 pre=tr+.17
 c.put(h,5.04,7.08,length=3.15,grade='eq=saturation=.89',comment='接在门边，避开把人送回大堂和白壶跳到桌上的错误画面。')
 y=c.put(h,7.08,11,grade='eq=saturation=.89,fade=t=out:st=3.57:d=0.35',comment='院里空空的，婶婶从堂内喊他。')
 def call(s0,src,seg):
  c.track(h,pre,0,5.40,-21.8,(.1,.48),why='人已走远，邀约声留在门口。')
  c.track(h,y-.72,6.36,4.68,-21.4,(.31,.19),why='院中一问，堂里一喊。')
 s.voice.append((h,None,None,None,None,None,call))
 s.g[3]=(pre,c.total,lambda t:pre+t)
 s.sub.extend([[l,r,z]for(l,r),z in zip([(pre+.26,pre+4.85),(y+.23,y+1.72),(y+2.19,y+3.73)],makewords('s6g3'))])
 s.marks(3,[(0,1.12),(x-pre,x-pre+1.84),(y-pre+2.07,y-pre+2.75)],{8:('三更之约','老道丢下一句话，约他明晚去十里坡。'),9:('咦，人呢','只一回头，人就不见了。'),10:('堂里一声喊','他还惦记着刚才那一句不见不散。')})
 c=s.sound();mid=s.g[1][2](8)
 c.track(guest,mid,27.16,c.total-mid,-31.72,(1.4,.53),points=[(0,-1),(3,1.6),(5,.2),(12,-1.35),(pre-mid-2,1),(pre-mid,1.4),(pre-mid+4.3,1.7),(pre-mid+5.4,-1)],why='从话锋一转起弦，留住那句不见不散。')
 s.save()
