from film3 import *
def refusal(s):
 c=s.c;k=source('s4g4');t0=c.total;gr='eq=saturation=.91:brightness=.003'
 parts=[(5.79,9.37,'先听清为什么要退酒。'),(3.33,5.76,'盖好壶盖，伙计试着换一壶。'),(9.38,12.93,'蓝巾已有自带的酒，伙计才把壶带走。')]
 for a,b,why in parts:
  at=c.put(k,a,b,grade=gr,comment=why)
  s.voice.append((k,[(at,a,b,c.total)],-21,(.055,.045),None,0,None))
  if a==3.33:t1=at
  if a==9.38:t2=at
 s.sub.extend([[at+i,at+j,z]for (at,i,j),z in zip([(t0,.12,3.5),(t1,.36,2.35),(t2,.1,1.96)],makewords('s4g4'))])
 s.g[4]=(t0,c.total,lambda x:t0+x)
 s.marks(4,[(0,1.54),(t1-t0,t1-t0+.69),(t2-t0,t2-t0+.79),(t2-t0+2.01,t2-t0+2.5)],{15:('拿走','蓝巾嫌桂花酒太淡，坚持要退酒。'),16:('换一壶','逍遥给壶盖好盖子，试探着问能不能换。'),17:('自带了','两人只肯喝自己带来的酒。'),18:('撤酒','烧鸡留在桌上，白瓷壶被伙计提走。')})
 c=s.sound()
 h=s.g[2][0];m=s.g[3][0]
 c.track(game,h-1.21,4.42,m-h+4.33,-32.1,(.68,.87),points=[(0,.1),(4,-1.6),(8,-1),(10,1.6),(13,.5)],why='喊声穿过回廊，游戏客栈乐句接到后厨。')
 c.track(wood,m+5.62,38.1,c.total-m-5.62,-33.6,(1.12,.85),points=[(0,0),(5,-.2),(11,1),(15,-1.13),(19,-1),(23,1.7)],why='听客人嫌酒淡到被退酒，弹拨轻跟对白。')
 s.save()
