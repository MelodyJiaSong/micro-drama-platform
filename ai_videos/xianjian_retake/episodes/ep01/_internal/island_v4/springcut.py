from thundernav import *
from score3 import wav as track
import cv2,numpy as np,random,math,shutil,subprocess
os.chdir(R);cv2.setNumThreads(3)
here=I/'reeds'
src=I/'meet'
for name,p in [('spring',spring),('full',root)]:
 origin=here/(name+'_before.json')
 if not origin.is_file():shutil.copy2(p/'preview.json',origin)
old=rd(here/'spring_before.json');om=rd(here/'full_before.json');q=rd(spring/'_internal/edits.json');items=old['items']
st3=12692
fps=24
start=401
finish=round(items[25]['t']*24)
events=rd(work/'evidence.json')
times=[t for t,k,v in events['events'][0][0] if k=='sfx' and v==107]
assert len(times)==7
first=1688
hits=[first+round((t-times[0])*.024)for t in times]
assert hits==[1688,1765,1805,1841,1844,1853,1887],hits
# Source frame coordinates refer to the full camera gate of one 406 by 228 storyboard panel.
plans=[];recipes={};avatar={}
def edit(name,j,length,mode,guidance='',area=None,**opts):
 x=plans[-1]['last'] if plans else start
 plans.append(dict(title=name,idx=j,first=x,last=x+length,mode=mode,detail=guidance or name,area=area,**opts))
def orig(j,name,detail=''):
 edit(name,j,round((items[j]['end']-items[j]['t'])*24),'original',detail)
orig(5,'树桩上的蓝衣与花簪','一套衣裳叠在岸上，水声从树后传来。')
edit('桃花映进水里',6,82,'water','镜头贴着水面，听见簌簌水声。')
edit('木瓢倾水，发梢滴水',7,73,'art','发梢从木瓢下穿过。画面只取水流、湿发和掌心。',(161,19,174))
edit('她听见了脚步声',8,87,'art','水纹前，灵儿的眼神忽然转向岸上。',(96,45,211),pool=True)
edit('逍遥慌忙背过身',9,68,'turn','收回视线，背向水边。')
edit('只有她能指路',10,59,'art','他一眼瞥见搁在树桩上的衣裳。',(38,38,297))
orig(11,'一时情急，取走蓝衣')
edit('衣裳怎么不见了',12,70,'art','从泉边看向刚才搁衣裳的地方，树桩空了。',(2,47,232))
edit('灵儿警觉地问话',13,74,'art','水面遮住下沿。灵儿只露出脸部，视线朝向来人。',(136,46,213),pool=True)
orig(14,'捧着衣裳，开口求药')
edit('她不肯把仙丹给陌生人',15,77,'art','只取眉眼。她听到仙丹二字，眉心一紧。',(155,30,166),pool=True)
orig(16,'逍遥把衣裳放回树桩')
edit('五丈……不，十丈',17,62,'art','灵儿盯着他，确认他真的在退后。',(220,35,160),pool=True)
edit('不许回头',17,35,'art','切回逍遥，手已离开树桩。他低下头。',(154,0,213),use=16)
orig(18,'逍遥转身，一步步走远')
edit('水声停了，衣裳已被取走',19,66,'art','树桩上已经没有蓝衣。更衣留在画外。',(162,24,242),use=20)
orig(20,'走到远处，等她答话')
edit('没有回应，他沿路折回',21,62,'art','他见四下无人，回到树桩旁。',(16,1,363))
assert plans[-1]['last']==1678,plans[-1]
edit('树桩边落下第一道雷',22,38,'first','第一道电光落在他身旁，他猛地一缩。',mark=[1])
edit('他四下找人',22,40,'art','循声望向水边，没见着人。',(4,4,307),use=3)
edit('反侧退路被截',22,37,'art','第二声逼他转向，闪电劈在石路另一侧。',None,use=0,mark=[2])
edit('追到池边',22,37,'shore','他以为退到水边就能避开，雷跟着转过来。',mark=[3])
edit('急转，接连两响',22,16,'foot','两声之间只有十分之一秒，接在同一个走位里。',mark=[4,5])
edit('第六声，俯身护头',22,41,'duck','他侧身抱头，脚下没站稳。',mark=[6])
edit('最后一道雷落在脚前',23,16,'art','雷落在面前的湿石上，碎石溅起。',None,mark=[7])
edit('他跌坐在地',24,9,'after','逍遥缩到树桩一侧，低头求饶。')
edit('隔着碎石喊饶命',24,53,'art','镜头留在逍遥这边，灵儿还在画外。',(2,48,198))
edit('烟散了，灵儿才现身',24,51,'art','她已穿好蓝白衣裙。视线落向左下方的逍遥。')
end=plans[-1]['last'];added=end-finish
assert all(row['first']<=hits[h-1]<row['last']for row in plans for h in row.get('mark',[]))
def subs():
 lines=[tuple(x)for x in q['subs'] if 34<x[0]<66]
 lines+= [(30.34,32.66,'（心声）糟了，她在沐浴！'),(33.05,35.2,'（心声）可这岛上，我还能问谁？'),(67.45,69.67,'（心声）咦？人呢？'),(71.98,73.1,'（心声）怎么打雷了？')]
 speech=q['subs'][13];lines+=[(speech[0]+(added-42)/24,speech[1]+(added-42)/24,speech[2])]
 return sorted(lines)
def getvideo(p,a,b):
 v=cv2.VideoCapture(str(p));fr=v.get(5);v.set(cv2.CAP_PROP_POS_FRAMES,round(a*fr));L=[]
 for i in range(round((b-a)*fr)):
  ok,x=v.read()
  if not ok:break
  L.append(x)
 v.release();return [L[min(len(L)-1,round(n*fr/60))]for n in range(round((b-a)*60))]
def framecrop(f,x,y,w):
 h=w*9/16
 return cv2.warpAffine(f,np.array([[w/1280,0,x],[0,h/720,y]],np.float64),(1280,720),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
def panel(index):
 s=q['shots'][index];key=s['path'];j=s['box']
 if key not in avatar:avatar[key]=cv2.imdecode(np.fromfile(key,np.uint8),1)
 f=avatar[key];row=j//2;col=j%2
 return f[471*row+4:471*row+461,836*col+7:836*col+819]
def art(z,u):
 idx=z.get('use',z['idx'])
 f=panel(idx);x,y,w=z['area']or (0,0,406)
 v=1-.034*(.5-.5*math.cos(u*math.pi))
 im=framecrop(f,2*x+w*(1-v),2*y+w*(1-v)*.5625,2*w*v)
 return im
def bolt(x,y,index):
 # Procedural, brief electricity over the existing location plates.
 layer=np.zeros((720,1280),'uint8');rng=random.Random(331+index)
 pts=[(x,y)]
 while pts[-1][1]>0:
  px,py=pts[-1];pts.append((int(px+rng.uniform(-46,46)),py-rng.randint(26,57)))
 for j,(p0,p1)in enumerate(zip(pts,pts[1:])):
  cv2.line(layer,p0,p1,255,3,cv2.LINE_AA)
  if j%3==1:
   v=p0;sg=rng.choice([-1,1])
   for k in range(5):
    v1=v[0]+sg*rng.randrange(3,29),v[1]+rng.randrange(-4,31)
    cv2.line(layer,v,v1,143-19*k,1,cv2.LINE_AA);v=v1
 cv2.ellipse(layer,(x,y),(49,8),0,0,360,239,-1)
 for j in range(26):
  dx=rng.randint(-110,110);dy=-rng.randint(4,80)
  cv2.line(layer,(x+dx,y+dy),(x+int(dx*1.12),y+int(dy*1.08)),rng.randrange(85,180),1,cv2.LINE_AA)
 small=cv2.resize(layer,(320,180),interpolation=cv2.INTER_AREA)
 soft=lambda a:cv2.resize(cv2.GaussianBlur(small,(0,0),a),(1280,720))
 light=layer.astype('float32')*1.44+cv2.GaussianBlur(layer,(0,0),3)*1.38+soft(3)*1.84+soft(13)*3.65
 return np.clip(light[:,:,None]*np.array([1.,.69,.82],np.float32),0,255).astype('uint8')
def render():
 water=getvideo(R/q['shots'][9]['path'],5.24,8.05);duck=getvideo(R/q['sound'][7][0],0,2.52)
 origvideo=cv2.VideoCapture(str(R/old['video']))
 pond=[]
 for v in water:
  s=framecrop(v,980,542,297)
  pond.append(s)
 alpha=np.clip((np.arange(720)[:,None,None]-615+np.sin(np.arange(1280)[None,:,None]*.013)*8)/75.,0,1).astype('float32')
 lights={j:bolt(x,y,j) for j,x,y in [(2,949,579),(3,600,567),(4,347,615),(5,906,584),(6,1134,635)]}
 cues=subs();captions(here,[(a-start/24,b-start/24,t)for a,b,t in cues])
 p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-framerate','24','-i','pipe:0','-vf','subtitles=words.ass,format=yuv420p','-an','-c:v','libx264','-preset','veryfast','-crf','14','-threads','5','-g','24','pondcut.mp4'],cwd=here,stdin=subprocess.PIPE)
 examples=[]
 for ix,z in enumerate(plans):
  n=z['last']-z['first'];mode=z['mode'];i=z['idx']
  if mode=='original':origvideo.set(1,round(items[i]['t']*24))
  for j in range(n):
   u=j/max(1,n-1);t=z['first']+j
   if mode=='original':
    v=art(dict(idx=i,area=(28,82,230)if i==11 else None),u)
   elif mode=='water':v=pond[round(u*(len(pond)-1))]
   elif mode=='turn':v=framecrop(water[round(u*(len(water)-1))],210,0,789)
   elif mode=='art':v=art(z,u)
   elif mode=='first':v=duck[round(7+u*62)]
   elif mode=='shore':v=framecrop(water[round(u*50+94)],530-u*100,85,745)
   elif mode=='foot':v=art(dict(area=[31,103,213],idx=0),u)
   elif mode=='duck':v=duck[round(64+u*71)]
   elif mode=='after':v=framecrop(duck[round(90+u*24)],14,365,557)
   if z.get('pool'):
    foreground=cv2.blur(pond[(2*j+ix*7)%len(pond)],(17,17))
    a=np.roll(alpha,int(3*math.sin(u*7)),axis=0)
    a[:5]=0
    v=(v*(1-a)+foreground*a).astype('uint8')
   for h in z.get('mark',[]):
    gap=t-hits[h-1]
    if 0<=gap<9 and h in lights:
     scale=[.96,1.,.72,.41,.48,.31,.16,.08,.04][gap]
     v=cv2.addWeighted(v,1,lights[h],scale,0)
   if j==0:print(ix,z['first'],mode,z['title'],flush=True)
   p.stdin.write(memoryview(v))
  z['sub']=' '.join(t for a,b,t in cues if a<z['last']/24 and b>z['first']/24)

 p.stdin.close();assert p.wait()==0
 origvideo.release()
 cap=cv2.VideoCapture(str(here/'pondcut.mp4'));assert int(cap.get(7))==end-start
 for j,z in enumerate(plans):
  wanted=hits[z['mark'][0]-1]+1 if z.get('mark')else (z['first']+z['last'])//2
  cap.set(1,wanted-start);ok,v=cap.read();assert ok
  jpg=here/f'reed{j}.jpg';cv2.imencode('.jpg',cv2.resize(v,(640,360),interpolation=cv2.INTER_AREA))[1].tofile(str(jpg))
  examples.append((str(j)+' '+z['title'],jpg))
 cap.release();grid('takepool',examples,4,250,140)
 wr(here/'pondplan.json',dict(start=start,end=end,oldstop=finish,hits=hits,added=added,shots=plans,cues=cues,sha=sha(here/'pondcut.mp4')))
if __name__=='__main__':render()
