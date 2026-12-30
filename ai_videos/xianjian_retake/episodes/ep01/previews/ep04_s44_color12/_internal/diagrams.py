"""S44 的俯视图和焦平面人物投影，完全从数值绘制，未读入任何校准图。"""
from pathlib import Path
import json,math,tomllib
from PIL import Image,ImageDraw,ImageFont
import numpy as np
z=Path(__file__).resolve().parent.relative_to(Path.cwd()); b=z.parents[1]/'ep04_s44_block10/_internal'
e=z.parents[2]; src=json.loads((b.parent/'preview.json').read_bytes())
cams=json.loads((b/'cams.json').read_bytes())
names=['李逍遥','赵灵儿','姥姥'];keys=['c1_李逍遥','c34_赵灵儿','c35_姥姥']
colors=['#1462c7','#d95a09','#8436ac'];heights=[1.86,1.68,1.74]
subjects=[[0,1,2],[2],[0,1],[2],[1],[2],[0],[0,1,2]]
xy=[(-1.6,-.5),(0,0),(1.9,.65)]
def unit(v):return v/np.linalg.norm(v)
def toplan(x,y):return [round(6+x,4),round(5.6-y,4)]
def toworld(q):return np.array((q[0]-6,5.6-q[1]))
def emit(n,i):
 eye,aim,l=cams[n-1];duration=round(i['end']-i['t'],5)
 f=e/f'scenes/s44/shots/st{n}/planning/overhead.toml'
 s=f'''[meta]
scene = "palacereverse"
note = "S44 · ST{n}。米制，原点在殿后左角，向右为东，向门为南。定机，硬切。"

[[camera]]
t = 0.0
xy = {toplan(*eye[:2])}
h = {eye[2]}
look = {toplan(*aim[:2])}
aim_h = {aim[2]}
lens = {l}
subject = "{keys[subjects[n-1][-1]]}"
shot_size = "{['全景','中近景','中景','近景','近景','中近景','中景','全景'][n-1]}"
'''
 for k,p in enumerate(xy):
  at=xy[2] if k<2 else xy[0] if n in (1,2,7,8) else xy[1]
  route=[(0,*p),(duration,*p)]
  if n==1 and k==2:route=[(0,3.65,1.43),(1.65,3.65,1.43),(2.36,3.05,1.16),(3.13,2.46,.92),(3.85,1.9,.65),(duration,1.9,.65)]
  path=[[t,*toplan(x,y),*toplan(*at)] for t,x,y in route]
  s+=f"""
[[actor]]
key = "{keys[k]}"
label = "{names[k]}"
path = {path}
note = "{'入画' if k in subjects[n-1] else '画外，定位视线'}"
"""
 for title,x,y,w,d,h in [('供案',0,3.6,6,1.15,.98),('铜炉',0,2,.9,.9,.84),('红毯',0,0,3.8,12,.01),('左墙',-3.85,-5,4.3,.25,3),('右墙',3.85,-5,4.3,.25,3)]+[('柱'+str(k)+str(y),k*4.2,y,.52,.52,5.2) for k in (-1,1) for y in (-4,-1,2,5)]:
  s+=f"""
[[object]]
label = "{title}"
xy = {toplan(x,y)}
size = [{w},{d}]
h = {h}
"""
 s+=f"""
[[beat]]
t0 = 0.0
t1 = {duration}
text = "{i['detail']}"
"""
 if f.exists() and not f.read_text('utf8').startswith('[meta]\nscene = "palacereverse"'):raise ValueError(f)
 f.write_text(s,encoding='utf8');return tomllib.loads(s)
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
 d.line([(1360,570),(2280,570)],'#c4ceda',3)
 text(1360,1222,'黑色尖角表示人物朝向',51)
 if n==1:text(98,1080,'紫色空框为姥姥起点',46,colors[2]);text(98,1140,'虚线为走位',46,colors[2])
 if review:text(105,1220,f"ST{n}   {cam['lens']} mm   机高 {cam['h']} m",36)
 im.save(z/f'{"audit" if review else "camera"}{n}.png')

def figures(n,cfg):
 cam=cfg['camera'][0];eye=np.r_[toworld(cam['xy']),cam['h']];aim=np.r_[toworld(cam['look']),cam['aim_h']]
 f=unit(aim-eye);r=unit(np.cross(f,[0,0,1]));up=np.cross(r,f)
 def proj(v):
  rel=v-eye
  return tuple(np.rint([960+1920*cam['lens']/36*(rel@r)/(rel@f),540-1920*cam['lens']/36*(rel@up)/(rel@f)]).astype(int))
 im=Image.new('RGB',(1920,1080),'white');d=ImageDraw.Draw(im)
 for k in sorted(subjects[n-1],key=lambda k:-np.linalg.norm(eye[:2]-xy[k])):
  path=cfg['actor'][k]['path'][-1];p=toworld(path[1:3]);forward=unit(toworld(path[3:])-p)
  a=np.r_[forward,0];h=heights[k];c=np.r_[p,.02]
  def v(x,y):return np.array(proj(c+r*x+[0,0,h*y]+a*(.115 if n==7 else 0)*max(0,(y-.48)*2)))
  def polygon(pairs):d.polygon([tuple(v(x,y)) for x,y in pairs],colors[k])
  polygon([(-.215,0),(-.196,.49),(-.245,.78),(-.207,.82),(-.076,.856),(-.065,.89),(.065,.89),(.076,.856),(.207,.82),(.245,.78),(.196,.49),(.215,0)])
  head=v(0,.92);radius=abs(v(.134,.92)[0]-head[0])
  orient=float(a@r);front=max(0,float(-a@f))
  d.ellipse([tuple(head-[radius,int(radius*1.17)]),tuple(head+[radius,int(radius*1.17)])],fill=colors[k])
  tip=head+np.array([int(orient*radius*1.37),0])
  d.polygon([tuple(tip),tuple(head+[0,int(radius*.51)]),tuple(head-[0,int(radius*.51)])],colors[k])
  if front>.08:
   fore=head+np.array([int(orient*radius*.79),0]);rad=max(3,int(radius*.21))
   d.line((tuple(fore-[0,rad]),tuple(fore+[0,rad])),fill='white',width=max(3,int(radius*.09)))
 im.save(z/f'person{n}.png')
for n,i in enumerate(src['items'],1):
 cfg=tomllib.loads((e/f'scenes/s44/shots/st{n}/planning/overhead.toml').read_text('utf8'));overhead(n,cfg,False);overhead(n,cfg,True);figures(n,cfg)


