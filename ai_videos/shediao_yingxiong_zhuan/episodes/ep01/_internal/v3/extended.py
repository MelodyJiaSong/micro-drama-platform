"""用 V3B 的原始剪辑保留所有已选镜，并补拍救嫂、上马和箭后的动作。"""
from edition import *
q=V/'qc/recut-viewer'
inserts={
 'c11':['c11a c12,c11 257 6 58 2.25 门槛|包惜弱拿着扫帚推门出来，左手掩鼻，扶着门框一晃，院子里再也没有追兵。|'],
 'e11':['e11a e11,e15 359 35 46 2.67 拉一把|李萍踏住马镫，杨铁心俯身将她拉上身后，两人共乘栗马。|3抓紧我！','e11b e15,e12 359 35 33 2.92 回头路|两人策马折回。穿过树林，远处岔道的老柳树映入眼帘。|3惜弱还在柳树底下等我。'],
 'e14':['e14a e14,e15 367 35x 39 1.83 脱手|铁狼牙棒掉进泥里，拦路人倒下。二人骑马冲过，大树后还有一名伏兵。|'],
 'e16':['e16a e16,e14 369 35x 46 2.25 尚有一口气|背上有箭的杨铁心奋力挥动长矛，催马直冲拦路人，给李萍争取逃命的机会。|3大嫂，快走！','e16b e16,e17 369 35x 47 2.08 脱手|栗马一惊，李萍被赶来的甲兵抓住衣袖，手从铁心腰带上滑脱。铁心昏倒在马颈上。|']
}
newdialog={
'a38':'4郭盛、杨再兴的后人，瞧不上我曲三的东西？',
'c15':'6我还当是闻不得那股血腥味。/2这下，李萍可有伴儿了。',
'c16':'3大嫂也怀着呢。道长，给两个孩子都取个名吧。',
}
newdir={
 'b28':'郭啸天放低短戟，上前一步追问。杨铁心已收枪，二人齐看画外的丘处机。',
 'c32':'裹布扎住伤者右肩。白羽箭已离身，落在地上的积雪中。',
 'c33':'素衣女子紧握麻绳向后退，把门板和卧在板上的男人拖向柴房门口，留下两道印。',
 'c34':'柴房。裹着伤的青年恍惚醒来，看见刚为自己扎住伤口的女人。她怕惊动屋里的人。'}
old=get(q/'timeline.json');sh={r['sid']:r for r in old};out=[]
for line in (q/'story.cut').read_text('utf8').splitlines():
 sid=line.partition(' ')[0]
 if sid in newdialog or sid in newdir:
  m,a,x=line.split('|');w=m.split();w[5]=str(round(sh[sid]['duration'],6))
  line='|'.join([' '.join(w),newdir.get(sid,a),newdialog.get(sid,x)])
 out.append(line)
 out.extend(inserts.get(sid,[]))
write(V/'story.cut','\n'.join(out)+'\n')
s=(q/'conform.py').read_text('utf8').replace('int(sid[1:])','int(sid[1:3])').replace("e18='老柳树下'", "e10='左岔路　林中',e18='岔口　老柳树下',e12='回到老柳树'")
write(V/'conform.py',s)
s=(q/'continuity.py').read_text('utf8').replace('j=int(sid[1:])','j=int(sid[1:3])').replace('c12 6faint','c11a 6bend\nc12 6faint')
if 'c11a 6bend'not in s:s=s.replace('\nc12 ','\nc11a 6bend\nc12 ')
s=s.replace('\ne12 ','\ne11a 3reach 5mount\ne11b 3turn 5reach\ne12 ').replace('\ne15 ','\ne14a 10fall 3thrust 5reach\ne15 ').replace('\ne17 ','\ne16a 3thrust 5reach 10dodge\ne16b 3faint 5slip 10reach\ne17 ')
s=s.replace(" if sid=='a41':s="," if sid=='c11a':s={6:pt(-3.37,-1.723,8)};hero=6\n if sid in ('e11a','e11b','e16a','e16b'):s={3:pt(-.49,-.18,71,'ride'),5:pt(-1.063,.019,71,'pillion')};hero=3\n if sid=='e16a':s[10]=pt(1.438,-.63,-67)\n if sid=='e16b':s[10]=pt(-1.52,-.93,17)\n if sid=='a41':s=")
s='\n'.join(z for z in s.splitlines()if "if r['place']=='home'and r['sid']"not in z)+'\n'
s=s.replace(" if sid in fixed:r.update(fixed[sid])"," if sid in fixed:r.update(fixed[sid])\n if sid in ('e11a','e11b','e16a','e16b'):r['lead']=3")
write(V/'continuity.py',s)
s=(q/'screen.py').read_text('utf8')
s=s.replace(' with Image.open(p)as im:sz=',""" bridge={'c34':'c34b'}.get(n,n)
 if bridge in ('c11a','c32','c33','c34b','b28','e11a','e11b','e14a','e16a','e16b'):
  v=4;p=V/'bridges'/bridge/'take.png'
 with Image.open(p)as im:sz=""")
s=s.replace("baseline=rel(snap(x))","baseline=rel(snap(x)) if snap(x).exists()else None")
write(V/'screen.py',s)
sp.run([sys.executable,V/'conform.py'],check=True,cwd=V)
sp.run([sys.executable,V/'refiner.py'],check=True,cwd=V)
sp.run([sys.executable,V/'continuity.py'],check=True,cwd=V)
tl=get(V/'timeline.json')
print([(x['sid'],x['n'],round(x['start'],2))for x in tl if x['sid']not in sh])
