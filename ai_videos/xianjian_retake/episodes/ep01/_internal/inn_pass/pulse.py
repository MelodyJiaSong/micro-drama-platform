from cutlib import *
st=setup(1)
C=Cut()
ed=read(base1/'edl.json');mix=read(base1/'mix.json')
def put(k,a,b,n,why,g='',**opts):
 C.put(k,a/24,b/24,length=n/24,grade=g+grade,comment=why,**opts)
grade='eq=saturation=.908:brightness=.004:contrast=1.003,colorbalance=rm=-.014:bm=.013'
for n,row in enumerate(ed['edits']):
 k=row['key'];asset=ed['sources'][k];C.files[k]=asset
 if n==2:
  put(k,3,26,23,'留出梦外的呼喊。')
  put(k,26,128,94,'梦话和动作同时收短八帧。')
  put(k,128,214,86,'睁眼前留白。')
 elif n==10:
  put(k,321,454,133,'说完你爹，笑意还在。')
  put('g6',289,311,22,'用同一只手的反向动作接回她腰间。','reverse,setpts=PTS-STARTPTS,',zoom=1.68,pan=.46,tilt=.755)
 elif n==15:
  put(k,439,565,126,'切时手已在领口，保持视线。')
 elif n==16:
  put(k,565,624,60,'等到指尖真正松开，才换回双人镜头。')
 else:
  v=dict(row,start=C.frame,end=C.frame+row['end']-row['start'])
  C.edits.append(v);C.frame=v['end']
  path=base1/slug(asset,row);dest=st/slug(asset,v)
  if not dest.exists():shutil.copy2(path,dest)
  assert sha(path)==sha(dest)
def warp(a):
 v=a-min(8,max(0,(a*24-808)*8/102))/24
 if a>=1673/24-.00001:v+=22/24
 if a>2071/24:v-=min(46,a*24-2071)/24
 if a>=2291/24-.00001:v+=12/24
 return v
assert abs(warp(ed['duration'])-C.total)<.0001
ma=[dict(i,t=warp(i['t']),photoAt=warp(i['photoAt']))for i in ed['marks']]
sub=[[round(warp(l),3),round(warp(r),3),words]for l,r,words in ed['subs']]
C.sound()
for h,r in enumerate(mix['tracks']):
 k=r['file'];db=r['adjustment'];a=r['at'];b=r['source'];dur=r['duration']
 def piece(l,o,offset,fade,speed=1):
  C.track(k,l+offset,b+l-a,o-l,db,fade,speed=speed,manual=True,why=r['why'])
 if h==1:
  piece(a,33.71,0,(.16,.057));piece(33.647,37.986,0,(.053,.066),102/94)
  piece(37.909,a+dur,-8/24,(.046,.038))
 elif h==6:
  piece(a,86.632,14/24,(.16,.205));piece(88.315,93.58,-32/24,(.177,.10));piece(93.48,95.715,-32/24,(.082,.16),.826)
 elif h==3:
  piece(a,a+dur,-8/24,(r['fade'][0],.28))
  C.track(mix['tracks'][12]['file'],69.04,5.32,1.36,-35,(.49,.22),why='衣袖收回，弦乐延续到下个镜头')
 elif h==24:
  g=ep/'scenes/s1/groups'
  f1=next((g/'g3/renders').glob('*/ep1_s1_g3_a82c12af.mp4'));f2=next((g/'g1/renders').glob('*/ep1_s1_g1_cec42fb1.mp4'))
  C.track(rel(f1),0,0,6.38,-22,(.019,.42),points=[(0,-2),(1.6,-1.6),(3,2),(5.84,2),(6.83,1)],why='低频冲击、上扬的弓弦和脚步交错，切在撞击声之前。')
  C.track(rel(f2),6.05,4.21,2.19,-22.8,(.41,.445),why='低铜管进到妖怪笑声前。')
 elif h==25:continue
 else:
  shift=0 if h>=22 else (-8 if h in (0,2,11)else 14 if h in (4,5,12)else -20)/24
  C.track(k,a+shift,b,dur,db,r['fade'],points=r['envelope'],speed=r['speed'],manual=True,why=r['why'])
finish(st,C,ma,sub,st/(name1+'.mp4'))

