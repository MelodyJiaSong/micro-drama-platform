from welcome import *
f=source('s2g4');prior=read(d/'ledger/ep1_s2_g4.json')['path']
c=s.c;start=c.total
c.put(f,0,2.11,grade='eq=saturation=.90',comment='领头从怀中取出钱袋。')
c.put(prior,.34,3.21,grade='eq=saturation=.87:brightness=.011',comment='以同一棕袋的近景保留交代赏钱的台词。')
new=c.put(f,2.30,10.32,grade='eq=saturation=.90',comment='松手，伙计双手捧住道谢，然后听到闩门。')
middle=c.put(f,10.32,16.86,grade='eq=saturation=.90',comment='看清铜钱，收进衣襟。',zoom=1.075,pan=.38,tilt=.53)
def pos(x):return start+x if x<=2.11 else new+x-frames(2.30)/24
s.g[4]=(start,c.total,pos)
def fix(s0,f0,seg):
 c.track(f,start,0,2.24,-24.9,(.13,.13),why='保留拿着和落袋声。')
 c.track(prior,start+2.005,1.36,3.44,-20.62,(.08,.14),why='复用 H5 先前的原声，补回本次漏说的赏钱交代。')
 c.track(f,new+.22,2.52,1.10,-41,(.2,.08),why='接住钱袋的布声。')
 c.track(prior,new+1.214,4.99,2.46,-21,(.08,.125),why='保留清晰的宾至如归。')
 c.track(f,new+3.38,5.68,11.15,-22,(.18,.22),points=[(0,-4.5),(3.15,-5.2),(4.3,-3.2),(7.17,0),(10.12,0),(11,-3)],why='屋门关闭的声音一直留到藏好赏钱。')
s.voice.append((None,None,None,None,None,None,fix))
s.sub.extend([[start+1.41,start+5.4,makewords('s2g4')[0]],[pos(3.55),pos(5.82),makewords('s2g4')[1]],[pos(13.12),pos(15.94),makewords('s2g4')[2]]])
s.marks(4,[(0,1.35),(2.08,2.55),(3.47,4.44),(8.55,12.4),(14.72,15.7)],{14:('拿着','黑衣客从怀里取出钱袋。'),15:('赏钱','袋底落稳，领头松手。'),16:('多谢大爷','两个手掌把赏钱捧得紧紧的。'),17:('五百文','等门关紧，伙计才解开红绳。'),18:('收好','好不容易捂住了笑，赶紧把钱揣好。')})
def downstairs(s,f,seg):
 at=seg[0][0]
 s.c.track(f,at,0,8.17,-21,(.07,.22),why='李大娘说完再切脚步，尾句延续到伙计的反应。')
 s.c.track(f,at+7.92,8.62,3.21,-32,(.18,.13),why='脚步跟着背影走近门槛。')
s.clip(5,cuts=[(0,6.59,'交代门槛和醉汉。'),(7.30,11.83,'跳过静帧，收住笑。')],change=downstairs,times=[(2.03,8.07)],grade='eq=saturation=.91:brightness=.006')
s.marks(5,[(0,.87),(2.01,3.87),(5.73,6.33),(7.35,10.79)],{19:('下楼','衣襟合拢，他空着两手下楼。'),20:('来得正好','婶婶从柜台里喊他。'),22:('又来差事','笑意收住，逍遥走向门槛。')})
c=s.sound()
b=s.g[3][0];e=s.g[5][0]
c.track(game,0,.54,b+1.76,-31.7,(.28,1.72),points=[(0,1.2),(5,1),(8,-2.35),(b,-2)],why='游戏客栈晨曲，老板娘交代完先退下。')
c.track(guest,b+2.4,0,start+4.36-b-2.4,-34.1,(1.7,1.59),points=[(0,-1),(5,-2),(8,.5),(13,-1.6),(17,-1)],why='首领话里的威胁，给改口前一拍留白。')
c.track(wood,pos(9.01),0,c.total-pos(9.01),-31.7,(.6,.68),points=[(0,-1),(3,.75),(4.2,-1.2),(7,1.6),(9,-1),(13,-2.2),(16,1),(18,.4)],why='门闩落稳才起弹拨，陪他数钱，下楼又被使唤。')
s.save()

