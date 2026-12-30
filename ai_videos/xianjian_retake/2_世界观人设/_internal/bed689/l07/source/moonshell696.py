"""主殿朝西，入口朝南。北侧两廊分达丹房与清泉室，侧室只能由清泉室进入。"""
from moonlib696 import *
def floor(R,kind,u0,u1,v0,v1,tile=1.28):
 x0,x1=X(u0),X(u1);y0,y1=Y(v1),Y(v0)
 if x1<=x0 or y1<=y0:raise AssertionError((u0,u1,v0,v1))
 nx,ny=(max(1,round((b-a)/tile))for a,b in [(x0,x1),(y0,y1)])
 dx=(x1-x0)/nx;dy=(y1-y0)/ny
 R.group('floor',R.area+' · 地面与散水')
 R.block('石地衬层',(x0+x1)/2,(y0+y1)/2,-.0935,x1-x0,y1-y0,.18,'joint')
 for j in range(ny):
  for i in range(nx):
   o=R.block('整铺砂岩',x0+(i+.5)*dx,y0+(j+.5)*dy,-.032,dx-.0016,dy-.0016,.064,kind,.0019)
   o['support']='foot'
def wall(R,n,a,b,H=4.2,thick=.265,mat='wall',both=True,interval=1.76):
 # line from a to b, with full returns on its two ends.
 axis=0 if a[1]==b[1] else 1
 assert a[1-axis]==b[1-axis]
 xx,yy=map(lambda x:sum(x)/2,zip(a,b));L=math.dist(a,b);assert L>0
 S=R.block
 def B(name,t,offset,z,width,depth,height,m,e=.004):
  if axis:return S(name,xx+offset,yy+t,z,depth,width,height,m,e)
  return S(name,xx+t,yy+offset,z,width,depth,height,m,e)
 R.group('walls',R.area+' · 青石墙与竖扶壁',True)
 body=B(n,0,0,H*.5,L+.006,thick,H,mat,.009)
 c=max(1,round(L/interval));w=L/c
 ends=[(-1,1)] if both else [(-1,)]
 for side in ends[0]:
  for z,h,d,m in [(.098,.196,.049,'base'),(.319,.255,.017,mat),(.452,.032,.045,'trim'),(.48,.024,.027,'base'),(H-.15,.169,.052,'base'),(H-.031,.062,.104,'trim')]:
   B('墙脚'if z<.36 else'细腰线'if z<1 else'收檐',0,side*(thick*.5+d*.5),z,L,d,h,m,.005)
  if L<.53:continue
  for j in range(c+1):
   x=(j-c/2)*w
   ew=.167 if j not in (0,c) else .107
   x=x+ew/2 if not j else x-ew/2 if j==c else x
   B('石棱',x,side*(thick*.5+.038),H*.5,ew,.077,H,mat,.006)
   for z in [.15,H-.17]:B('勒柱',x,side*(thick*.5+.051),z,ew+.034,.108,.243,'trim')
  for j in range(c):
   x=(j+.5-c/2)*w
   if w<.55:continue
   for d,color,width in [(.166,'joint',.018),(.186,mat,.013),(.212,'trim',.012)]:
    lo=.431+d;hi=H-.114-d
    for sign in (-1,1):
     B('回边',x+sign*(w/2-d),side*(thick*.5+.0024),(lo+hi)/2,width,.0053,hi-lo,color,.0013)
     B('回边',x,side*(thick*.5+.0024),lo if sign<0 else hi,w-2*d+width,.0053,width,color,.0013)
 return body
def W(R,n,u0,u1,v,H=4.2,**kw):return wall(R,n,(X(u0),Y(v)),(X(u1),Y(v)),H,**kw)
def L(R,n,u,v0,v1,H=4.2,**kw):return wall(R,n,(X(u),Y(v0)),(X(u),Y(v1)),H,**kw)
def door(R,a,b,key,x,y,w,t,H,axis=0,label=True):
 # Clear aperture w by t, thickness .27; exceptional wall thickness offset calibrated in the survey.
 R.group('doors',R.area+' · 门框与过梁',True)
 def B(n,i,z,width,d,height,m,bev=.009):
  if axis:return R.block(n,x,y+i,z,d,width,height,m,bev)
  return R.block(n,x+i,y,z,width,d,height,m,bev)
 lintel=B(key+' · 石过梁',0,(H+t)/2,w+.424,.334,H-t,'wall')
 B(key+' · 檐线',0,t+.119,w+.571,.43,.058,'trim',.007)
 B('过梁下框',0,t+.037,w+.394,.376,.074,'base')
 for s in (-1,1):
  B(key+' · 立挺',s*(w/2+.105),t/2,.21,.35,t,'wall')
  B('门套阴线',s*(w/2+.042),t/2,.029,.381,t,'trim',.004)
  B('门脚',s*(w/2+.119),.125,.232,.399,.25,'base')
 if label:R.portal(a,b,key,(x,y,0),'Y' if not axis else 'X',w,t)
 return lintel
def roof(R,label,x0,x1,y0,y1,h,rise,tiles=False):
 B=R.block
 R.group('roof',R.area+' · 屋盖与顶光')
 # 顶棚正中的高窗带由双坡分开，天光从高侧窗进入。
 mid=(y0+y1)/2;d=(y1-y0)/2+.38;length=x1-x0+.93;t=math.atan2(rise,d);m=math.hypot(d,rise)
 for sign in [-1,1]:
  rot=(-sign*t,0,0);angle=pi*.5-sign*t
  px=(x0+x1)/2;py=mid+sign*d/2;pz=h+rise/2
  B(label+' · 坡顶',px,py,pz,length,m+.1,.118,'tile',.01,rot)
  for j in range(3):
   B('檐下石板',px,mid+sign*(d-.23+j*.084),h-.19+.044*j,length-.329+.09*j,.26,.085,'base' if j!=1 else 'trim',.007)
  if not tiles:continue
  n=max(10,round(length/.178));dx=length/n
  for k in range(n):
   x=px-length/2+dx*(k+.5)
   # Hollow channels and rounded high covers, continuous tile courses.
   a=V((x,mid+sign*(d+.078),h+.076));b=V((x,mid,h+rise+.092))
   R.rod('筒瓦脊',a,b,.048,R.M['tile'],N=12)
   R.rod('滴水',a,a+V((0,sign*.033,-.012)),.051,R.M['pan'],N=14)
   R.rod('压口',a+V((0,sign*.032,-.012)),a+V((0,sign*.044,-.015)),.034,R.M['tile'],N=14)
   if label=='正门' and sign<0:
    R.rim('瓦当花心',*(a+V((0,sign*.047,-.015))),.027,.004,'crest',(pi/2,0,0),13,6)
    R.rod('莲心',a+V((0,sign*.043,-.015)),a+V((0,sign*.055,-.015)),.014,R.M['pan'],N=8)
  for i in range(1,math.ceil(m/.25)):
   f=i/math.ceil(m/.25)
   B('瓦片搭缝',px,mid+sign*d*(1-f),h+rise*f+.071,length,.019,.019,'pan',.003,rot)
 for side in [-1,1]:
  x=x0+.093 if side<0 else x1-.093
  R.mesh('山墙',[(x,mid-d+.3,h-.021),(x,mid+d-.3,h-.021),(x,mid,h+rise-.025)],[(0,1,2)],R.M['base']).modifiers.new('厚度','SOLIDIFY').thickness=.105
  for k in [-1,1]:R.rod('封檐',(x,mid+k*d,h-.015),(x,mid,h+rise-.002),.085,R.M['crest'],.095,rect=True)
 B('屋脊',px,mid,h+rise+.154,length+.119,.237,.232,'crest',.038)
 B('脊心',px,mid,h+rise+.162,length+.128,.24,.051,'base')
def ceiling(R,x0,x1,y0,y1,h,wide=False):
 R.group('roof',R.area+' · 屋盖与顶光')
 B=R.block
 for s in [-1,1]:
  yy=y0 if s<0 else y1
  B('石檐',(x0+x1)/2,yy-s*.079,h-.016,x1-x0,.34,.205,'base',.005)
  B('檐下回边',(x0+x1)/2,yy-s*.184,h-.13,x1-x0,.105,.043,'trim')
 n=max(2,round((x1-x0)/2.37))
 for k in range(n+1):
  x=x0+k*(x1-x0)/n
  B('承梁',x,(y0+y1)/2,h-.07,.178,y1-y0,.245,'base')
  B('枋底',x,(y0+y1)/2,h-.20,.192,y1-y0,.035,'trim')
def shell(R):
 # measured grid limits include the centre of the last legal foot plant
 pal=R.zone('palace','01 · 主供殿')
 ph=7.413
 floor(R,'floor',94.5,131.5,41.5,63.5)
 W(R,'南墙西段',94.5,108.5,63.5,ph)
 W(R,'南墙东段',113.5,131.5,63.5,ph)
 door(R,'hallway','palace','南廊进殿',0,Y(63.5),2.49,3.35,ph)
 L(R,'东面底墙',131.5,41.5,63.5,ph)
 L(R,'西侧南壁',94.5,57.82,63.5,ph)
 L(R,'西侧北壁',94.5,41.5,46.18,ph)
 W(R,'北墙西段',94.5,100.5,41.5,ph)
 W(R,'北墙两门之间',105.5,118.5,41.5,ph)
 W(R,'北墙东段',123.5,131.5,41.5,ph)
 for key,room,u in [('西廊去丹房','pill',103),('东廊去清泉室','clearwell',121)]:
  door(R,'palace',room,key,X(u),Y(41.5),2.39,3.22,ph)
 R.group('clerestory','石雕高窗与横枋')
 glow=mat('天光纸','FFE9C9',.657,glow=.452 if R.state!='shuiyue_after'else .187)
 def panel(x,y,ax,n,r):
  for i in range(n):
   u=(i-(n-1)/2)*r
   def B(tag,along,offset,z,width,depth,h,c):
    if ax==0:return R.block(tag,x+along,y+offset,z,width,depth,h,c,.001)
    return R.block(tag,x-offset,y+along,z,depth,width,h,c,.001)
   B('高窗借光',u,0,ph-.811,r-.201,.039,.609,glow)
   for s in [-1,1]:
    B('石棂横压',u,0,ph-.811+.319*s,r-.108,.16,.067,'dark')
    B('石棂竖压',u+s*(r/2-.111),0,ph-.81,.041,.144,.678,'dark')
   q=(r-.233)/6
   for j in range(7):
    h=u+(j-3)*q
    B('方格',h,0,ph-.811,.032,.064,.609,'base')
    if j<6:B('拐子',h+.5*q,0,ph-.811+(.049 if j%2 else -.049),.019,.056,.211,'base')
   for j in (-1,1):B('横棂',u,0,ph-.811+.104*j,r-.202,.09,.022,'base')
 panel(X(94.5)+.314,Y(52),1,7,1.581)
 for v,z in [(41.5,-.307),(63.5,.307)]:panel(X(113),Y(v)+z,0,12,1.651)
 panel(X(131.5)-.29,Y(52),1,7,1.581)
 ceiling(R,X(94.5),X(131.5),Y(63.5),Y(41.5),ph,True)
 roof(R,'前殿',X(91.5),X(131.5),Y(63.5),Y(41.5),ph+.081,1.732,True)
 R.zone('hallway','02 · 金边红毯甬道')
 floor(R,'floor',108.5,113.5,63.5,71.5,1.037)
 floor(R,'floor',107.5,114.5,71.5,79.5,1.037)
 ch=3.77
 for s in (-1,1):
  L(R,'前廊侧墙',111+3.5*s,71.5,79.5,ch,thick=.206)
  L(R,'后廊侧墙',111+2.5*s,63.5,71.5,ch,thick=.206)
  W(R,'廊转角',111+2.5*s,111+3.5*s,71.5,ch,thick=.206)
 door(R,'hallway','hallway','二道梁',0,Y(71.5),2.414,3.013,ch,label=False)
 R.group('carpet','甬道 · 织毯')
 R.pin('金边长毯',carpet(R,'金边长毯',0,(Y(64.7)+Y(78.52))/2,1.893,Y(64.7)-Y(78.52)))
 ceiling(R,-1.39,1.39,Y(71.5),Y(63.5),ch)
 ceiling(R,-1.95,1.95,0,Y(71.5),ch)
 # 有完整顶面的廊段，门头与长墙服从同一道低脊，不加重檐。
 roof(R,'连接廊',-1.52,1.52,Y(71.5),Y(63.5),ch+.01,.72,True)
 R.zone('stonegate','03 · 水月宫门与门前路')
 W(R,'门前西壁',99.7,109.11,79.5,ch,thick=.31,interval=1.751)
 W(R,'门前东壁',112.89,122.3,79.5,ch,thick=.31,interval=1.751)
 R.pin('青石门楣',door(R,'stonegate','hallway','正门槛',0,0,1.772,2.766,ch))
 for x in [99.7,122.3]:L(R,'外石墙',x,71.5,79.5,ch,thick=.285)
 for a,b in [(99.7,107.5),(114.5,122.3)]:W(R,'后护墙',a,b,71.5,ch,thick=.267)
 roof(R,'正门',X(99.7),X(122.3),0,Y(71.5),ch+.059,1.297,True)
 R.group('tablet','水月宮 · 额刻',True)
 plaque=R.pin('门匾',R.block('青褐石门匾',0,-.228,3.165,1.687,.149,.456,'ore',.023))
 for s in [-1,1]:
  R.block('匾心边线',s*.807,-.304,3.165,.006,.006,.389,'leaf')
  R.block('匾心边线',0,-.304,3.165+s*.193,1.618,.006,.006,'leaf')
 font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf')
 for i,h in enumerate('水月宮'):
  gd=bpy.data.curves.new('石刻'+h,'FONT');gd.body=h;gd.font=font;gd.align_x='CENTER';gd.align_y='CENTER'
  gd.extrude=.009;gd.bevel_depth=.0009;gd.bevel_resolution=1;gd.size=.409;gd.resolution_u=8
  gd.materials.append(R.M['leaf'])
  g=R.new('金填'+h,gd);g.location=((i-1)*.445,-.303,3.169);g.rotation_euler.x=pi/2
  # Freeze the outlines to mesh in the build driver. No dependency on system fonts.
 # 北部两个出入口在主殿北墙，中间隔着完整的石墙。实机使用同一张地图。
 R.zone('pill','04 · 丹房与西甬道')
 h=4.22
 floor(R,'floor',93.5,110.5,22.4,32.5)
 W(R,'北壁',93.5,110.5,22.4,h,interval=3.17)
 L(R,'丹房西墙',93.5,22.4,32.5,h)
 if R.state!='shuiyue_cut':L(R,'丹房东墙',110.5,22.4,32.5,h)
 for a,b in [(93.5,100.5),(105.5,110.5)]:W(R,'丹房南壁',a,b,32.5,h)
 door(R,'pill','pill','丹房口',X(103),Y(32.5),2.346,3.026,h,label=False)
 for u in [100.5,105.5]:L(R,'西侧过道',u,32.5,41.5,3.67,thick=.218)
 floor(R,'floor',100.5,105.5,32.5,41.5)
 ceiling(R,X(93.5),X(110.5),Y(32.5),Y(22.4),h)
 roof(R,'西廊顶',X(100.5),X(105.5),Y(41.5),Y(32.5),3.75,.95,True)
 R.zone('clearwell','05 · 清泉室与东甬道')
 cool=R.state=='shuiyue_cut'
 floor(R,'cool' if cool else 'floor',111.5,128.5,21.5,32.5)
 W(R,'池后石壁',111.5,128.5,21.5,h,interval=1.908,mat='cool')
 L(R,'清泉室西墙',111.5,21.5,32.5,h,mat='cool')
 if not cool:L(R,'池东石壁',128.5,21.5,32.5,h,mat='cool')
 else:
  # Only the continuity set has an east-facing sea window. West and east passages remain distinct.
  L(R,'海窗侧壁北',128.5,21.5,24.61,h,mat='cool')
  L(R,'海窗侧壁南',128.5,28.96,32.5,h,mat='cool')
  x=X(128.5);y=Y((24.61+28.96)*.5);width=Y(24.61)-Y(28.96)
  R.group('overlook','临海石窗 · 已拍版',True)
  R.block('窗下墙',x,y,.453,.262,width,.906,'cool')
  R.pin('观海石窗',R.block('石窗台',x,y,.973,.48,width+.22,.134,'base',.009))
  R.block('顶过梁',x,y,(3.17+h)/2,.266,width,h-3.17,'cool')
  for side in [-1,1]:R.block('窗挺',x,y+side*(width/2-.061),2.139,.358,.168,2.19,'cool',.011)
  R.block('窗楣',x,y,3.167,.382,width+.233,.136,'base',.014)
 for a,b in [(111.5,112.5),(115.5,118.5),(123.5,128.5)]:W(R,'池南石壁',a,b,32.5,h,mat='cool')
 door(R,'clearwell','clearwell','清泉室门洞',X(121),Y(32.5),2.354,3.032,h,label=False)
 for u in [118.5,123.5]:L(R,'东侧过道',u,32.5,41.5,3.67,thick=.221)
 floor(R,'floor',118.5,123.5,32.5,41.5)
 ceiling(R,X(111.5),X(128.5),Y(32.5),Y(21.5),h)
 roof(R,'东廊顶',X(118.5),X(123.5),Y(41.5),Y(32.5),3.75,.95,True)
 roof(R,'丹房与清泉室',X(93.5),X(128.5),Y(32.5),Y(21.5),h+.11,1.85,True)
 R.zone('vow','06 · 榻前侧室')
 floor(R,'floor',106.3,116.6,32.5,39.56)
 W(R,'北壁',106.3,111.5,32.81,h)
 L(R,'榻头石壁',106.3,32.81,39.56,h)
 L(R,'榻尾石壁',116.6,32.5,39.56,h)
 W(R,'花案侧墙',106.3,116.6,39.56,h)
 door(R,'clearwell','vow','清泉室入侧室',X(114),Y(32.5),1.363,2.774,h)
 ceiling(R,X(106.3),X(116.6),Y(39.56),Y(32.5),h)
 roof(R,'侧室',X(106.3),X(116.6),Y(39.56),Y(32.5),h+.048,.825,True)

