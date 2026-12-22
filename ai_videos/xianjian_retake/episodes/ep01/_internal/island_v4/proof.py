from white3 import *
from mist import art
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(2)
def mist(name):return art.jobs['mist_'+name][0]
def raw(k):return R/rd(Q/('ep1_s'+k)/'state.json')['path']
def readframe(p):
 return cv2.imdecode(np.fromfile(p,np.uint8),cv2.IMREAD_COLOR)
def fit(f,mag=1,x=.5,y=.5):
 h,w=f.shape[:2];width=min(w,16*h/9)/mag;height=width*9/16
 xx=(w-width)*x;yy=(h-height)*y
 return cv2.warpAffine(f,np.array([[width/1280,0,xx],[0,height/720,yy]],np.float64),(1280,720),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
class Film:
 def __init__(self,dest):
  self.dest=dest;dest.mkdir(exist_ok=True);self.o=dest/'_internal';self.o.mkdir(exist_ok=True);self.n=0;self.shots=[];self.ch=[];self.fx=[];self.words=[];self.tags={}
 @property
 def t(self):return self.n/24
 def chapter(self,key,title):
  self.ch.append(dict(id=key,title=title,t=self.t));self.tags[key]=self.t
 def cue(self,at,length,txt):
  self.words.append((at,at+length,txt))
 def add(self,name,p,duration,start=0,box=None,crop=(1,.5,.5),blend=0,desc=None,weather=False):
  key=self.ch[-1]['id']+'_'+str(len(self.shots)+1);a=self.t;frames=round(duration*24);self.n+=frames
  self.shots.append(dict(shot=key,title=name,chapter=self.ch[-1]['id'],t=a,end=self.t,path=rel(p),start=round(start*24),box=box,crop=crop,blend=blend,detail=desc or name,weather=weather))
 def clip(self,k,a,b,name,crop=(1,.5,.5),blend=0,weather=False,level=-18.5,speech=True):
  at0=self.t
  self.add(name,raw(k),(b-a)/24,a/24,crop=crop,blend=blend,weather=weather)
  self.sound(raw(k),a/24,(b-a)/24,at0,level)
  if speech:
   for z in rd(T/'edit.json')['lines']:
    if z['key']=='ep1_s'+k and a-.6<=z['source_a']*24<b:
     self.cue(at0+z['source_a']-a/24,min(b/24,z['source_b'])-z['source_a'],z['text'])
 def sound(self,p,src,dur,t,level,fade=.043):
  self.fx.append((rel(p),src,dur,t,level,fade))
 def audio(self,music):
  y=np.zeros((self.n*B,2),'f')
  def lay(z,at):
   start=round(at*sr);x=y[start:start+len(z)];x+=z[:len(x)]
  for tid,v,a,b,level,fade in music:lay(edge(score(tid,v,b-a,level),fade),a)
  @lru_cache(3)
  def src(p):return wav(p)
  for p,s,duration,t,level,fade in self.fx:
   chunk=src(p)[round(s*sr):round((s+duration)*sr)].copy()
   if len(chunk)<2500:continue
   if level is not None:chunk*=gain(chunk,level)
   lay(edge(chunk,fade),t)
  sf.write(self.o/'review.wav',y,sr,subtype='FLOAT')
  subprocess.run(['ffmpeg','-y','-v','error','-i','review.wav','-af','loudnorm=I=-17:LRA=11:TP=-1.8,aresample=48000,apad,atrim=end_sample='+str(self.n*B)+',asetpts=N/SR/TB','-c:a','aac','-b:a','192k','review.m4a'],cwd=self.o,check=True)
 def footage(self,z):
  n=round((z['end']-z['t'])*24);path=z['path'];zoom,x,y=z['crop']
  if path.lower().endswith('mp4'):
   if '/ep03_forest_blade/' in path:
    cap=cv2.VideoCapture(path);cap.set(1,z['start'])
    for i in range(n):
     ok,f=cap.read();assert ok;yield f
    cap.release();return
   cap=subprocess.Popen(['ffmpeg','-v','error','-threads','3','-i',path,'-an','-vf','fps=24,trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS'%(z['start'],z['start']+n),'-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
   try:
    for i in range(n):
     data=cap.stdout.read(1280*720*3);assert len(data)==1280*720*3,(path,i,z['start']);f=np.frombuffer(data,np.uint8).reshape(720,1280,3)
     if zoom!=1:f=fit(f,zoom,x,y)
     if z['weather']:
      f=cv2.transform(f,np.array([[.86,.04,.028],[.038,.80,.033],[.022,.059,.727]],np.float32))
      f=cv2.LUT(f,np.clip(np.arange(256)*np.linspace(1.04,.76,256)+2,0,255).astype('uint8'))
     yield f
   finally:cap.stdout.close();cap.wait()
  else:
   f=readframe(path)
   if z['box']!=None:
    h,w=f.shape[:2];i=z['box'];r=i//2;c=i%2;f=f[int(h*(.5*r+.012)):int(h*(.5*r+.487)),int(w*(.5*c+.012)):int(w*(.5*c+.487))]
   for j in range(n):yield fit(f,zoom+.038*(.5-.5*math.cos(math.pi*j/n)),x,y)
 def video(self):
  captions(self.o,sorted(self.words),36)
  p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-framerate','24','-i','pipe:0','-vf',f'subtitles=words.ass,fade=in:0:7,fade=out:{self.n-13}:13,format=yuv420p','-c:v','libx264','-g','48','-threads','6','-crf','16','-preset','veryfast','picture.mp4'],cwd=self.o,stdin=subprocess.PIPE)
  last=None;items=[]
  for z in self.shots:
   duration=z['end']-z['t'];mid=round(duration*12);back=last
   for j,f in enumerate(self.footage(z)):
    if back is not None and j<z['blend']:
     b=(j+1)/(z['blend']+1);f=cv2.addWeighted(back,1-b,f,b,0)
    if j==mid:
     pic=self.o/(z['shot']+'.jpg');cv2.imencode('.jpg',cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA))[1].tofile(str(pic))
    p.stdin.write(memoryview(f));last=f
   parts={k:z[k]for k in ['shot','title','chapter','detail','t','end']}
   txt=' '.join(t for a,b,t in self.words if a<z['end']-.1 and b>z['t']+.1)
   items.append(dict(**parts,note=z['detail'],subtitle=txt,image=rel(pic),badge='%.2f 秒'%duration))
  p.stdin.close();assert p.wait()==0;self.items=items
 def finish(self,music,title,part,tag,details):
  paths={z['path']for z in self.shots}|{z[0]for z in self.fx}
  wr(self.o/'edits.json',dict(sources={p:sha(p)for p in paths},chapters=self.ch,shots=self.shots,music=music,sound=self.fx,subs=sorted(self.words)))
  with ThreadPoolExecutor(2)as pool:
   jobs=[pool.submit(self.audio,music),pool.submit(self.video)]
   for job in jobs:job.result()
  mov=self.dest/('review_'+sha(self.o/'edits.json')[:10]+'.mp4')
  subprocess.run(['ffmpeg','-v','error','-y','-i','picture.mp4','-i','review.m4a','-t',str(self.t),'-c','copy','-movflags','+faststart',mov],cwd=self.o,check=True)
  publish(self.dest,mov,title,part,self.items,self.ch,tag,details,[(t,d)for t,d in [('救婶',r),('剑战白模',w),('迷宫',a),('迷宫实机',m),('初遇',E/'previews/first_meeting_zl75')]if d!=self.dest])
def rescue():
 o=Film(r);c=o.clip
 o.chapter('s23','S23 · 病榻前')
 t=o.t;o.add('大娘躺在床上',raw('23_g1'),(96-25)/24,25/24)
 o.add('听见大夫责问',raw('23_g1'),(149-127)/24,127/24,crop=(1.22,.26,.25))
 o.sound(raw('23_g1'),25/24,93/24,0,-17)
 o.cue(.66,2.75,'你跑哪儿去了？你婶婶病倒了，你知不知道！')
 c('23_g1',153,297,'瞒了很久');c('23_g1',297,432,'求医')
 o.add('大夫摇头',raw('23_g2'),4.83,0,crop=(1.55,.86,.29));o.add('听见噩耗',raw('23_g1'),.72,1.62,crop=(1.31,.4,.4));o.sound(raw('23_g2'),0,5.55,o.t-5.55,-18.5);o.cue(o.t-5.15,4.66,'久病未医，加上操劳过度，恐怕……没指望了。');c('23_g2',134,189,'求求您');c('23_g2',189,334,'开方')
 o.chapter('s24','S24 · 小虎指路')
 c('24_g1',19,96,'小虎叫来大夫',(1.38,.39,.4));c('24_g1',96,301,'厨房里倒下');c('24_g1',301,420,'你真去过吗');c('24_g1',420,528,'岛上的仙女')
 t=o.t;o.add('看向病榻',raw('23_g1'),1.75,1.52,crop=(1.17,.41,.32),blend=4)
 o.add('托小虎照顾',raw('24_g1'),96/24,23.75,crop=(2.16,.92,.349));o.sound(raw('24_g1'),22,5.75,t,-17.5);o.cue(t+1.92,3.86,'我上仙灵岛去。我婶婶，能麻烦你照顾吗？')
 c('24_g1',666,719,'答应')
 o.chapter('s25','S25 · 门外有人')
 c('25_g1',0,191,'只剩一个亲人',blend=3);c('25_g2',7,192,'隔墙偷听')
 o.chapter('s26','S26 · 早有准备')
 c('26_g1',6,121,'树欲静而风不止',blend=4);c('26_g1',121,255,'拼了命也要救');c('26_g1',255,405,'菩萨');c('26_g1',405,634,'阵眼');c('26_g1',634,672,'怎么办')
 o.chapter('s27','S27 · 一锤一药')
 c('27_g1',0,176,'六具石像');c('27_g1',176,226,'他怎么知道');c('27_g1',226,312,'孝心')
 c('27_g2',0,100,'另一颗药');c('27_g2',100,224,'迟疑');c('27_g2',245,288,'先应允',(1.12,.5,.4));c('27_g2',224,245,'再吞药');c('27_g2',288,342,'拿锤')
 o.chapter('s30','S30 · 求船出海')
 t=o.t;o.add('风浪里先听见请求',raw('31_g1'),2.8,.04,crop=(2.12,.09,.06),blend=5,weather=True)
 o.sound(raw('31_g1'),0,2.83,t,-26,.26);o.sound(raw('30_g1'),8.53,2.065,t+.667,-16.8);o.cue(t+.84,1.91,'救人如救火，带我上仙灵岛吧！')
 c('30_g2',0,132,'张四犹豫',(1.25,.54,.37),weather=True);c('30_g2',132,265,'念旧情',(1.18,.6,.15),weather=True);c('30_g2',265,336,'上船',(1.28,.55,.44),weather=True)
 o.chapter('s31','S31 · 风雨靠岸')
 c('31_g1',71,158,'破浪',(1.09,.53,.35),blend=3,weather=True,level=-23)
 t=o.t;o.add('入港 · 环境设计',mist('storm'),4.42,blend=7);o.sound(raw('31_g1'),3.58,4.82,t,-29,.29);o.sound(raw('31_g2'),0,3.66,t+.48,-17);o.cue(t+.88,3.05,'总算靠岸了。逍遥老弟，你可要早去早回啊！')
 t=o.t;o.add('背身道谢，赶进林中',raw('31_g2'),4.21,5.695,weather=True);o.sound(raw('31_g2'),4.24,.87,t+.02,-17);o.cue(t+.31,.78,'谢谢啦！');o.sound(raw('31_g2'),6,3.79,t+.56,-25)
 t=o.t;o.add('雨声变远 · 林间勘景',mist('canopy'),4.46,blend=6,desc='穿过密林，听见脚下有东西逆风而动。')
 o.sound(raw('32_g1'),.05,2.0,t,-33,.3)
 o.chapter('s32','S32 · 林战白模')
 white=rd(w/'preview.json');path=R/white['video'];tt=o.t
 for item in white['items']:
  if item['chapter']=='s33' and o.ch[-1]['id']!='s33':o.chapter('s33','S33 · 风咒与双藤')
  o.add(item['title'],path,item['end']-item['t'],item['t'])
 o.sound(path,0,white['duration'],tt,None)

 o.chapter('s34','S34 · 莲海入口')
 bridge=o.t;o.add('岸边没有路',mist('fork'),5.67,blend=8)
 v=o.tags;music=[(87,'game',0,v['s24']+2,-30,1.45),(87,'A',v['s24']-1,v['s26']+2,-29,1.77),(87,'B',v['s26']-1.1,v['s30']+.3,-28,1.97),(70,'A',v['s30']-.46,tt+.15,-27,1.15),(77,'game',bridge-.4,o.t,-23,1.26)]
 o.finish(music,'救婶 · 穿过海雾','ep03','修订试剪 · 已有实拍风格镜头、两处环境设定与林战白模，结尾停在莲池。',['删除盐铺、送灵芝和街坊问话。码头用逍遥先求船、张四明确应允接上出海。','入门改为病床开场，略去带笑跑入的画面。小虎对话改机位避开空床。登岛用新岸景接逍遥背影。','新增环境图和白模仅供节奏审看，未重拍。'])
if __name__=='__main__':rescue()
