from roomlib import *
def reading(R,C):
 B=R.box;pin=R.pin
 papers=mat('书芯','D9BC89',.85,style='paper')
 covers=[mat('线装'+str(i),k,.69,style='linen')for i,k in enumerate(['2C3338','393532','615345','28333C','4D4034','49342A'])]
 def book(x,y,z,h=.247,w=.045,stand=True,turn=True):
  m=random.choice(covers);d=h*.706
  def piece(u,v,t,a,b,c,q):
   if turn==-1:return B('线装册',x-v,y+u,z+t,b,a,c,q,.0005)
   if turn:return B('线装书',x+u,y+v,z+t,a,b,c,q,.0005)
   return B('线装册',x+v,y-u,z+t,b,a,c,q,.0005)
  if stand:
   piece(0,.004,h/2,w-.004,d-.012,h-.007,papers)
   for s in [-1,1]:piece(s*(w/2-.002),0,h/2,.004,d,h,m)
   piece(0,-d/2+.0025,h/2,w,.006,h,m)
   piece(0,-d/2-.001,h*.717,w*.46,.0006,h*.23,C['paper'])
   for a in [.061,.135,.86,.946]:piece(0,-d/2-.001,h*a,w-.004,.002,.0025,C['seam'])
  else:
   piece(0,0,w/2,h-.008,d-.006,w-.0025,papers)
   for s in [0,w-.002]:piece(0,0,s+.001,h,d,.002,m)
   piece(0,-d/2,w/2,h,.004,w,m)
 R.group('desk','12 书案 / 笔架 / 白瓷',True)
 x,y=5.81,5.703
 for dx in [-.935,.935]:
  for dy in [-.393,.393]:
   B('案腿',x+dx,y+dy,.371,.067,.073,.742,'旧',.004)
   B('案足',x+dx,y+dy,.029,.076,.082,.058,'柜',.002)
  B('案侧裙',x+dx,y,.701,.053,.795,.088,'柜',.004)
  for z in (.245,.307):B('横枨',x+dx,y,z,.034,.788,.038,'旧')
 for dy in [-.393,.393]:B('案裙',x,y+dy,.698,1.839,.051,.091,'柜',.003)
 pin('书案',B('书案面',x,y,.77,2.085,.982,.059,'暖',.009))
 B('案边挡',x,y+.466,.819,2.02,.027,.045,'柜',.004)
 for j in range(6):book(5.022+j*.049,5.757+U(-.013,.013),.80,U(.249,.294),.047)
 B('书挡',4.972,5.757,.929,.043,.211,.258,'柜')
 B('书挡',5.32,5.757,.929,.038,.211,.258,'柜')
 for s in [-1,1]:
  B('摊开的账簿封面',5.579+s*.116,5.537,.803,.238,.275,.006,covers[3])
  for k in range(5):
   def page(a,b):
    return (5.579+.226*s*a+.0007*k,5.412+b*.246+.0014*k,.809+.004*k+.03*sin(a*pi*.879)+a*.002*sin(b*6+k))
   R.sheet('册页',page,papers,15,8,.0025)
 # brush rail
 B('笔架座',6.073,5.894,.811,.319,.108,.022,'墨')
 for j in [-1,1]:B('笔架脚',6.073+j*.116,5.894,.966,.016,.018,.31,'旧')
 pin('笔架',B('笔架横档',6.073,5.894,1.111,.359,.021,.021,'柜'))
 for i in range(5):
  a=5.968+i*.051;h=.919-.014*cos(i)
  R.rod('挂笔',(a,5.894,1.115),(a,5.861,1.115),.005,C['brass'])
  R.rod('笔管',(a,5.879,1.104),(a,5.879,h),.0059,'柏')
  R.rod('笔斗',(a,5.879,h+.017),(a,5.879,h-.011),.007,C['ink'])
  R.rod('笔毫',(a,5.879,h-.011),(a,5.879,h-.047),.0069,C['ink'],.00044)
 B('端砚',6.36,5.705,.823,.197,.153,.047,C['ink'],.014)
 B('砚池',6.36,5.705,.8465,.153,.112,.001,mat('墨汁','120F0D',.22),.0)
 B('墨锭',6.423,5.763,.862,.09,.023,.03,C['ink'],.002,(0,0,.19))
 pin('白瓷瓶',R.lathe('白瓷瓶',6.686,5.705,.80,[(0,.051),(.008,.057),(.012,.057),(.031,.071),(.068,.084),(.112,.079),(.148,.061),(.167,.036),(.198,.026),(.233,.028),(.241,.036),(.245,.035),(.246,.029),(.239,.026),(.22,.022),(.167,.03),(.132,.03)],C['ceramic'],60))
 # G001 shows a few slender light branches above the bottle rim. No large bouquet.
 twig=mat('瓶中细枝','694C32',.88,style='wood',axis=2)
 bud=mat('米粒样浅苞','D8CA9A',.86,style='leaf')
 for j,(rise,dx,dy) in enumerate(((.244,.059,.047),(.19,-.071,.008),(.133,.091,-.051))):
  def sprig(t):return V((6.686+dx*t*t,5.705+dy*t+.009*sin(t*2*pi),1.018+t*rise))
  R.thread('瓶中细枝',[sprig(i/9)for i in range(10)],.00217,twig,True)
  for i in range(6):
   p=sprig(.36+.112*i);a=(i*2.3+j*1.83)
   tip=p+V((.031*cos(a),.031*sin(a),.028))
   R.rod('旁枝',p,tip,.0016,twig,.00071,N=6)
   R.rod('淡色小苞',tip,tip+V((.004*cos(a),.004*sin(a),.009)),.005,bud,.003,N=7)
 R.group('chair','13 木椅',True)
 x,y=5.550,4.569
 for i in (-1,1):
  for j in (-1,1):B('椅足',x+i*.172,y+j*.172,.215,.041,.044,.43,'柜',.004)
  B('椅下横枨',x+i*.172,y,.163,.028,.326,.03,'柜')
  B('椅下穿枨',x,y+i*.172,.126,.339,.024,.027,'柜')
  R.rod('椅背柱',(x+i*.172,y-.172,.43),(x+i*.172,y-.219,.90),.039,'柜',rect=True)
  B('椅围',x,y+i*.17,.389,.34,.041,.049,'柜',.004)
 R.rod('背板',(x,y-.173,.44),(x,y-.213,.878),.12,'栗',.025,rect=True)
 B('搭脑',x,y-.214,.892,.449,.068,.052,'柜',.007)
 pin('案椅',B('椅座',x,y,.442,.431,.439,.048,'暖',.006))
 R.group('shelf','14 书架双列 / 绕行动线',True)
 north_tip=2.729
 for l,(x,length,n) in enumerate([(4.5,2.48,5),(6,1.458,3)]):
  y=north_tip-length/2
  # +X facing bays like the game, first row runs south to just beyond the returned panel line
  for side in [-1,1]:
   B('书架端板',x,y+side*(length/2-.021),.835,.392,.042,1.654,'柜',.004)
  pin('长书架' if not l else '短书架',B('书架顶',x,y,1.662,.424,length+.023,.047,'柜',.006))
  B('书架底条',x+.173,y,.049,.041,length-.052,.092,'旧',.003)
  B('书架底条',x-.173,y,.049,.041,length-.052,.092,'旧',.003)
  for i in range(5):B('架后横枋',x-.181,y,.136+i*.309,.026,length-.053,.051,'旧',.002)
  for k in range(5):
   B('书格搁板',x,y,.098+k*.309,.393,length-.08,.029,'柜',.002)
  for i in range(1,n):
   B('书格隔板',x,y+length*(i/n-.5),.866,.372,.029,1.553,'柜',.002)

  # One fixed number of bound volumes in each bay. A few sight lines stay clear.
  rows=(
   [[7,5,-4,0,4],[-5,6,0,7,4],[6,0,-4,4,7],[7,-4,5,4,0],[-5,7,6,0,4]],
   [[6,4,0,-3,7],[5,0,6,-4,4],[-4,7,6,4,0]]
  )[l]
  for j,counts in enumerate(rows):
   for k,count in enumerate(counts):
    yy=y+length*((j+.5)/n-.5);zz=.1125+k*.309
    if count>0:
     dy=U(-.025,.025)
     for m in range(count):
      h=U(.191,.228)
      book(x-.158+h*.353,yy+dy+((count-1)/2-m)*.045,zz,h,.043,True,False)
      if m<min(5,count-1):book(x+.162-.199*.353,yy+dy+((count-1)/2-m)*.045,zz,.199,.043,True,-1)
    else:
     for m in range(-count):book(x+.045,yy+U(-.023,.023),zz+m*.034,.259,.034,False,False)
