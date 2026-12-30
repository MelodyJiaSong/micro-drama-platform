from base109 import *
from audio109 import stock,put,ix,SR
import soundfile as sf
pal=R/'Pal98/_capture';sys.path.insert(0,str(pal))
from frames import Frames
from PIL import Image, ImageDraw
os.chdir(R)
game.mkdir(exist_ok=True)
files=game/'_internal';files.mkdir(exist_ok=True)
# Recordings from two engine runs, with existing sounds restored by event clock.
runs={k:Frames(G/k)for k in ('approach','hold')}
parts=[('hold',917724,1480,1,'s1','横刀挡扑','按防御后第一只小妖扑过来。听刀响，看重心。'),('hold',979968,1880,1,'s1','大叶妖施法','本次实机使用风咒 312，施法音效 101。正面硬挡是本剧改编。'),('approach',957492,1280,1,'s2','普通攻击','普通攻击声 37，紧接兵器声 1。'),('approach',962208,1320,1,'s2','暴击 · 原速','第一遍实机。奋力跃起，落刀后弹回站位。叫声 5、兵器声 1、受击声 186。'),('hold',999848,1320,1,'s2','暴击 · 复战原速','第二遍实机。先守再攻，这回暴击对着仍在场的大叶妖。'),('hold',999848,1280,4,'s3','暴击 · 四分之一速','第 2 次暴击逐帧慢放。原作使用同一组攻击姿势，暴击的喊声和伤害有区别。剧里放大蓄力与跳劈，落地留在原处。')]
items=[];ch=[];ticks=0;actions=[]
arr=np.zeros((SR*sum(d*s for _,a,d,s,c,name,b in parts)//1000,2),'f')
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','320x200','-r','25','-i','-','-vf','scale=1152:720:flags=neighbor,pad=1280:720:64:0:black','-an','-c:v','libx264','-crf','14','-preset','veryfast','-threads','5','-pix_fmt','yuv420p',str(W/'pal.mp4')]
p=sp.Popen(cmd,stdin=sp.PIPE)
for j,(tag,start,duration,s,c,name,note)in enumerate(parts):
 f=runs[tag];a=ticks/25
 if not ch or ch[-1]['id']!=c:ch.append(dict(id=c,t=a,title={'s1':'格挡和风咒','s2':'普攻与暴击','s3':'离地到落刀'}[c]))
 seen=[]
 for r in f.logs:
  if r.k!='sfx' or not start<=r.t<start+duration:continue
  seen.append([r.t,r.a])
  if s==1:put(arr,stock(r.a),a+(r.t-start)*.001,-24)
 for i in range(duration*s//40):
  im=f.still(f.at(start+40*i//s))
  if i==round(duration*s/40*.4):
   namepic=files/('run%d.png'%j);im.save(namepic)
  p.stdin.write(im.tobytes());ticks+=1
 items.append(dict(t=a,end=ticks/25,title=name,note=note,detail=note,shot='st%d'%(1+sum(m['chapter']==c for m in items)),chapter=c,badge='原速 · 实机音效'if s==1 else '慢放 · 静音',image=rel(namepic)))
 actions.append(dict(run=tag,ms=start,msLength=duration,slow=s,events=seen))
p.stdin.close();assert not p.wait()
for f in runs.values():f.close()
sf.write(W/'pal.wav',arr,SR,subtype='FLOAT')
ff('-i',W/'pal.mp4','-i',W/'pal.wav','-c:v','copy','-af','alimiter=limit=0.84:level=false','-c:a','aac','-b:a','192k','-movflags','+faststart',W/'source.mp4')
digest=sha(W/'source.mp4');mp=game/('combat_'+digest[:12]+'.mp4');shutil.copy2(W/'source.mp4',mp)
save(files/'replays.json',dict(actions=actions,verification=[rd(W/(k+'.json'))for k in runs]))
save(game/'preview.json',dict(version=3,title='仙灵岛 · 横刀格挡与奋力暴击',tagline='98 柔情版 · 两次实机 · 末段慢放',part='ep03',lang='zh',duration=ticks/25,video=rel(mp),sha256=digest,editVersion=digest[:12],items=items,chapters=ch,navigation=[dict(label='对照改编',href='/episode-preview?path='+rel(out)+'&scene=s33&shot=st4')],notes=[dict(title='对照时留意',items=['原速按本次游戏事件时间回放音效，末段静音。','实机角色从画右向左进攻。改编承接上一镜，少年从画左往右进攻。'])]))
print(actions);print(ticks/25)

