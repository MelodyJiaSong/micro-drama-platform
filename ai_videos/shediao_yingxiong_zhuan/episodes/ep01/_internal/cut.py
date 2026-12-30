import json,os,sys,subprocess as sp,math,time,re,random
from pathlib import Path
I=Path(__file__).resolve().parent;os.chdir(I);E=I.parent
def get(p):return json.loads(Path(p).read_text('utf8'))
tl=get('timeline.json');T=sum(r['duration'] for r in tl);assert T==318
V=E/'previews';out=lambda m:V/(m+'_v1')/(m+'.mp4')
for m in ['board','film','python']:out(m).parent.mkdir(exist_ok=True,parents=True)
def label(r):return r['scene'].upper()+' · '+r['id']
def ass_time(t):
 v=round(100*t);return f'0:{v//6000:02}:{(v//100)%60:02}.{v%100:02}'
def captions(mode):
 txt='''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Speak,Microsoft YaHei,64,&H00FAFDFF,&H00FFFFFF,&H0020160D,&H70120E0D,-1,0,0,0,100,100,0,0,1,3,2,2,40,40,44,1
Style: Name,Microsoft YaHei,30,&H00AFD8FF,&H00FFFFFF,&H001C1410,&H70120E0D,-1,0,0,0,100,100,2,0,1,2,1,2,40,40,121,1
Style: Scene,Microsoft YaHei,30,&H00DEEEFF,&H00FFFFFF,&H0020160D,&H80120E0D,0,0,0,0,100,100,1,0,1,2,1,7,53,40,39,1
Style: Book,KaiTi,98,&H00EDFAFF,&H00FFFFFF,&H00150F0E,&H66120E0D,0,0,0,0,100,100,7,0,1,2,3,2,40,40,83,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 def add(a,b,k,s):
  nonlocal txt
  txt+=f'Dialogue: 0,{ass_time(a)},{ass_time(b)},{k},,0,0,0,,{s}\n'
 if mode!='board':add(.18,4.78,'Book',r'{\fad(550,500)}射雕英雄传{\fs43}\N第一回　风雪惊变')
 for r in tl:
  a=r['start'];b=a+r['duration']
  if mode!='board' and r['id']=='st1':add(a,min(b,a+3.6),'Scene',r'{\fad(220,380)}'+r['location']+'   /   '+r['time'])
  if not r['text']:
   if mode!='board' and r['n']!=1:add(a+.13,b-.12,'Name',r'{\fad(180,260)}'+{5:'酒店门口坐着的，是掌柜曲三。',9:'桌上的话，他都听见了。',12:'铁八卦脱手，最后一个追兵倒下。',20:'杨家枪　·　毒龙出洞',24:'来箭被道人反手掷回。',29:'雪地里，血迹通向松林。',31:'她拆下门板，把人拖回家。',33:'天亮时，柴房里只剩一只空碗。',39:'双手被缚，他还有双腿。',46:'黑马追到身侧，一根长索套住了惊马。',54:'惜弱想让他另开一间房，却开不了口。'}[r['n']])
   continue
  add(a+.08,b-.1,'Name',('画外　' if r['n']==56 else '')+r['speaker'])
  seq=re.findall(r'[^，。？！……、]+[，。？！……、]*',r['text']);parts=[]
  for word in seq:
   if parts and parts[-1][-1] not in '。？！' and len(parts[-1]+word)<=14 and (len(parts[-1])<6 or len(word)<6):parts[-1]+=word
   else:parts.append(word)
  w=sum(max(5,len(v)) for v in parts);t=a+.1
  for word in parts:
   t2=t+max(5,len(word))*(b-a-.2)/w;assert len(word)<=18,word
   add(t,t2,'Speak',word.rstrip('，'));t=t2
 Path(mode+'.ass').write_text(txt,'utf-8-sig')
def board():
 from PIL import Image, ImageDraw, ImageFont
 import textwrap
 def font(f,s):return ImageFont.truetype('C:/Windows/Fonts/'+f,s)
 body='msyh.ttc';kai='simkai.ttf'
 root=I/'boards';root.mkdir(exist_ok=True)
 for r in tl:
  im=Image.new('RGB',(1280,720),'#101f25');dr=ImageDraw.Draw(im)
  def word(x,y,t,s=24,col='#ecdfbd',f=body):dr.text((x,y),t,font=font(f,s),fill=col)
  src=I/'sets'/r['place']/'sample'/('%03d.jpg'%r['n'])
  with Image.open(src) as still:im.paste(still,(42,91))
  dr.rectangle((42,31,86,71),fill='#99402d');word(48,33,'%02d'%r['n'],25,'#ffffff')
  word(105,34,label(r),24);word(332,31,'风雪惊变    /    '+r['location'],31,'#f3ead8',kai)
  word(849,28,r['title'],39,'#ffc980',kai);dr.line((851,85,1231,85),fill='#ae8756',width=2)
  word(852,100,r['time'],22,'#a2bcbc');word(852,156,'调度',20,'#d7a66a')
  for j,chunk in enumerate(textwrap.wrap(r['action'],13)):word(852,196+43*j,chunk,27,'#edf1e7')
  word(852,388,'声音设计  /  待配',20,'#d7a66a');word(852,430,r['fx'] or ('对白' if r['text'] else '停顿'),23,'#eae6dd')
  word(852,490,str(r['lens'])+' mm     /     '+str(r['duration'])+' 秒     /     L'+str(r['line']),22,'#a2bcbc')
  dr.line((42,549,1233,549),fill='#365059',width=2)
  im.save(root/('%03d.png'%r['n']))
def stream(mode,r):
 if mode=='board':
  x=Path('boards/%03d.png'%r['n']).read_bytes()
  for f in range(24*r['duration']):yield x
  return
 root=I/'sets'/r['place']
 cut=next(c for c in get(root/'scene.json')['cuts'] if c['key']==r['key'])
 assert cut['end']-cut['start']+1==r['duration']*24
 if mode=='film':
  import numpy as np,cv2
  cv2.setNumThreads(1)
  loc=r['place'];snow=loc in ['snow','pine'];lamp=loc in ['raid','shed','home','inn','last']
  night=loc in ['grove','road','raid'];C=[1.24,1.04,.83] if night else [.91,1.08,1.23] if lamp else [1.32,1.22,1.12] if snow else [1,1.12,1.22]
  L=np.clip((np.arange(256)[:,None]/255.)**.88*np.asarray(C)*246+[7,4,1],0,255).astype('uint8')[None,:,:]
 for f in range(cut['start'],cut['end']+1):
  fn=root/mode/('%04d.jpg'%f)
  for _ in range(600):
   if fn.exists() and fn.stat().st_size>1000 and fn.read_bytes().endswith(b'\xff\xd9'):break
   time.sleep(1)
  if mode=='white':yield fn.read_bytes();continue
  img=cv2.LUT(cv2.imdecode(np.frombuffer(fn.read_bytes(),np.uint8),1),L)
  if snow or loc=='raid':
   fire=not snow
   for j in range(210 if snow else 51):
    x=int((j*191.08-2.1*f+13*math.sin(f/25+j))%1280);y=int((j*321.43+(-3 if fire else 3+j%5*.42)*f)%720)
    cv2.line(img,(x,y),(x+1,y+(-3 if fire else 2)),(46,141,248) if fire else (225,229,227),1+j%2,cv2.LINE_AA)
  yield img.tobytes()
def movie(m):
 cmd=['ffmpeg','-nostdin','-loglevel','error','-y']
 if m=='board':board()
 if m!='white':captions(m)
 if m=='python':cmd+=['-i','ink.mp4']
 elif m=='film':cmd+=['-f','rawvideo','-s','1280x720','-pix_fmt','bgr24','-r','24','-i','pipe:0']
 else:cmd+=['-f','image2pipe','-framerate','24','-vcodec','png' if m=='board' else 'mjpeg','-i','pipe:0']
 if m=='white':cmd+=['-an','-bf','0','-force_key_frames',','.join(str(r['start']) for r in tl)]
 else:cmd+=['-i','music.m4a','-map','0:v','-map','1:a','-c:a','copy','-vf',('vignette=PI/6,' if m=='film' else '')+'ass='+m+'.ass,fade=in:d=0.45,fade=out:st=317:d=1']
 cmd+=['-c:v','libx264','-threads','8','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(out(m) if m!='white' else out('film').with_name('white.mp4'))]
 if m=='python':sp.run(cmd,check=True);return
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 for r in tl:
  print(m,r['n'],flush=True)
  for x in stream(m,r):proc.stdin.write(x)
 proc.stdin.close();assert proc.wait()==0
 if m=='white':
  Path('clips').mkdir(exist_ok=True)
  sp.run(['ffmpeg','-loglevel','error','-y','-i',str(out('film').with_name('white.mp4')),'-c','copy','-f','segment','-segment_times',','.join(str(r['start']) for r in tl[1:]),'-reset_timestamps','1','-segment_start_number','1','clips/%03d.mp4'],check=True)
if __name__=='__main__':
 for m in sys.argv[1:]:movie(m)