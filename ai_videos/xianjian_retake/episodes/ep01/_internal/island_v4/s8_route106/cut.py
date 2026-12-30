from pathlib import Path
import subprocess as sp,hashlib,json,numpy as np
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];q=d/'previews/ep03_s8_route106';q.mkdir(exist_ok=True)
g=d.parents[1]/'0_research/game_capture/_internal'
src=[g/f'G0{j}/r01/route.mp4' for j in [38,39]]
def ff(*args):return sp.check_output(['ffmpeg','-v','error','-nostdin','-y',*map(str,args)])
def pcm(p):return np.frombuffer(ff('-i',p,'-vn','-ar',48000,'-ac',2,'-f','f32le','-'),np.float32).reshape(-1,2)
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf8')
cuts=[
(0,5.36,4.4,'走上石桥','洞天入口','沿水上石柱走向有栏杆的石桥，在刻石旁停步。'),
(5.36,9.52,7.2,'辨读仙灵洞天','入口刻石','逍遥低头辨认桥边的四个字。'),
(9.80,11.96,11.4,'进入桃林','花径入口','越过桥头，踏上桃林石岸。'),
(11.96,14.88,13.4,'摘一枚水果','桃树下','在第一棵果树下停下，摘一枚水果。'),
(20.62,25.88,24.6,'摘一枚鼠儿果','池边果树','绕过池角，在临水的果树下摘一枚鼠儿果。'),
(27.54,33.68,32.2,'采止血草','北侧水岸','沿着池边的石岸寻找药草，采下止血草。'),
(56.2,60.88,60.1,'绕向石桥','桃林岔路','穿出林间岔路，向另一座桥靠近。'),
(60.88,63.44,63.1,'走近双石像','双像桥口','两尊石像守在桥口，逍遥独自向前试走。'),
(63.44,67.26,65,'被挡回桥外','双像桥口','一股力量把逍遥挡回来，他没能过桥。'),
(67.26,73.28,72.5,'疑惑，折返','桥外石径','回望两尊石像，转身沿岸折回。'),
(88.26,89.16,88.72,'循声寻路','林间水畔','沿池边寻找水声来处。本镜的水声为改编提示，尚未加音效。'),
(1.52,2.56,2.46,'发现蓝衫','湖畔树桩','树桩上的蓝衫进入视野。停在这里，下一场再揭示主人。')]
ass=(w.parent/'cave140/38.ass').read_text('utf-8-sig').split('[Events]')[0].replace('1440','1280').replace('810','900')+'[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n'
def ts(t):return f'0:00:{t//100:02d}.{t%100:02d}'
def line(x,y,sz,c,txt):
 global ass
 ass+=f'Dialogue: 0,{ts(t)},{ts(end)},Base,,0,0,0,,{{\\an4\\pos({x},{y})\\fs{sz}\\c&H{c}&}}{txt}\n'
t=0;items=[];filters=[];hits=[]
for j,(lo,hi,thumb,title,place,desc) in enumerate(cuts,1):
 s=int(j==12);end=t+round((hi-lo)*100)
 if j==11:end+=152
 if j==12:end+=178
 if j in (4,5,6):
  hit=[12.14,23.26,30.87][j-4];hits.append((hit,t/100+hit-lo))
 f=w/f'st{j}.png';ff('-ss',thumb,'-i',src[s],'-frames:v',1,f)
 items.append(dict(chapter='s8',key=f's8_st{j}',shot=f'st{j}',t=t/100,end=end/100,title=title,detail=desc,note=place,image=f.as_posix(),referenceUse='preview-only',badge='实机路线 · '+place,subtitle='仙灵洞天？' if j==2 else ''))
 line(38,848,28,'93C3EB',f'EP03   /   S8   /   ST{j:02d}');line(365,848,38,'EFF5FA',title);line(981,848,28,'B4CEC4',place);line(1150,848,23,'93C3EB',f'{j:02d} / 12')
 tail='[left];[1:v]trim=start_frame=0:end_frame=76,setpts=PTS-STARTPTS[right];[left][right]concat=n=2:v=1:a=0' if j==11 else ',tpad=stop_mode=clone:stop=89' if j==12 else ''
 filters.append(f'[{s}:v]trim=start_frame={round(lo*50)}:end_frame={round(hi*50)},setpts=PTS-STARTPTS{tail}[v{j}]')
 t=end
(w/'labels.ass').write_text(ass,'utf8')
raw=pcm(src[0]);bg=pcm(src[0].parent/'bgm.mp3')
mix=np.zeros((t*480,2),np.float32);mix[:448320]=raw[:448320]
mix[430080:448320]*=np.linspace(1,0,18240)[:,None]
i=round(9.28*48000);a=round(9.77*48000);mix[i:]=bg[a:a+len(mix)-i]*.85
mix[i:i+12000]*=np.linspace(0,1,12000)[:,None]
for old,new in hits:
 a=round((old-.032)*48000);i=round((new-.032)*48000);n=28800
 m=bg[a+35000:a+58000,0];r=raw[a+35000:a+58000,0]
 assert np.corrcoef(m,r)[0,1]>.97
 cue=raw[a:a+n]-bg[a:a+n]*np.dot(m,r)/np.dot(m,m)
 cue[:600]*=np.linspace(0,1,600)[:,None];cue[-2400:]*=np.linspace(1,0,2400)[:,None];mix[i:i+n]+=cue*.8
mix[-45000:]*=np.linspace(1,0,45000)[:,None]
mix.tofile(w/'mix.f32')
vid=q/'route.mp4'
vf=';'.join(filters)+';'+''.join(f'[v{j}]' for j in range(1,13))+f'concat=n=12:v=1:a=0,fps=25,scale=1280:800:flags=neighbor,setsar=1,pad=1280:900:0:0:color=0x112625,ass={w.as_posix()}/labels.ass,format=yuv420p[v]'
ff('-i',src[0],'-i',src[1],'-f','f32le','-ar',48000,'-ac',2,'-i',w/'mix.f32','-filter_complex',vf,'-map','[v]','-map','2:a','-c:v','libx264','-preset','veryfast','-threads',6,'-crf',15,'-c:a','aac','-b:a','192k','-movflags','+faststart',vid)
h=sha(vid)
z=dict(version=3,title='仙剑奇侠传 · EP03 · S8 桃林里',part='ep03',lang='zh',tagline='12 镜实机路线剪辑 · 仅核对剧情、地点和镜序 · 原游戏音乐与拾取声，未配音',items=items,chapters=[dict(id='s8',title='桃林里',t=0)],video=vid.as_posix(),duration=t/100,sha256=h,editVersion=h[:12],referenceUse='preview-only')
save(q/'preview.json',z);save(w/'edl.json',dict(sources=[sha(x)for x in src],cuts=cuts,sha256=h))
print(t/100,h[:12])
ff('-i',vid,'-vf','fps=1/4,scale=258:-2,tile=4x3','-frames:v',1,w/'check.jpg')
