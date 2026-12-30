"""由同版工程水平截线、演员静姿、实测门洞、锚点绘制勘景校核图。原图不改动。"""
from pathlib import Path
import json,math,sys,hashlib,itertools,os
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
cv2.setNumThreads(1)
B=Path(__file__).resolve().parent
m=B/sys.argv[1];geo=m/'sections741'
assert m.name in ('m50','m51')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
read=lambda p:json.loads(p.read_bytes())
@lru_cache(maxsize=None)
def face(size,bold=False,number=False):
 return ImageFont.truetype('C:/Windows/Fonts/'+(('consolab.ttf'if bold else 'consola.ttf') if number else ('msyhbd.ttc' if bold else 'msyh.ttc')),size)
ink='#20363B';navy='#17383D';quiet='#4D6363';gold='#EABA77';pearl='#F7F5EE';red='#AC3F27';teal='#007B78';muted='#B6C4BC';fig='#813251'
W,H=2460,1600
left,top,right,bottom=68,204,1792,1458
def start(k,level):
 code=sha(Path(__file__))
 result=read(geo/(k+'.json'))
 d=np.load(geo/(k+'.npz'))
 assert result['file']==sha(geo/(k+'.npz'))and result['actor']==sha(B/'body691.py')
 assert result['code']==sha(B/'section741.py')
 assert result['project']==sha(m/(k+'_689.blend')) and result['layout']==sha(m/(k+'_layout.json'))
 used={}
 def get(p):
  used[p.relative_to(m).as_posix()]=sha(p)
  return read(p)
 get(geo/(k+'.json'))
 a=get(m/(k+'_through.json'))
 assert not a['contacts'] and not a['incomplete']
 layout={**get(m/'yuhang_layout.json'),**get(m/(k+'_layout.json'))}
 assert a['project']==result['project'] and a['layout']==result['layout']
 measurements=a['measurements']
 state='打斗后' if k=='yuhang_after'else '常态'
 front=level==0
 x0,x1,y0,y1=((-13.5,20.,-33.4,-8.7)if front else (-15.15,13.75,-14.,7.0))
 scale=min((right-left)/(x1-x0),(bottom-top)/(y1-y0))
 xcenter=(x0+x1)*.5;ycenter=(y0+y1)*.5
 def pt(x,y):return (round((left+right)*.5+(x-xcenter)*scale),round((top+bottom)*.5-(y-ycenter)*scale))
 img=Image.new('RGB',(W,H),pearl)
 draw=ImageDraw.Draw(img)
 def text(x,y,label,size=25,color=ink,bold=False,anchor='lm',number=False):
  draw.text((x,y),str(label),font=face(size,bold,number),anchor=anchor,fill=color)
 def line(a,b,col=ink,w=2):draw.line([a,b],fill=col,width=w)
 def roundbox(box,r,fill,stroke=None,width=1):draw.rounded_rectangle(box,r,fill=fill,outline=stroke,width=width)
 def circ(x,y,r,fill,stroke=None,width=1):draw.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=stroke,width=width)
 def worldline(x,y,u,v,color,w):line(pt(x,y),pt(u,v),color,w)
 def banner(x,y,name,col=navy,size=25):
  width=face(size,True).getlength(name)
  roundbox((x-width*.5-12,y-23,x+width*.5+12,y+22),6,col)
  text(x,y-1,name,size,'white',True,'mm')
 def call(x,y,label,dx,dy):
  a,b=pt(x,y);c,e=a+dx,b+dy
  length=face(20,True).getlength(label)
  line((a,b),(c,e),'#FFF9EA',6);line((a,b),(c,e),red,2)
  circ(a,b,6,red,'#FFF9EA',2)
  roundbox((c-length*.5-9,e-17,c+length*.5+9,e+18),5,'#FFF9EA',red,1)
  text(c,e-1,label,20,red,True,'mm')
 def cut(height,slices):
  edges=[]
  for i in slices:
   seg=d['cut'+str(i+(7 if height else 0))]
   ok=(seg[:,:,0].min(axis=1)<x1)&(seg[:,:,0].max(axis=1)>x0)&(seg[:,:,1].min(axis=1)<y1)&(seg[:,:,1].max(axis=1)>y0)
   q=seg[ok].astype(np.float32)
   q[:,:,0]=(q[:,:,0]-xcenter)*scale+(right-left)*.5
   q[:,:,1]=(ycenter-q[:,:,1])*scale+(bottom-top)*.5
   edges.append(np.rint(q*2).astype(np.int32))
  a=np.concatenate(edges)
  tmp=np.zeros((2*(bottom-top),2*(right-left)),np.uint8)
  for j in range(0,len(a),12000):
   cv2.polylines(tmp,list(a[j:j+12000]),False,255,3,lineType=cv2.LINE_AA)
  return cv2.resize(tmp,(right-left,bottom-top),interpolation=cv2.INTER_AREA)
 draw.rectangle((0,0,W,155),fill=navy)
 text(70,46,'仙剑奇侠传    /    余杭镇    /    余杭客栈',24,gold,True)
 title=['门前、井台与街口','一楼房间与穿堂路线','二楼客房与回廊'][level]
 text(68,104,title,49,'#FCFAF4',True)
 text(2386,51,'YH  '+('0'+str(level+1))+'       '+m.name.upper()+'     '+result['project'][:12].upper(),27,'#F8D69F',True,'rm',True)
 text(2386,108,state+'    ·    勘景校核图',32,'white',True,'rm')
 draw.rectangle((left,top,right,bottom),fill='#FCFBF7')
 for x in range(math.ceil(x0),math.floor(x1)+1):
  u,v=pt(x,y1)
  line((u,top),(u,bottom),'#DEE4DC' if x%5==0 else '#EBEDE7',2 if x%5==0 else 1)
  if x%5==0:text(u,top-22,str(x),19,quiet,False,'mm',True)
 for y in range(math.ceil(y0),math.floor(y1)+1):
  u,v=pt(x0,y)
  line((left,v),(right,v),'#DEE4DC' if y%5==0 else '#EBEDE7',2 if y%5==0 else 1)
  if y%5==0:text(left-9,v,str(y),19,quiet,False,'rm',True)
 for z,slices,color in ([(False,[0,1,2,3],'#C9C9BE'),(True,[0,1,2,3],'#728689'),(True,[4,5,6],'#284346')] if level==2 else [(False,[0,1],'#8F9D97'),(False,[2,3],'#5F7875'),(False,[4,5,6],'#304448')]):
  mask=cut(z,slices)
  if level==2 and not z:
   mask[:max(0,pt(0,-2.62)[1]-top),:]=0
   mask=(mask*.42).astype(np.uint8)
  img.paste(color,(left,top,right,bottom),Image.fromarray(mask))
 draw=ImageDraw.Draw(img)
 colors=[teal,'#0370A1','#9B6316']
 paths=[];man=[]
 def route(pts,c=0,tag=''):
  seq=[]
  for a,b,*_ in pts:
   if x0<a<x1 and y0<b<y1:
    if not seq or seq[-1]!=pt(a,b):seq.append(pt(a,b))
  if len(seq)<2:return
  assert not any(math.dist(j,l)>10*scale for j,l in zip(seq,seq[1:]))
  paths.append(dict(name=tag,points=len(seq)))
  draw.line(seq,fill='#FFFCF2',width=12,joint='curve')
  draw.line(seq,fill=colors[c],width=6,joint='curve')
  circ(*seq[0],8,colors[c],'white',2)
  a1=seq[-1];a0=next((xy for xy in reversed(seq)if math.dist(xy,a1)>16),seq[0])
  u=math.atan2(a1[1]-a0[1],a1[0]-a0[0])
  tri=[a1]+[(a1[0]-20*math.cos(u+i),a1[1]-20*math.sin(u+i)) for i in (-.49,.49)]
  draw.polygon(tri,fill=colors[c])
 def actor(room,label,c=0,items=(),trace=True):
  inp=m/(k+('_blocking_sickbed.json' if room=='sickbed'else '_actor_'+room+'.json'))
  obj=get(inp)
  assert obj['project']==result['project'] and not obj['intersections']and not obj['ground']
  offset=1 if room=='sickbed'else 2
  points=[p[offset:] for p in obj['trace']if p[0]==label]
  assert points
  if trace:route(points,c,label)
  for h in items:
   p=points[round(h*(len(points)-1))]
   if x0<p[0]<x1 and y0<p[1]<y1:man.append([p,room,label])
 def traverse(name,c=0):
  t=measurements[name]
  assert not(t['contacts']or t['gaps']or t['blocked'])
  route(t['trace'],c,name)
 if level==1:
  actor('hall','大堂入口至梯脚',0,(.23,.83))
  actor('hall','从梯脚依次到两扇格门',0)
  actor('sickbed','过门',0,(.91,))
  actor('store','穿过柴房格门',0,(.92,))
  actor('store','到达第一步',0)
  actor('kitchen','从柜前到厨房砖廊',1,(.47,))
  actor('kitchen','厨房砖廊入内',1,(.48,))
  actor('linklower','由灶间侧门入西间',1,(.54,))
  actor('linkannex','由梯脚入厢房',0,(.5,))
  traverse('上楼梯',2)
 elif level==2:
  actor('loft','卧房出门至回廊西段',0,(.21,.70,))
  actor('loft','梯头经北廊入西间',1,(.30,))
  actor('bed','走到书架间',1,(.76,))
  actor('middle','房间入口_middle',1,(.74,))
  traverse('西客房沿桌前绕到床尾',1)
  traverse('中客房绕桌往床畔',1)
  traverse('上楼梯',2)
 else:
  actor('inn','门石至西舍',1,(.75,))
  actor('inn','门前至井两侧',1,(.19,))
  actor('inn','门石向东穿街口',0,(.66,))
  actor('inn','门石向东南穿篱到横街',0,(.35,.82))
  actor('inn','院中穿过巷口',2,(.31,))
 def figure(cx,cy,pixelScale,view,theta=0):
  verts=d['vertices']
  if view=='front':
   xy=verts[:,[1,2]].copy()
   xy[:,1]*=-1
  else:
   u=math.cos(theta);v=math.sin(theta)
   xy=verts[:,:2]@np.array([[u,-v],[-v,-u]])
  xy=xy*pixelScale+np.array([cx,cy])
  box=xy.min(axis=0).astype(int)-6;hi=xy.max(axis=0).astype(int)+7
  mask=np.zeros((int(hi[1]-box[1]),int(hi[0]-box[0])),np.uint8)
  for tri in np.rint(xy[d['triangles']]-box).astype(np.int32):
   cv2.fillConvexPoly(mask,tri,255,lineType=cv2.LINE_AA)
  img.paste('#FFFCF2',tuple([*box,*hi]),Image.fromarray(cv2.dilate(mask,np.ones((5,5),np.uint8))))
  img.paste(fig,tuple([*box,*hi]),Image.fromarray(mask))
 for p,room,label in man:figure(*pt(*p[:2]),scale,'top',p[3])
 doors=[(i+1,q) for i,q in enumerate(a['portals']) if (i==8 if front else q['origin'][2]==(0 if level==1 else 3.6))]
 for i,q in doors:
  x,y=pt(*q['origin'][:2])
  circ(x,y,17,ink,'white',2);text(x,y,str(i),23,'white',True,'mm',True)
 if level==1:
  for x,y,name in [(-11.25,5.18,'客房 · 补景'),(-5.42,5.18,'厢房 · 补景'),(1.92,5.18,'李大娘卧房'),(10,5.18,'柴房'),(-9.8,-5.88,'后厨'),(5.78,-8.91,'大堂')]:
   banner(*pt(x,y),name)
  for room,key,lab,dx,dy in [('kitchen','双眼灶1','四口灶',66,-48),('hall','柜台','柜台',-68,65),('hall','中席','中席',-62,-65),('store','竖杆','竖杆',37,120),('hall','梯脚','梯脚',73,45)]:
   call(*layout[room]['anchors'][key][1:3],lab,dx,dy)
 elif level==2:
  for x,y,name in [(-7.84,5.18,'西客房'),(-.52,5.18,'中客房'),(9.31,2.1,'李逍遥卧房'),(-6.27,-1.86,'回廊')]:
   banner(*pt(x,y),name)
  for key,lab,dx,dy in [('书案','书案',52,66),('暗板','暗板',-47,88),('白手巾','白手巾',92,105)]:
   call(7.75,5.7,lab,dx,dy) if key=='暗板' else call(*get(m/'yuhang_layout.json')['bed']['anchors'][key][1:3],lab,dx,dy)
  call(-8.08,-2.835,'梯顶',-74,67)
  banner(*pt(2.1,-8.15),'挑空 · 下方为大堂',quiet)
 else:
  banner(*pt(3.4,-10.5),'正门向南')
  banner(*pt(-10.45,-16.12),'西舍')
  banner(*pt(16.30,-14.4),'向东接街口')
  banner(*pt(13.88,-29.93),'向南至横街')
  banner(*pt(-5.77,-30.6),'西南巷 · 补景',quiet)
  for key,lab,dx,dy in [('井心','井心',65,125),('蓝布洗衣盆','蓝布盆',-82,44),('井沿提桶','提桶',-44,-85)]:
   call(*layout['inn']['anchors'][key][1:3],lab,dx,dy)
  call(10.95,-26.58,'东南篱口',102,19)
  call(-8.44,-18.24,'西舍门',59,78)
 # 标尺与方位尺
 draw.rectangle((left,top,right,bottom),outline='#9EADA5',width=2)
 a0,b0=left+40,bottom-40
 roundbox((a0-14,b0-48,a0+scale*5+75,b0+20),6,pearl)
 for j in range(5):
  draw.rectangle((a0+j*scale,b0-11,a0+(j+1)*scale,b0+2),fill=ink if j%2==0 else 'white',outline=ink)
 text(a0,b0-30,'0',19,ink,True,'mm',True)
 text(a0+scale,b0-30,'1',19,ink,True,'mm',True)
 text(a0+scale*5,b0-30,'5 m',19,ink,True,'mm',True)
 x,y=right-150,bottom-70
 roundbox((x-32,y-104,x+130,y+30),9,pearl)
 for xx,yy in [(x+74,y),(x,y-58)]:line((x,y),(xx,yy),ink,3)
 draw.polygon([(x,y-68),(x-6,y-51),(x+6,y-51)],fill=ink)
 draw.polygon([(x+82,y),(x+68,y-6),(x+68,y+6)],fill=ink)
 text(x,y-84,'北 +Y',18,ink,True,'mm')
 text(x+104,y,'+X',20,ink,True,'mm',True)
 sx=1844
 def sub(y,title):
  text(sx,y,title,28,ink,True)
  line((sx,y+28),(2390,y+28),muted,2)
 sub(225,'人体与方位')
 figure(sx+66,496,113,'front')
 text(sx+146,315,'1.77 m',41,fig,True,'lm',True)
 text(sx+146,371,'着衣替身    肩宽 0.55 米',24,ink,True)
 text(sx+146,425,'门槛中心    X 3.40    Y −12.50',22,quiet)
 text(sx+146,471,'楼面标高    '+('3.60 米' if level==2 else '0.00 米'),22,quiet)
 sub(559,'实测门洞    /    净宽 × 净高（米）'if not front else '院落交接    /    宽高与坐标（米）')
 names=['逍遥卧房','中客房','西客房','大娘卧房','楼下厢房','楼下客房','柴房','厨房砖廊','正门']
 for j,(i,q) in enumerate(doors):
  y=630+60*j;circ(sx+16,y,16,navy)
  text(sx+16,y,i,21,'white',True,'mm',True)
  text(sx+56,y,'正门宽 × 高' if front else names[i-1],23,ink,True)
  text(2384,y,f"{q['width']:.3f} × {q['height']:.3f}",26,ink,False,'rm',True)
 if front:
  for j,(name,values)in enumerate([('井心','7.520   −20.731'),('西舍门','−8.440   −18.240'),('向东','13.690   −16.030'),('篱口','10.950   −26.580'),('横街转西','10.950   −39.471')]):
   y=697+59*j;text(sx+54,y,name,23,ink,True)
   text(2386,y,values,25,ink,False,'rm',True)
 if level==2:
  for j,(name,values)in enumerate([('顶级踏步','−8.080    −2.835'),('暗板锚点','7.750     5.700'),('竖向通行','开启至 88°')]):
   y=824+59*j;text(sx+54,y,name,23,ink,True);text(2386,y,values,24,ink,False,'rm')
 sub(1035,'静态走位与取景边界')
 labels=[['东向与东南两条实测出口','院内至西舍与井台','西南巷为影视补景'],['正门、大堂及北侧房门','柜台、厨廊和补景侧门','上楼梯，共 20 级'],['回廊与卧房连接','房间入口与床前停位','由一楼向西登梯']][level]
 for j,label in enumerate(labels):
  y=1106+53*j;line((sx+2,y),(sx+57,y),colors[j],7);text(sx+82,y,label,23,ink)
 lines=[['蓝、褐衣盆对应事件 86、87。','角色携盆时关闭对应集合。','横街和西南巷仅用于布景衔接。'],['中席'+('南凳翻倒，一杯倾覆，桌面留茶渍。' if k=='yuhang_after' else '四凳四杯，白壶居中。'),'楼下两间客房属于影视补景。','大娘卧房接一楼大堂。'],['灰线为下层投影，挑空处无楼板。','暗口须先竖直抬升，再向南横移。','未验证攀爬受力与连续动作。']][level]
 roundbox((sx-8,1260,2400,1458),12,'#EAEEE8')
 for j,lab in enumerate(lines):text(sx+13,1301+j*54,lab,22,quiet)
 line((left,1508),(2390,1508),muted,2)
 text(left,1550,'实测截面叠绘    /    细网格 1 米    /    紫色为等身替身定位    /    线条只表示已测路线，未覆盖连续表演。',23,quiet)
 text(2390,1550,k+'   •   Z ↑',22,ink,True,'rm',True)
 target=m/'inspection'/('atlas_'+k)
 target.mkdir(exist_ok=True,parents=True)
 key=['yard','floor1','floor2'][level]
 f=target/(key+'.jpg')
 meta=f.with_suffix('.json')
 if f.exists() and meta.exists() and read(meta)['program']!=code:
  archive=geo/'drafts';archive.mkdir(exist_ok=True)
  for orig in [f,meta]:
   path=archive/(k+'_'+orig.stem+'_'+sha(orig)[:14]+orig.suffix)
   if not path.exists():path.write_bytes(orig.read_bytes())
   assert path.read_bytes()==orig.read_bytes()
 img.save(f,quality=96,subsampling=0)
 record=dict(project=result['project'],layout=result['layout'],level=level,program=code,site=k,source=used,image=sha(f),grid=1,scale=scale,sections=result['heights'],stature=1.77,shoulder=.55,samples=man,paths=paths)
 meta.write_text(json.dumps(record,indent=2,ensure_ascii=False),'utf8')
 print(k,key,'segments',len(paths),'stops',len(man),flush=True)
if __name__=='__main__':
 for group in sys.argv[2:] or ('yuhang','yuhang_after'):
  for level in ([1,2,0]if group=='yuhang'else[1,2]):start(group,level)

