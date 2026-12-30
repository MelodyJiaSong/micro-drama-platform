"""固定木作与画芯。三室的开格架各按对应实机墙面分段，统一木料，不统一格数。"""
from roomlib import *
def press(r,x,y,z,width,H,columns,plates=False):
 B=r.box
 D=.477
 sill=.524 if plates else .591
 for sign in [-1,1]:
  B('柜身立梃',x,y+sign*(width/2-.022),z+H/2,D,.044,H,'旧',.004)
  for side in (-1,1):B('柜脚',x+side*.187,y+sign*(width/2-.043),z+.061,.064,.074,.122,'柜',.003)
 B('柜背内衬',x-.224,y,z+.52*H,.032,width-.08,.94*H,'焦',.001)
 B('落柜底座',x,y,z+.112,.472,width-.04,.061,'旧',.004)
 cap=B('架顶',x,y,z+H-.031,.508,width+.036,.062,'柜',.004)
 step=(width-.054)/columns
 for j in range(1,columns):
  B('柜身竖隔',x,y-width/2+.027+j*step,z+.5*(H+sill),.448,.026,H-sill-.11,'旧',.002)
 for j in range(3):
  h=z+sill+(H-sill-.058)/3*j
  B('架层板',x,y,h,.478,width-.054,.037,'柜',.003)
  if plates:
   for i in ((0,2) if j==0 else (2,) if j==1 else (1,3)):
    yy=y+step*(i-1.5)
    for n in range(3 if j==0 else 2):
     r.lathe('碗摞',x+.041,yy,h+.019+n*.028,[(0,.047),(.013,.047),(.028,.064),(.079,.118),(.081,.114),(.033,.052),(.025,.001)],r.china,28)
 nr=3 if plates else columns
 step=(width-.094)/nr
 rows=1 if plates else 3
 ht=(sill-.169)/rows
 for j in range(nr):
  for k in range(rows):
   u=y+step*(j-.5*(nr-1));h=z+.142+ht*(k+.5)
   B('柜底屉',x+.033,u,h,.398,step-.009,ht-.009,'柜',.003)
   B('柜底屉芯',x+.23,u,h,.019,step-.061,ht-.045,'暖',.002)
   r.rod('柜屉拉手',(x+.238,u,h),(x+.278,u,h),.017,r.bronze,N=12)
 return cap

def wallart(r,card,x,y,z):
 # 镜头从南侧门望入。中客房竹梅竹，西客房梅竹梅，南北画芯使用不同的笔势。
 B=r.box;ink=r.C['ink']
 pine=mat('黛绿墨','32472C',.83,style='paper')
 bud=mat('胭脂点蕊','9A5452',.89,style='paper')
 wash=mat('松石淡墨','6E7255',.849,style='paper')
 for j in range(3):
  mid=card=='middle'
  u=x+(.085 if mid else .073)
  Y=y+((1.967+j*1.08) if mid else (1.789+j*.793))
  bamboo=(j!=1)==mid
  page=B('画幅',u,Y,z+1.621,.014,.493,1.474,r.C['paper'])
  r.pin('墨竹'+str(j+1) if bamboo else '折梅'+str(j+1),page)
  if j==0:r.pin('立轴',page)
  for h in [.871,2.378]:
   r.rod('轴杆',(u,Y-.294,z+h),(u,Y+.294,z+h),.013,'旧')
  for d in (-1,1):B('绢边',u+.008,Y+d*.237,z+1.621,.004,.013,1.463,'沿')
  def branch(a,b,c,d,s=1,depth=.01,t=ink):
   r.rod('墨迹',(u+depth,Y+a,z+c),(u+depth,Y+b,z+d),.0034*s,t,.0023*s,N=5)
  def leaf(a,b,c,d,w,t):
   if max(abs(a),abs(c))>.227 or min(b,d)<.902 or max(b,d)>2.338:return
   v=[(u+.016,Y+a,z+b),(u+.016,Y+a*.66+c*.34+w,z+b*.66+d*.34-.006),(u+.016,Y+c,z+d),(u+.016,Y+a*.47+c*.53-w,z+b*.47+d*.53+.008)]
   r.mesh('墨叶',v,[(0,1,2,3)],t)
  sign=1 if j!=2 else -1
  if bamboo:
   for ii,height in enumerate((.99,1.164,.70)):
    a=(-.156+ii*.087)*sign
    for k in range(6):
     h=.978+height*k/6; dy=height/6;b=a+(.018+.012*sin(k*2.8+ii))*sign
     branch(a,b,h,h+dy-.003,1.36-.135*k,t=pine if ii else ink)
     if k>1:
      g=1 if (ii+k+j)%2==0 else -1
      e=b+g*.068
      if abs(e)>.186:e=b-g*.053
      branch(b,e,h+dy,h+dy+.061,.54,.013,pine)
      for i in range(6):
       t=i*.892+.26*ii
       leaf(e,h+dy+.06,e+.103*cos(t),h+dy+.061+.139*sin(t),.009, (pine,ink,wash)[(i+k)%3])
     a=b
  else:
   for ii in range(2):
    a=sign*(-.179+ii*.261)
    for k in range(8-ii*2):
     h=.976+k*.146+ii*.112
     b=a+(.017+.029*cos(k*2.69+ii))*sign*(1 if not ii else -.87)
     branch(a,b,h,h+.146,1.05-.088*k)
     if k>0:
      g=(-1 if k%2 else 1);e=b+g*.089
      if abs(e)>.194:e=b-g*.053
      branch(b,e,h+.104,h+.201,.46,.012)
      for n in range(2):
       py=e-n*.034*g;ph=h+.204-n*.043
       for q in range(5):
        t=2*pi*q/5
        leaf(py,ph,py+.018*cos(t),ph+.017*sin(t),.006,bud if q%2 else wash)
     a=b

