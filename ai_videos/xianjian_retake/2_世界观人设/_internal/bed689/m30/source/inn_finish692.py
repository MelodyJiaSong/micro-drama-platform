"""实拍对照的室内材料和次要构造。所有散件保留在原房间集合。"""
from roomlib import *
def pendant(r,x,y,z):
 # Woven strips at a diagonal over a translucent rice-paper liner.
 sh=mat('浅篾透纸','D9A369',.881,style='paper',glow=.716)
 ribs=mat('竹篾藤丝','936237',.697,style='wood')
 def radius(t):return .247-.088*t**1.68-.019*(1-t)**6
 profile=[(-.15+.276*(j/18),radius(j/18)-.006)for j in range(19)]
 ob=r.lathe('覆碗竹罩',x,y,z,profile,sh,48,cap=False)
 for j in range(34):
  for d in [-1,1]:
   def pt(t):
    u=pi*2*j/34+d*t*.531
    rr=radius(t)+d*.002*sin(t*57.9)
    return (x+cos(u)*rr,y+sin(u)*rr,z-.15+.276*t)
   r.thread('交织篾条',[pt(i/34)for i in range(35)],.00235,ribs,True)
 for i in [0,1,4,9,14,17,18]:
  w=radius(i/18);u=-.15+.276*i/18
  r.lathe('竹箍',x,y,z+u,[(0,w-.002),(.009,w+.007),(.014,w)],wood('沿'),44,cap=False)
 r.lathe('竹顶盘',x,y,z+.137,[(0,.155),(.027,.102),(.064,.061)],wood('旧'),44)
 r.rod('灯缆',(x,y,z+.201),(x,y,3.453),.009,'焦',N=12)
 r.light('竹灯映桌',(x,y,z-.143),(x,y,.344),31.,(1,.65,.382),.372)
 return ob
def headwall(R):
 B=R.box
 B('东墙额枋',6.851,2.514,2.613,.137,6.807,.157,'柱',.006)
 for y in (-.708,1.303,3.381,5.791):
  B('东墙穿柱',6.864,y,1.702,.116,.124,3.407,'柱',.005)
  B('东墙木柱座',6.844,y,.178,.141,.155,.351,'旧',.012)
 for y in (.276,2.35,4.469):B('上段短柱',6.869,y,2.962,.111,.085,.584,'柜',.005)
 B('床后贴额',6.856,4.54,2.425,.121,2.374,.074,'柜',.005)
def bowls(R):
 B=R.box
 B('货架旧背',-3.239,-12.344,1.445,4.72,.054,2.841,'墙A',.004)
 red=mat('酒封红布','75271F',.826,style='linen')
 cork=mat('箬封','593A23',.763,style='linen')
 for j,z in enumerate([1.045,1.671,2.271]):
  for i in range(10):
   x=-5.28+.452*i
   if not j:
    if i==4:continue
    if i==0 or i==9:
     R.vessel('酱釉酒壶',x,-12.095,z,.291,'vase',R.clay);continue
    for a in range(3+(i%3)):
     R.lathe('青白瓷饭碗',x,-12.043,z+.034*a,[(0,.071),(.018,.07),(.026,.096),(.068,.135),(.116,.16),(.12,.16),(.12,.149),(.076,.127),(.034,.083),(.032,.01)],R.china,40,cap=False)
   else:
    if i==4:continue
    h=.344+.018*cos(i+j*2)
    o=R.vessel('黑陶酒坛',x,-12.07,z,h,'jar',R.iron)
    if j==1 and i==5:R.pin('掌柜背后陶架',o)
    R.lathe('坛口封',x,-12.07,z+.95*h,[(0,.081),(.019,.094),(.034,.088)],cork,24)
    def fold(u,v):
     a=u*2*pi;rr=.101+.046*v+cos(a*11)*.011*v
     return x+cos(a)*rr,-12.07+sin(a)*rr,z+.95*h+.021-v*.069+.006*cos(7*a)*v
    R.sheet('酒坛红布',fold,red,44,6,.002)
    R.lathe('扎绳',x,-12.07,z+.95*h-.007,[(0,.122),(.008,.127),(.014,.122)],cork,32,cap=False)
 for x in (1.337,8.54):
  R.lamp('堂心灯',x,-6.975,5.192,.318,37)
  R.rod('堂心灯绳',(x,-6.975,5.932),(x,-6.975,7.051),.013,'旧',N=10)
  B('吊灯穿枋',x,-6.975,6.858,.146,11.158,.17,'柱',.006)
 # A narrow raking light through the upper row of lattice openings.
 R.light('东面斜阳',(17.61,-7.133,8.77),(6.015,-4.76,.537),58585,(1,.783,.531),.117,kind='SPOT',angle=.95)
 R.light('廊内侧光',(11.273,-10.553,6.304),(-3.391,-8.163,1.106),14859,(1,.773,.516),.243,kind='SPOT',angle=.761)

