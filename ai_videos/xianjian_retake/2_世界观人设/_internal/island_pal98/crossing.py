from ecology import *
from habitat import records
def maze(N,after):
 R=N.R;g=N.geo;R.zone('maze','13 · 荷叶迷阵与水中观音')
 R.group('platforms','八方石台与六阵',True)
 random.seed(6921)
 p=lambda u,v,z=0:place(18,u,v,z)
 a=cells(6)
 pads=[(u+.5,v+3) for (u,v),t in a.items()if t==34 and (u,v)!=(90,46)]+[(31,-1),(44,17),(110.5,49),(89.5,25.5)]
 guards=[(78.5,43),(106.5,-4),(125.5,34),(31,-1),(45,17),(62.5,-29)]
 def platform(x,y,r):
  R.lathe('八角台身',x,y,0,[(-1.21,r*.98),(-.42,r*.98),(-.392,r),(-.142,r),(-.094,r*1.024),(.009,r*1.024)],R.M['base'],8,(0,0,pi/8))
  R.lathe('台心',x,y,.009,[(0,.914*r),(.018,.914*r)],R.M['floor'],8,(0,0,pi/8))
  for i in range(8):
   q=T*i/8
   R.block('八边包石',x+r*.872*cos(q),y+r*.872*sin(q),.033,r*.113,r*.71,.069,'wall',.007,(0,0,q))
 for u,v in pads:
  pos=p(u,v);platform(pos.x,pos.y,3.24 if u in (31,45) else 1.825)
 for u1,v1,u2,v2 in [(62.5,-29,76.5,-29),(76.5,-29,76.5,-15),(64.5,29,64.5,43),(64.5,43,78.5,43),(106.5,-4,106.5,8),(106.5,8,118.5,8),(125.5,34,125.5,49),(125.5,49,110.5,49)]:
  a0=p(u1,v1);a1=p(u2,v2);vec=a1-a0

  R.block('阵台步梁',*(a0+vec*.5)[:2],-.191,abs(vec.x) or .894,abs(vec.y) or .89,.361,'base',.009)
  for k in range(int(vec.length/.644)):
   pt=a0+vec.normalized()*(.327+k*.644)
   R.block('步梁踏面',pt.x,pt.y,.012,.632 if vec.x else .91,.907 if vec.x else .634,.051,'wall',.005)
 R.group('cross','机关四格 · 西北单格触发',True)
 pt=p(89.5,25.5)
 sig=goldstone('微亮踏板','BCB39C',.46)
 for i in range(2):
  for j in range(2):
   o=R.block('踏砖'+str(i*2+j+1),pt.x+(i-.5)*.596,pt.y+(.5-j)*.632,.063,.581,.607,.068,'base',.009)
   if not i and not j:o['signal']='六像皆破时独亮，踏上后升柱'
 R.group('exit','出口与来路',True)
 for j in range(14):
  pt=p(90,45.5+j)
  R.block('来路石堤',pt.x,pt.y,-.321,2.184,.652,.689,'base',.006)
 for j in range(6):
  pt=p(89,-23-j)
  R.block('离阵石堤',pt.x,pt.y,-.321,2.38,.654,.688,'base',.006)
 R.group('piles','石柱与列桩',True)
 for (u,v),t in a.items():
  if t not in (8,17,24,29) or v<=-22 or v>36:continue
  if abs(u-89)<2.01:continue
  x,y,_=p(u,v)
  R.lathe('八棱水桩',x,y,0,[(-.9,.301),(.064,.288),(.087,.312),(.131,.305),(.132,.261)],R.M['rim'],8)
 R.group('approach','阵眼南侧 · 高出水面的跳桩与厚叶',True)
 for u,v in sorted(records('canal' if after else 'moat')):
  if v<21 and not (v<=-23 and u==88) or 23<=v<=28 and (u-89.5)**2+(v-25.5)**2<6.17:continue
  if v>=47:continue
  x,y,_=p(u,v)
  if 29<=v<=45:
   R.lathe('八棱水桩 · 踏步',x,y,-.931,[(0,.287),(.898,.319),(.958,.369),(.982,.372)],R.M['rim'],8,(0,0,pi/8))
  elif v<=-23 or v>=23:
   R.lathe('八棱水桩 · 靠台',x,y,-.883,[(0,.322),(.821,.321),(.894,.356)],R.M['base'],8,(0,0,pi/8))
 R.group('leaves','贴水白莲与固定绿叶')
 for (u,v),t in a.items():
  if t in (84,85,86,87,88,89,90,91,96,99,100):
   x,y,_=p(u,v)
   N.lotus(x,y,-.081 if t>=96 else -.352,.438 if t>=96 else .243)
   if t in (88,91) and random.random()<.325:flower(R,(x+.16,y,-.303),.131)
 g.flush('荷叶与叶脉',True)
 R.group('mercy','水中白衣观音 · 不计守阵像',True)
 x,y,_=p(38.5,-11)
 platform(x,y,1.366);carving(R,(x,y,.038),2.719,-1,False,-pi/2)
 R.group('cache','孤柱宝箱与雪莲蓬',True)
 x,y,_=p(77,-13)
 R.lathe('孤柱',x,y,-.622,[(0,.312),(.858,.325)],R.M['rim'],8)
 R.block('木匣',x,y,.389,.536,.364,.302,N.wood[0],.016)
 R.block('匣盖',x,y,.569,.55,.377,.093,N.wood[2],.01)
 for i in [-1,1]:R.block('箍带',x+i*.174,y,.434,.032,.382,.375,'cast',.003)
 x,y,_=p(99,-15)
 R.rod('莲梗',(x,y,-.49),(x+.11,y,.135),.017,N.tree[1])
 R.lathe('雪莲蓬',x+.11,y,.114,[(0,.022),(.081,.108),(.108,.12)],N.tree[4],14)
 for j in range(8):R.ball('莲子',x+.11+.072*cos(j*T/8),y+.072*sin(j*T/8),.226,.015,.015,.012,'pale',N=8,K=4)
 if after:
  R.group('raised','触发后 · 中路升起四十六节石柱',True)
  for v in range(-22,24):
   x,y,_=p(89,v)
   R.lathe('显形柱',x,y,-.81,[(0,.441),(.72,.413),(.771,.471),(.821,.451)],R.M['rim'],8,(0,0,pi/8))
 else:
  R.group('carrier','褐色厚叶 · 起始靠泊状态')
  copper=goldstone('赭金厚叶','945B2A',.45)
  for u,v in [(55,12.5),(92,11),(111,20),(80,12),(77,-7),(87,11),(94,17),(99,-14),(86,16)]:
   x,y,_=p(u,v)
   R.lathe('渡叶',x,y,-.321,[(0,.306),(.174,.469),(.237,.481)],copper,24)
   N.lotus(x,y,-.067,.476,copper)
  g.flush('厚叶纹脉')
  for i,(u,v) in enumerate(guards):
   R.group('guard'+str(i+1),'守阵武士 '+str(i+1),True)
   x,y,_=p(u,v);origin=Vec((x,y,.049));stone=goldstone('铁青岩','35484C',.517,.088)
   def limb(a,b,r,t):R.rod('武士石刻',origin+Vec(a),origin+Vec(b),r,stone,t,N=12)
   R.lathe('甲裙',x,y,.053,[(.612,.409),(.67,.419),(.996,.259),(1.076,.248),(1.372,.38),(1.488,.316),(1.54,.162)],stone,16)
   for s in [-1,1]:
    R.block('战靴',x+s*.337,y-.121*s,.126,.19,.354,.14,stone,.051)
    limb((s*.336,-.121*s,.143),(s*.252,-.116,.542),.102,.132)
    limb((s*.252,-.116,.542),(s*.143,0,.885),.134,.175)
    limb((s*.302,0,1.39),(s*.51,-.154,1.162),.128,.109)
    limb((s*.51,-.154,1.162),(s*.45,-.33,1.009),.117,.078)
    R.ball('拳',x+s*.45,y-.33,1.06,.09,.093,.107,stone,N=10,K=7)
   R.ball('守像头面',x,y,1.778,.182,.172,.219,stone,N=17,K=11)
   R.ball('束髻',x,y+.016,2.006,.089,.082,.082,stone,N=12,K=8)
   for s in [-1,1]:
    R.ball('眉骨',x+s*.07,y-.152,1.829,.078,.033,.026,stone,(0,-s*.34,0),10,6)
    R.ball('目',x+s*.069,y-.161,1.79,.046,.016,.018,'ore',N=10,K=6)
   R.ball('鼻',x,y-.179,1.759,.032,.039,.048,stone,N=9,K=6)
   for h in (.69,.739,1.047,1.137):R.rim('甲缘',x,y,h,.397 if h<.9 else .261,.019,stone)
   limb((.433,-.314,1.156),(.56,-.36,.377),.043,.024)
 print('水阵',len(pads),flush=True)
