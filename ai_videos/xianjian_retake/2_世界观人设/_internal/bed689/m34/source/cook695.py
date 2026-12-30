"""厨房的实体灶膛、锅口和墙挂铁具。小物均在灶台工作半径内。"""
from roomlib import *

def cook(r,index,x):
 b=r.box;u=random.Random(61357+index)
 coals=mat('烧残乌炭','211F1B',.953,style='stone')
 iron=mat('黑铁磨口','383839',.366,.56,style='stone')
 rim=mat('锅沿油亮','71685D',.302,.812,style='stone')
 stone=mat('灶底老泥灰','584F47',.936,style='stone')
 colors=[mat('受热青砖'+str(i),h,.85,style='stone') for i,h in enumerate(['776C60','645850','5D554B','847668','69625B','8B8377','544C45'])]
 # Recessed opening with a real floor and sooted returns, never a painted black rectangle.
 core=b('砖砌炉灶',x,-1.611,.36,1.607,.779,.714,stone,.012)
 b('灶碹',x,-2.2,.559,1.607,.452,.308,stone,.008)
 for sign in (-1,1):
  b('灶膛两壁',x+.536*sign,-2.196,.222,.532,.437,.441,stone,.008)
  b('熏黑炉壁',x+.263*sign,-2.176,.219,.018,.352,.385,coals,.006)
 b('炉膛后墙',x,-2.005,.216,.527,.042,.421,coals)
 b('灰底',x,-2.172,.017,.561,.508,.031,coals,.003)
 b('火口门楣',x,-2.432,.439,.642,.048,.097,colors[2],.006)
 for row in range(6):
  centers=[(-.544,.53),(.544,.53)] if row<4 else [(0,1.604)]
  for offset,span in centers:
   length=.263 if row<4 else .268
   count=round(span/length)
   widths=[length]*count
   if row%2:widths=[length*.5]+[length]*(count-1)+[length*.5]
   v=x+offset-span*.5
   for w in widths:
    b('旧窑砖',v+w/2,-2.428+u.uniform(-.004,.004),.063+row*.106,w-.006,.054,.099+u.uniform(-.002,.002),u.choice(colors if row>1 else colors[1:]),.005)
    v+=w
 for sign in [-1,1]:
  for i in range(6):
   for j in range(4):
    b('侧砌砖',x+.806*sign,-2.238+.284*j,.063+i*.106,.048,.277,.101,u.choice(colors),.005)
 for j in range(21):
  px=x+u.uniform(-.235,.235);py=u.uniform(-2.398,-2.071)
  r.rod('余烬',(px,py,.022),(px+.037,py+.013,.045),.022,u.choice([coals,stone,coals]),N=7)
 for j in range(8):
  px=x+(j%5-2)*.08+.036*(j//5)
  py=-2.602-u.uniform(.016,.109)
  z=.036+.084*(j//5);h=z+.036+u.uniform(.001,.017)
  r.rod('薪枝',(px,py,z),(px+.012,-2.183,h),.038,'沿',.03,8)
  r.rod('柴断面',(px,py+.008,z),(px,py-.003,z),.035,wood('暖'),.032,8)
  r.rod('炭化柴端',(px+.011,-2.348,h),(px+.025,-2.111,h+.042),.036,coals,.024,7)
 # The outer ring, deep iron well and handles share the same mesh at each hotplate.
 top=mat('熏灰石灶台','665F55',.84,style='stone')
 b('积灰灶台',x,-1.834,.731,1.671,1.203,.066,top,.017)
 for side in (-1,1):
  cx=x+.404*side;cy=-1.809
  r.lathe('旧陶灶圈',cx,cy,.763,[(0,.347),(.022,.358),(.051,.349),(.065,.315),(.066,.296),(.019,.256)],colors[2],52)
  r.lathe('铸铁锅',cx,cy,.773,[(0,.166),(.018,.232),(.049,.288),(.097,.339),(.117,.349),(.123,.348),(.124,.334),(.095,.319),(.062,.282),(.037,.238),(.022,.173),(.016,.095),(.014,.032)],iron,64)
  r.thread('锅沿',[(cx+.341*cos(i*pi/32),cy+.341*sin(i*pi/32),.896)for i in range(64)],.0046,rim,False,True)
  for sign in (-1,1):
   pts=[(cx+sign*(.329+.055*sin(i*pi/16)),cy-.068*cos(i*pi/16),.872+.033*sin(i*pi/16)) for i in range(17)]
   r.thread('锅耳',pts,.013,iron,True)
 return core

def hooks(r):
 iron=mat('后厨铁器','4A4239',.414,.655,style='stone')
 r.box('挂具板',-12.417,-3.726,1.947,.081,1.699,.139,'旧',.008)
 for i in range(4):
  y=-4.285+i*.366
  r.rod('挂钉',(-12.381,y,1.964),(-12.259,y,2.003),.012,iron)
  r.thread('铁环',[(-12.302,y+.027*cos(i*pi/14),1.959+.029*sin(i*pi/14))for i in range(28)],.006,iron,False,True)
  r.rod('木柄',(-12.304,y,1.947),(-12.281,y,1.559),.024,'柜',.016,9)
  if i%2:
   r.box('木锅铲',-12.283,y,1.509,.021,.114,.152,'暖',.009)
  else:
   r.lathe('铁勺',-12.289,y,1.459,[(0,.027),(.036,.085),(.067,.091),(.071,.085),(.036,.074),(.004,.026)],iron,32,(0,pi*.5,0))

