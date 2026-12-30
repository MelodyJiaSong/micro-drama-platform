from common111 import *
sys.path.insert(0,str(I/'guard109'))
from base109 import G,ff,np
game=E/'previews/ep03_spell_game111'
out=E/'previews/ep03_grove_final111'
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
parts=[('hold',979962,1560,1,'s1','风咒 · 原速','看左侧一团深绿的叶子。它突然挺起，朝画右送出一束飞叶，风柱出现在持刀人身前。'),('hold',979962,1560,4,'s1','风咒 · 四分之一速','施法者的根留在原处。飞叶向右，白色风柱竖直展开。正片反向构图，风从右往左。'),('hold',999988,1840,1,'s2','大叶妖倒下 · 原速','先是出手时的人声和刀声。约 0.72 秒处响起高而短的怪叫，大叶妖变暗、褪去。'),('hold',1000348,1200,4,'s2','枯败与消失 · 四分之一速','伤害数字出现时它亮了一下绿，接着变成灰褐色，消失在原地。'),('approach',967562,1840,1,'s3','再听一次 · 另一局','另一局的最后一击。普通攻击后同样响起编号 186 的怪叫。这里没有加音乐。')]
items=[];ch=[];ticks=0;actions=[]
arr=np.zeros((SR*sum(d*s for _,a,d,s,c,name,b in parts)//1000,2),'f')
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','320x200','-r','25','-i','-','-vf','scale=1152:720:flags=neighbor,pad=1280:720:64:0:black','-an','-c:v','libx264','-crf','14','-preset','veryfast','-threads','5','-pix_fmt','yuv420p',str(W/'pal.mp4')]
p=sp.Popen(cmd,stdin=sp.PIPE)
for j,(tag,start,duration,s,c,name,note)in enumerate(parts):
 f=runs[tag];a=ticks/25
 if not ch or ch[-1]['id']!=c:ch.append(dict(id=c,t=a,title={'s1':'原作施法','s2':'大叶妖叫声与退场','s3':'另一场复核'}[c]))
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
assert [x[1]for x in actions[2]['events']]==[5,1,186]
assert [x[1]for x in actions[0]['events']]==[258,101]
assert actions[4]['events'][-1][1]==186

for f in runs.values():f.close()
sf.write(W/'pal.wav',arr,SR,subtype='FLOAT')
ff('-i',W/'pal.mp4','-i',W/'pal.wav','-c:v','copy','-af','alimiter=limit=0.84:level=false','-c:a','aac','-b:a','192k','-movflags','+faststart',W/'source.mp4')
digest=sha(W/'source.mp4');mp=game/('combat_'+digest[:12]+'.mp4');shutil.copy2(W/'source.mp4',mp)
save(files/'replays.json',dict(actions=actions,verification=[read(I/'guard109'/(k+'.json'))for k in runs]))
save(game/'preview.json',dict(version=3,title='仙灵岛 · 风咒起手与大叶妖退场',tagline='98 柔情版 · 原速含游戏音效 · 慢放静音',part='ep03',lang='zh',duration=ticks/25,video=rel(mp),sha256=digest,editVersion=digest[:12],items=items,chapters=ch,navigation=[dict(label='对照改编',href='/episode-preview?path='+rel(out)+'&scene=s33&shot=st3')],notes=[dict(title='对照时留意',items=['原速段从两次实机存档提取画面，按发动时间对齐游戏原生音效。慢放段静音。','实机角色从画右向左进攻。改编承接上一镜，少年从画左往右进攻。'])]))
print(actions);print(ticks/25)

