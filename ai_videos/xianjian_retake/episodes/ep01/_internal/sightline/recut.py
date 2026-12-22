from finish4 import *
f=source('s2g2');prev=read(oldq/'ledger/ep1_s2_g2.json')
prevf=prev['path'];assert sha(root/prevf)==prev['sha']
c=s.c;start=c.total
# same lens side, omit the erroneous extra at the edge of the pickup
parts=[(prevf,.47,1.51,1.00,'三名客人等在廊上。'),
 (f,.07,2.04,1.72,'大娘看着伙计低声催促，伙计转头。'),
 (prevf,4.34,8.43,1.00,'她迎向三位来客，把手送向画右。'),
 (f,7.23,11.52,1.72,'收手，先转回伙计。对方看回来，听完才分开。')]
times=[]
for ph,a,b,zoom,why in parts:
 times.append(c.put(ph,a,b,grade='eq=saturation=.91:brightness=.003' if ph==prevf else 'eq=saturation=.88:brightness=.003',zoom=zoom,pan=.068,tilt=.028,comment=why))
def sync(i,z):return times[i]+z-frames(parts[i][1])/24
s.g[2]=(start,c.total,lambda u:u)
def pair(s,unused,seg):
 for i,(ph,a,b,_,note)in enumerate(parts):
  points=[(0,-5),(.23,0),(1.38,0),(1.53,-13)]if i==1 else ([(0,-6),(.45,0),(3.33,0),(4.04,-6)]if i==3 else None)
  c.track(ph,times[i],frames(a)/24,(frames(b)-frames(a))/24,[-32,-21.1,-21.4,-21.7][i],(.08,.095),points=points,why=note)
s.voice.append((None,None,None,None,None,None,pair))
s.sub.extend([[sync(i,a),sync(i,b),tx]for i,a,b,tx in [(1,.45,1.52,'怎么才来啊？'),(2,5.04,7.18,'嘿，几位客官，里边请！'),(3,8.03,10.63,'逍遥，替我招呼着。我去备酒菜。')]])
s.marks(2,[(start,sync(0,1.2)),(times[1],sync(1,1.06)),(times[2],sync(2,6.93)),(times[3],sync(3,8.46)),(sync(3,9.72),sync(3,10.35))],{3:('候在门口','三位客人等在客房门口。'),4:('怎么才来','婶婶先望着逍遥，小声埋怨。'),5:('里边请','婶婶笑着伸手，随从转向右手边的门。'),6:('交给你了','她收手看回逍遥，这才叫他。逍遥看着她听吩咐。'),7:('去备酒菜','婶婶说罢转身，逍遥留下招呼客人。')})
talk()
s.clip(4,grade='eq=saturation=.91:brightness=.001',db=-21.4,fade=(.047,.088),cuts=[(0,3.82,'在画右掏钱，正对画左伙计。'),(3.82,5.55,'侧脸近景中看着对方，递出钱袋后松手。'),(5.55,8.14,'伙计抬眼，越过肩膀看着客人道谢。'),(8.14,12,'等客人进屋，门闩落下。'),(12,17,'打开钱袋，掂量后收回衣襟。')])
s.marks(4,[(0,.72),(3.82,4.56),(5.55,7.36),(9.78,13.84),(15.39,16.38)],{14:('拿着','黑衣客取出钱袋，对着伙计交代条件。'),15:('赏钱','棕布袋落入掌心，客人仍盯着伙计。'),16:('多谢大爷','逍遥捧着钱袋，抬头陪笑，躬身道谢。'),17:('五百文','等门关上，逍遥才看向袋里的铜钱。'),18:('藏好','他把连着红绳的钱袋收进衣襟。')})
print(s.sub,flush=True)
finishinn(s.g[4][2])

