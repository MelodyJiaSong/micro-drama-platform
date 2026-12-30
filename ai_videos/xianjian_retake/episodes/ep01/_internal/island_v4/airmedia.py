from scout import *
import numpy as np,soundfile as sf,copy,math,datetime
from functools import lru_cache
W=I/'breeze45';P=E/'previews'
f0=rd(W/'ep03_island_full.json');s0=rd(W/'first_meeting_zl75.json')
a0=rd(W/'ep03_forest_blade.json');q0=rd(W/'ep03_spring_game.json')
ash=P/'ep03_leaf_wind';meet=P/'ep03_spring_ly45';whole=P/'ep03_breeze_ly45';lit=P/'ep03_guard_study';game=P/'ep03_spring_game'
U=fold('c34')/'_internal/lockLY45';Z=W/'art'
for f in (ash,meet,whole):(f/'_internal').mkdir(exist_ok=True,parents=True)
files=rd(W/'sounds.json')
sr=48000;B=2000
def run(args,cwd=W):subprocess.run(['ffmpeg','-nostdin','-v','error','-filter_threads','2','-filter_complex_threads','2','-y',*map(str,args)],cwd=cwd,check=True)
def info(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,duration,nb_frames,width,height,sample_rate,avg_frame_rate','-of','json',str(p)]))['streams']
def dur(p,frames):
 t=info(p);assert len(t)==2 and t[0]['codec_name']=='h264'and t[1]['codec_name']=='aac'and t[0]['width']==1280 and t[0]['height']==720 and int(t[0]['nb_frames'])==frames and all(abs(float(a['duration'])-frames/24)<.045 for a in t),t
 return t
def url(f):return '/episode-preview?path='+rel(f)
def publish(dest,mov,items,title,why,headings,notes,nav):
 n=round(items[-1]['end']*24);d=dur(mov,n);h=sha(mov);t=dest/('screen_'+h[:12]+'.mp4')
 if not t.exists():shutil.copy2(mov,t)
 assert sha(t)==h
 last=0;chs=[];seen=set()
 for i in items:
  a,b=round(i['t']*24),round(i['end']*24)
  assert a==last and b>a and Path(i['image']).exists(),i
  last=b
  if i['chapter']not in seen:
   k=i['chapter'];chs.append(dict(id=k,title=headings[k],t=i['t']));seen.add(k)
 z=dict(title=title,part='ep03',version=2,lang='zh',video=rel(t),sha256=h,duration=n/24,tagline=why,chapters=chs,items=items,notes=[dict(title='本版说明',items=notes)],navigation=[dict(label=x,href=url(y)) for x,y in nav],editVersion=h[:12])
 temp=dest/'_internal/ordered.json';wr(temp,z);temp.replace(dest/'preview.json')
 wr(dest/'_internal/probe.json',dict(sha=h,streams=d,items=len(items),frames=last))
 print(dest.name,n,n/24,len(items),h[:10],flush=True)
@lru_cache(9)
def wav(p):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-threads','2','-loglevel','error','-i',str(p),'-ac','2','-ar','48000','-f','f32le','-']),np.float32).reshape(-1,2).copy()
def edge(a,l=.08,r=.13):
 a=a.copy()
 for sl,t in ((a,l),(a[::-1],r)):
  n=min(int(sr*t),len(a)//2)
  if n:sl[:n]*=np.sin(np.linspace(0,np.pi/2,n)[:,None])**2
 return a
def gain(a,vol):
 v=a[:len(a)//2400*2400].reshape(-1,4800);r=10*np.log10(1e-10+np.mean(v*v,1));return 10**(np.clip(vol-np.percentile(r,85),-20,16)/20)
def score(i,k):
 return D/'_internal/music'/('original/%03d.wav'%i if k=='game'else'arrangements/%03d/%s/music.wav'%(i,k))
def captions(name,words):
 head=(I/'reeds/words.ass').read_text('utf-8-sig').split('Dialogue:')[0]
 def ts(t):
  v=int(t*100+.5);return '%d:%02d:%02d.%02d'%(v//360000,v//6000%60,v//100%60,v%100)
 for a,b,t in words:head+=f'Dialogue: 0,{ts(a)},{ts(b)},Main,,0,0,0,,{t}\n'
 (W/(name+'.ass')).write_text(head,'utf-8-sig')
def fc(name,ix,ix2,title,chapter,shot,image,subtitle='',detail=None):
 a=ix/24;b=ix2/24;sn='st%d'%shot
 return dict(title=chapter.upper()+' · '+sn+' · '+title,shot=sn,chapter=chapter,detail=detail or title,note=detail or title,subtitle=subtitle,t=a,end=b,image=rel(image),badge='%.2f 秒'%(b-a))
subs=[(1.12,5.13,'怪了，叶子怎么逆着风走？'),(5.96,8.38,'这、这是什么妖怪？'),(9.79,13.06,'糟了！我连一招剑法都没学过。'),(18.34,21.78,'这风，是它招来的！'),(24.43,27.79,'硬挡不住。得等藤条绷直……'),(29.82,31.45,'砍这里！')]
def fight():
 plan=rd(W/'plan.json');items=[];seen={};journal=[]
 for k,q in plan.items():
  frame0=round(q['offset']*24);blend=W/k/'island.blend';seen[k]=dict(blend=rel(blend),digest=sha(blend),footage=sha(W/(k+'.mp4')),source=rel(W/(k+'.mp4')))
  for j,(t,e,label)in enumerate(zip(q['times'],q['times'][1:]+[q['frames']/24],q['shots']),1):
   a,b=round(24*t)+frame0,round(e*24)+frame0
   ix={'扑面格挡':219,'迎扑斜劈':320,'举刀失守':558,'架开藤尖':676,'近身削断':761,'反斩落地':836}.get(label,(a+b)//2)
   snap=ash/'_internal'/('%s_%02d.jpg'%(k,j));shutil.copy2(W/k/'frames'/('s%04d.jpg'%(ix-frame0)),snap)
   cue=' '.join('（心声）'+txt for t0,t1,txt in subs if t0<b/24 and t1>a/24)
   items.append(fc(k,a,b,label,'s%d'%q['n'],j,snap,cue))
 captions('fight',[(t,e,'（心声）'+c) for t,e,c in subs])
 stream=np.zeros((930*B,2),'f')
 def lay(path,t,dest,length,db,fade=.09,end=.16):
  if path in files:path=files[path]
  a=wav(path)[round(t*sr):round((t+length)*sr)]
  if len(a)<.06*sr:raise RuntimeError((path,t,length))
  ix=round(dest*sr);y=stream[ix:ix+len(a)]
  y+=edge(a,fade,end)[:len(y)]*gain(a,db)
  journal.append([rel(path),t,dest,len(y)/sr,db])
 lay(score(70,'A'),3,0,9.26,-23.8,.34,.97)
 lay(score(37,'game'),.5,7.73,9.12,-22.2,1.3,1.26)
 lay(score(37,'B'),4.4,15.11,21.88,-21.7,1.25,1.39)
 lay(score(77,'game'),2.35,35.25,3.5,-24.1,.93,.63)
 for k,t,u,d,g in [
 ('32_g1',4.4,.12,2.16,-31),('32_g1',6.58,3.23,.75,-24),('32_g1',8.62,5.7,.48,-22),('32_g1',9.12,7.49,.81,-22),('32_g1',10.39,9,1.1,-15.0),('33_g2',2.39,12.98,1.07,-15),('33_g1',2.4,14.34,1.55,-26),('33_g1',5.8,16.04,.96,-20),('33_g1',6.46,17.31,1.39,-19),('31_g1',.36,17.88,3.15,-25),('31_g1',3.12,21.25,1.82,-16),('33_g1',8,22.95,1.95,-16.6),('33_g1',10.05,24.99,1.67,-23),('33_g1',7.97,27.47,1.2,-17.2),('32_g1',10.37,28.15,.53,-15),('33_g2',.23,28.83,.7,-20),('33_g1',8.08,31.47,.74,-15),('33_g2',2.68,31.72,.76,-16),('33_g1',7.98,32.65,.74,-20),('33_g2',2.38,34.46,1.01,-15),('33_g2',11.93,35.51,3.1,-27)]:
  lay(k,t,u,d,g,.024,.11)
 voiced=(W/'performance/cuts.json').exists()
 if voiced:
  for (a,b,t),(p,u,l)in zip(subs,rd(W/'performance/cuts.json'),strict=True):
   assert l<=b-a+.2
   at=round(sr*a);v=stream[at-9500:at+round(l*sr)+9900];v*=1-edge(np.ones_like(v),.19,.19)*.56
   lay(p,u,a,l,-14,.016,.05)
 sf.write(W/'fight_mix.wav',stream,sr,subtype='FLOAT')
 run(['-i','ep1_s32_g1.mp4','-i','ep1_s33_g1.mp4','-i','fight_mix.wav','-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0,subtitles=fight.ass[v]','-map','[v]','-map','2:a','-af','loudnorm=I=-17.5:LRA=10:TP=-1.9,aresample=48000,apad,atrim=end_sample=1860000,asetpts=N/SR/TB','-c:v','libx264','-threads','5','-crf','15','-preset','veryfast','-g','24','-c:a','aac','-b:a','224k','-movflags','+faststart','wind.mp4'])
 wr(ash/'_internal/sources.json',dict(inputs=seen,frames=930,subs=subs,voiced=voiced,events=journal))
 publish(ash,W/'wind.mp4',items,'林战 · 逆风与双藤','38.75 秒动作白模 · 六句心声。小妖突然扑面，大妖卷起落叶，旋风成形后才逼近。',{'s32':'S32 · 逆风的叶子','s33':'S33 · 卷叶成风，格挡断藤'},['普通招架与近身挥砍。风咒从叶妖一侧发出，卷叶、风柱、移向逍遥、碰撞后散去。','已加入六句独白。'if voiced else '心声按正常说话速度留足时间，目前以字幕呈现。配乐与打击声已混入。'],[('实机素材 · 格挡和风咒',lit),('整集预览',whole),('上一版白模',P/'ep03_forest_blade')])
if __name__=='__main__':fight()
