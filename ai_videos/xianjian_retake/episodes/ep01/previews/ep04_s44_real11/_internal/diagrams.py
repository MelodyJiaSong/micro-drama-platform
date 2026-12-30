"""S44 的俯视图和焦平面人物投影，完全从数值绘制，未读入任何校准图。"""
from pathlib import Path
import json,math,tomllib
from PIL import Image,ImageDraw,ImageFont
import numpy as np
z=Path(__file__).resolve().parent.relative_to(Path.cwd()); b=z.parents[1]/'ep04_s44_block10/_internal'
e=z.parents[2]; src=json.loads((b.parent/'preview.json').read_bytes())
cams=json.loads((b/'cams.json').read_bytes())
names=['李逍遥','赵灵儿','姥姥'];keys=['c1_李逍遥','c34_赵灵儿','c35_姥姥']
colors=[97,165,42];heights=[1.86,1.68,1.74]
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
 im=Image.new('L',(1400,1480),255);d=ImageDraw.Draw(im)
 def pt(v):return tuple(np.rint(np.array([700,615])+v*[94,-94]).astype(int))
 def line(u,v,color=60,width=4):d.line([pt(u),pt(v)],fill=color,width=width)
 def circle(c,r,color,edge=75):d.ellipse([pt(c+[-r,r]),pt(c+[r,-r])],fill=color,outline=edge,width=3)
 def rect(c,w,h,color,edge):
  d.rectangle((pt(c+[-w/2,h/2]),pt(c+[w/2,-h/2])),fill=color,outline=edge,width=3)
 def label(at,text,size=26):d.text(pt(at),text,font=ImageFont.truetype('msyh.ttc',size),anchor='mm',fill=22)
 rect(np.array([0,.25]),12,10.7,252,72)
 rect(np.array([0,0]),3.8,10,241,220)
 cam=cfg['camera'][0];origin=toworld(cam['xy']);aim=toworld(cam['look'])
 u=unit(aim-origin);side=np.array([-u[1],u[0]])
 end=aim+u*1.3;w=np.linalg.norm(end-origin)*18/cam['lens']
 d.polygon([pt(origin),pt(end-side*w),pt(end+side*w)],fill=225)
 for k in [-1,1]:line(origin,end+side*w*k,124,3)
 for ob in cfg['object']:
  name=ob['label'];c=toworld(ob['xy'])
  if name=='红毯':continue
  if name.startswith('柱') or name=='铜炉':circle(c,ob['size'][0]/2,197)
  else:rect(c,*ob['size'],190,110)
 for x in [-1.65,0,1.65]:circle(np.array([x,4.55]),.31,195)
 for k,actor in enumerate(cfg['actor']):
  path=actor['path'];p=toworld(path[-1][1:3]);a=unit(toworld(path[-1][3:])-p)
  right=np.array([-a[1],a[0]])
  if len(path)>2:
   start=toworld(path[0][1:3])
   circle(start,.24,255,118)
   line(start,p,106,6)
   if review:label(start+[0,.52],'起步 1.65 s')
  d.polygon([pt(p+right*.22),pt(p+a*.66),pt(p-right*.22)],fill=20)
  circle(p,.28,colors[k],22)
  if review:label(p+[0,.58],names[k]+('  3.85 s' if k==2 and n==1 else ''))
 d.polygon([pt(origin+u*x+side*y) for x,y in [(.28,0),(.08,.23),(.08,.14),(-.29,.14),(-.29,-.14),(.08,-.14),(.08,-.23)]],fill=0)
 if review:
  label(np.array([0,6.12]),f"S44  /  ST{n}     {cam['lens']} mm     机高 {cam['h']} m     0 – {cfg['beat'][0]['t1']:.2f} s",33)
  label(np.array([0,3.6]),'供案');label(np.array([0,-5.45]),'殿门')
  line(np.array([-5,-6]),np.array([-4,-6]),0,8);label(np.array([-4.5,-6.4]),'1 m')
  label(np.array([0,-8.6]),'尖端表示朝向    浅灰扇区表示机位水平视野    '+('姥姥从右侧移入' if n==1 else '三人站位延续'))
 im.save(z/f'{"audit" if review else "camera"}{n}.png')
def figures(n,cfg):
 cam=cfg['camera'][0];eye=np.r_[toworld(cam['xy']),cam['h']];aim=np.r_[toworld(cam['look']),cam['aim_h']]
 f=unit(aim-eye);r=unit(np.cross(f,[0,0,1]));up=np.cross(r,f)
 def proj(v):
  rel=v-eye
  return tuple(np.rint([960+1920*cam['lens']/36*(rel@r)/(rel@f),540-1920*cam['lens']/36*(rel@up)/(rel@f)]).astype(int))
 im=Image.new('L',(1920,1080),255);d=ImageDraw.Draw(im)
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
   d.line((tuple(fore-[0,rad]),tuple(fore+[0,rad])),fill=245,width=max(3,int(radius*.09)))
 im.save(z/f'person{n}.png')
for n,i in enumerate(src['items'],1):
 cfg=emit(n,i);overhead(n,cfg,False);overhead(n,cfg,True);figures(n,cfg)

