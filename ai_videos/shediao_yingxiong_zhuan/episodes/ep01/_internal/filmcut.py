"""第一集 v2 剪辑。原稿、镜头源和临时背景声只读。成片取当前经过复核的逐镜选片。"""
from pathlib import Path
import os,sys,json,hashlib,subprocess as sp,math,re,shutil
from PIL import Image
I=Path(__file__).resolve().parent;os.chdir(I);E=I.parent;R=I.parents[4];V=I/'v2';P=E/'previews';snd=E/'cue/_internal'
def get(p):return json.loads(Path(p).read_text('utf8'))
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(R).as_posix()
def fp(k):return P/(k+'_v2')/(k+'.mp4')
def ff(*argv):sp.run(['ffmpeg','-y','-nostdin','-loglevel','error',*map(str,argv)],check=True)
def length(p):return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
TL=get('timeline.json')
# 一秒 24 格，镜头时长以意群、发力及停顿分别确定。
frames=[82,195,96,77,49,134,153,60,34,
 65,44,32,60,129,126,125,94,83,40,25,98,55,125,34,102,73,111,121,
 77,64,42,69,54,68,36,55,70,44,20,32,116,109,108,28,45,58,
 73,69,101,83,99,96,58,51,69,137]
assert len(frames)==len(TL)
def timing():
 total=0
 for r,count in zip(TL,frames):
  n=r['n'];d=snd/'v2'/f'{n}.json'
  if d.exists() and get(d).get('downloaded'):
   a=R/get(d)['downloaded'];count=max(count,math.ceil(length(a)*24)+10);r['voice']=rel(a)
  r.update(oldStart=r['start'],oldDuration=r['duration'],frame=total,frames=count,start=total/24,duration=count/24)
  total+=count
 return total
F=timing();T=F/24
selected=set(get(V/'chosen.json')) if (V/'chosen.json').exists()else set()
def src(n):
 folder=V/f'{n:03}'
 if n in [11,12] and (V/'moon-approved.json').exists() and n in get(V/'moon-approved.json'):return folder/'still_3.png'
 return folder/('pickup.png' if n==31 else 'still_2.png' if n in selected else 'still.png')
def stamp(t):
 a=round(t*100);return f'{a//360000}:{a//6000%60:02}:{a//100%60:02}.{a%100:02}'
def titles():
 header=(I/'board.ass').read_text('utf-8-sig').split('Dialogue:')[0]
 header=header.replace('Microsoft YaHei,64','Microsoft YaHei,46').replace('0,1,3,2,2,40,40,44','0,1,2,1,2,40,40,45').replace('Microsoft YaHei,30','Microsoft YaHei,23').replace('2,40,40,121','2,40,40,105')
 def caption(a,b,k,msg):return f'Dialogue: 0,{stamp(a)},{stamp(b)},{k},,0,0,0,,{msg}\n'
 out=header+caption(.07,3.31,'Book',r'{\fad(420,400)\fs80}射雕英雄传{\fs33}\N第一回　风雪惊变')
 cues=[]
 for r in TL:
  a,b=r['start'],r['start']+r['duration'];n=r['n']
  if n in [5,10,17,34,47,51,54]:
   title={5:'曲三酒店',10:'三更　·　村西七里',17:'入冬　·　牛家村',34:'数月后　·　牛家村',47:'次日',51:'长安镇',54:'嘉兴　·　秀水客栈'}[n]
   out+=caption(a+.03,min(a+2.25,b-.04),'Scene',r'{\fad(150,240)}'+title)
  if not r['text']:continue
  phrase=re.findall(r'[^，。？！…]+[，。？！…]*',r['text']);parts=[]
  for v in phrase:
   if parts and len(parts[-1]+v)<=16 and (parts[-1][-1] not in '？！' or len(parts[-1])<=5):parts[-1]+=v
   else:parts.append(v)
  custom={14:['皇宫里拿来的','皇帝搜刮百姓','我拿他两件东西，算什么贼？'],16:['有一个人','琴棋书画，武功阵法','样样都精。可惜……'],17:['道长！雪下得紧','进屋喝杯酒，暖暖身子！'],23:['贫道丘处机','错把二位当成了鹰犬','且慢……有马蹄声'],27:['郭家的孩子，叫郭靖','杨家的，叫杨康'],43:['大哥没了','我得把他那点骨血给他留下'],49:['小人姓颜，名烈','那天路过，恰好遇上娘子'],52:['南边到处在拿你','眼下，只有往北走']}
  parts=custom.get(n,parts)
  t=a+.055;factor=(b-a-.12)/sum(max(5,len(x)) for x in parts)
  for x in parts:
   end=t+max(len(x),5)*factor;msg=x.rstrip('，。')
   out+=caption(t,end,'Speak',msg);cues.append(dict(t=t,end=end,text=msg,who=r['speaker']));t=end
  if not r.get('voice'):out+=caption(a+.055,b-.065,'Name',r['speaker']+(' · 画外'if n==56 else ''))
 (V/'titles.ass').write_text(out,'utf-8-sig');dump(V/'subtitles.json',cues)
def audio():
 score=snd/'score';q=next(score.glob('*.wav'))
 brisk=next((score/'chase').glob('*.wav'),None);fare=next((score/'farewell').glob('*.wav'),None)
 # 固定剪点：说书、夜林、雪客、打斗、取名、围村、分离与客栈。
 sources=[(1,q,0,-3),(10,brisk or q,12 if brisk else 91,-2),(17,q,59,-4),(20,brisk or q,48 if brisk else 152,-1),(26,q,122,-4),(34,brisk or q,1 if brisk else 195,0),(41,fare or q,10 if fare else 223,-2),(51,fare or q,70 if fare else 269,-4)]
 tracks=[];args=[];chain=[];mix=[];i=0
 for idx,(n,p,off,db) in enumerate(sources):
  a=TL[n-1]['start'];b=TL[sources[idx+1][0]-1]['start']if idx+1<len(sources)else T
  x=.36 if idx else 0;y=.36 if idx+1<len(sources)else 0;dur=b-a+x+y
  off=min(off,max(0,length(p)-dur-.2))
  args+=['-ss',off,'-t',dur,'-i',p];fade=1.8 if b==T else .72
  chain.append(f'[{i}:a]aresample=48000,asetpts=PTS-STARTPTS,volume={db-8}dB,afade=t=in:d={.72 if idx else .36},afade=t=out:st={dur-fade}:d={fade},adelay={round((a-x)*1000)}:all=1[a{i}]')
  tracks.append([n,rel(p),off,dur,a-x]);mix.append(f'[a{i}]');i+=1
 for r in TL:
  if 'voice' not in r:continue
  args+=['-i',R/r['voice']];chain.append(f'[{i}:a]loudnorm=I=-16:LRA=9:TP=-2,aresample=48000,adelay={round((r["start"]+.12)*1000)}:all=1[a{i}]');mix.append(f'[a{i}]');i+=1
 chain.append(''.join(mix)+f'amix=inputs={i}:normalize=0,apad,atrim=0:{T},loudnorm=I=-19:LRA=11:TP=-2,aresample=48000[m]')
 ff(*args,'-filter_complex',';'.join(chain),'-map','[m]','-ac',2,'-c:a','aac','-b:a','256k',V/'monitor.m4a')
 dump(V/'music-edit.json',tracks)
def prep():
 print(F,T);dump(V/'cut.json',TL);titles();audio()
def img(q,w,h):
 import cv2,numpy as np
 x=cv2.imdecode(np.fromfile(str(q),dtype=np.uint8),1);assert x is not None,q
 return cv2.resize(x,(w,h),interpolation=cv2.INTER_LANCZOS4) if x.shape[1]!=w or x.shape[0]!=h else x
def encode(mode):
 import cv2
 cv2.setNumThreads(1)
 dry=mode=='white';model=mode in ['white','blocking']
 w,h=(1280,720) if model else (1920,1080)
 dest=fp('cine').with_name('white.mp4') if dry else fp(mode);dest.parent.mkdir(parents=True,exist_ok=True)
 cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','bgr24','-r','24','-i','pipe:0']
 if dry:cmd+=['-an','-bf','0','-force_key_frames',','.join(str(r['start'])for r in TL)]
 else:cmd+=['-i','v2/monitor.m4a','-map','0:v','-map','1:a','-t',str(T),'-c:a','copy','-vf',f"ass=v2/titles.ass,fade=in:d=0.34,fade=out:st={T-1}:d=1"]
 cmd+=['-c:v','libx264','-threads','8','-pix_fmt','yuv420p','-crf','15'if mode=='board'else '17','-preset','veryfast','-movflags','+faststart',str(dest)]
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 inp=cv2.VideoCapture(str(P/'film_v1'/('white.mp4' if dry else 'film.mp4')))if dry else None
 for r in TL:
  n=r['n'];L=r['frames'];print(mode,n,flush=True)
  if model:
   # 先判断动作性质。发力镜在接触帧前后各留足上下文，其他段落保留动作首尾。
   moves=set(r['moves'].values());action=bool(moves&{'slash','swing','throw','thrust','return','kick','halberd','slam','fall','order','break'})
   K=r['oldDuration']*24
   for j in range(L):
    u=j/max(1,L-1)
    if action and L>48:
     peak=.54;size=min(.46,13/L);v=(u-(peak-size/2))/size
     if v<0:u=u/(peak-size/2)*.355
     elif v>1:u=.68+.32*(u-peak-size/2)/(1-peak-size/2)
     else:u=.355+.325*v
    if dry:
     idx=r['oldStart']*24+round(u*(K-1))
     if int(inp.get(cv2.CAP_PROP_POS_FRAMES))>idx:inp.set(cv2.CAP_PROP_POS_FRAMES,idx)
     while int(inp.get(cv2.CAP_PROP_POS_FRAMES))<idx:assert inp.grab()
     ok,x=inp.read();assert ok
    else:
     pl=I/'sets'/r['place']
     if not j:c=next(c for c in get(pl/'scene.json')['cuts']if c['n']==n)
     x=img(pl/'film'/('%04d.jpg'%(c['start']+round(u*(K-1)))),w,h)
    proc.stdin.write(x.tobytes())
   continue
  source=src(n);assert source.exists(),source
  raw=img(source,w,h);frame=raw.tobytes()
  if mode=='cine':
   from particles import Weather
   fx=Weather(r,raw)
  inserts={8:(9,22),12:(8,18),27:(39,44),33:(20,32),37:(27,26)}
  for j in range(L):
   if mode=='cine' and n in inserts and inserts[n][0]<=j<sum(inserts[n]):
    q=V/'inserts'/str(n)/('%04d.png'%(j-inserts[n][0]+1));proc.stdin.write(img(q,w,h).tobytes())
   else:proc.stdin.write(fx.apply(j) if mode=="cine" else frame)
 if inp:inp.release()
 proc.stdin.close();assert proc.wait()==0
 if dry:
  folder=V/'clips';folder.mkdir(exist_ok=True)
  ff('-i',dest,'-c','copy','-f','segment','-segment_frames',','.join(str(r['frame'])for r in TL[1:]),'-reset_timestamps','1','-segment_start_number','1',folder/'%03d.mp4')
def pair():
 for k in ['cine','blocking']:
  master=fp(k);w=master.with_name('pair.mp4');white=fp('cine').with_name('white.mp4')
  if not master.exists():continue
  h=1080 if k=='cine' else 720
  ff('-i',master,'-i',white,'-filter_complex',f'[1:v]scale=-2:{h}:flags=lanczos[gray];[0:v][gray]hstack=inputs=2[o]','-map','[o]','-map','0:a','-c:v','libx264','-threads','10','-preset','veryfast','-crf',17,'-c:a','copy','-pix_fmt','yuv420p','-movflags','+faststart',w)
if __name__=='__main__':
 for key in sys.argv[1:]:
  if key=='prep':prep()
  elif key=='pair':pair()
  else:encode(key)