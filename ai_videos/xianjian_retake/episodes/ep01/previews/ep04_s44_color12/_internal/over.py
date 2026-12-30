def overhead(n,cfg,review):
 im=Image.new('RGB',(2400,1350),'white');d=ImageDraw.Draw(im)
 ink='#14283b';door='#008567';wood='#835336';gold='#be851e';navy='#152335'
 def pt(v):return tuple(np.rint(np.array([667,551])+np.array(v)*[90,-90]).astype(int))
 def text(x,y,s,size=54,color=ink):
  d.text((x,y),s,font=ImageFont.truetype('msyhbd.ttc',size),anchor='lm',fill=color)
 def box(x,y,w,h,color,edge=None):
  d.rectangle((x-w,y-h,x+w,y+h),fill=color,outline=edge,width=4)
 def symbol(x,y,j,r):
  color=colors[j] if j<3 else [door,wood,gold,'#9c473c',navy][j-3]
  if j==0:d.ellipse((x-r,y-r,x+r,y+r),fill=color)
  if j==1:d.polygon([(x,y-r-6),(x+r+6,y),(x,y+r+6),(x-r-6,y)],fill=color)
  if j==2:box(x,y,r,r,color)
  if j==3:
   for a in [-1,1]:
    d.line([(x+a*r,y+r*.6),(x+a*r,y-r*.6),(x+a*r*.35,y-r*.6)],color,12)
   d.line([(x-r,y+r*.6),(x+r,y+r*.6)],color,4)
  if j==4:
   for t,c in [(r,color),(.72*r,'#fff4df'),(.5*r,color)]:
    d.ellipse((x-t,y-t,x+t,y+t),fill=c)
  if j==5:d.regular_polygon((int(x),int(y),int(r)),6,fill=color)
  if j==6:box(x,y,r,int(r*.39),color)
  if j==7:
   box(x-9,y,23,19,color);d.polygon([(x+10,y),(x+34,y-20),(x+34,y+20)],color)
 box(667,528,540,482,'#faf8f3','#a2a4a4')
 box(667,551,171,450,'#f7ded8')
 cam=cfg['camera'][0];origin=toworld(cam['xy']);aim=toworld(cam['look'])
 u=unit(aim-origin);side=np.array([-u[1],u[0]])
 end=aim+u*1.3;w=np.linalg.norm(end-origin)*18/cam['lens']
 d.polygon([pt(origin),pt(end-side*w),pt(end+side*w)],fill='#d6e7ef')
 for k in [-1,1]:d.line([pt(origin),pt(end+side*w*k)],'#7796a9',4)
 for ob in cfg['object']:
  name=ob['label'];x,y=pt(toworld(ob['xy']))
  if name.startswith('柱'):symbol(x,y,4,30)
  if name=='铜炉':symbol(x,y,5,40)
  if name=='供案':box(x,y,270,50,'#9c473c')
  if name.endswith('墙'):box(x,y,194,13,'#58616c')
 for x in [-1.65,0,1.65]:
  X,Y=pt([x,4.55]);d.rounded_rectangle((X-25,Y-25,X+25,Y+25),13,fill='#cdc2a6')
 for a in [-1,1]:
  x=667+a*153
  d.line([(x,1001),(x,907),(x-a*60,907)],door,17)
  d.line([(x,1001),(x-a*306,1001)],door,5)
 for k,actor in enumerate(cfg['actor']):
  path=actor['path'];p=toworld(path[-1][1:3]);a=unit(toworld(path[-1][3:])-p)
  right=np.array([-a[1],a[0]])
  if len(path)>2:
   start=toworld(path[0][1:3]);x,y=pt(start)
   box(x,y,23,23,'white',colors[k])
   for t in [.2,.37,.54,.71]:
    d.line([pt(start+(p-start)*t),pt(start+(p-start)*(t+.09))],colors[k],7)
  d.polygon([pt(p+a*.38+right*.17),pt(p+a*.74),pt(p+a*.38-right*.17)],fill=ink)
  symbol(*pt(p),k,32)
  if review:
   x,y=pt(p);text(x-47,y-65,names[k],31,colors[k])
 d.polygon([pt(origin+u*x+side*y) for x,y in [(.45,.28),(.45,-.28),(.14,-.11),(.14,-.22),(-.34,-.22),(-.34,.22),(.14,.22),(.14,.11)]],fill=navy)
 d.rounded_rectangle((1300,46,2355,1303),36,fill='#f3f6fa')
 text(1360,123,f"ST{n:02}   /   俯视站位",64)
 for j,label in enumerate(names+['敞开的殿门','立柱','铜炉','供案','摄影机']):
  y=263+123*j
  symbol(1410,y,j,37)
  text(1504,y,label,60,colors[j] if j<3 else ink)
  if j<3:text(1995,y,'入镜' if j in subjects[n-1] else '画外',49,'#465469')
  if j==7:text(1830,y,'浅蓝为视野',45)
  if j==3:text(1940,y,'下方入口',44)
  if j==6:text(1830,y,'浅红为地毯',44)
 d.line([(1360,551),(2280,551)],'#c4ceda',3)
 text(1360,1222,'黑色尖角表示人物朝向',51)
 if n==1:text(105,1110,'紫色空框为姥姥起点，虚线为走位',50,colors[2])
 if review:text(105,1180,f"ST{n}   {cam['lens']} mm   机高 {cam['h']} m",36)
 im.save(z/f'{"audit" if review else "camera"}{n}.png')

