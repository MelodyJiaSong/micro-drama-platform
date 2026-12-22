from showisle import *
import shutil
H=I/'gale4';X=I/'voice_blade';game=E/'previews/ep03_guard_study'
subs0=[(3.46,6.54,'风往那边吹，这叶子怎么倒着走？'),(7.11,8.89,'这是什么妖怪？'),(12.05,15.62,'这下完了……剑法还一招都没学呢！'),(26.12,29.13,'别慌。等它把藤甩出去……'),(33.19,34.06,'就是现在！')]
def captions(folder,spans,font=37):
 head=(T/'zh.ass').read_text('utf-8-sig').split('Dialogue:')[0].replace('YaHei,38','YaHei,'+str(font))
 def ts(x):
  k=round(x*100);return '%d:%02d:%02d.%02d'%(k//360000,k//6000%60,k//100%60,k%100)
 for a,b,t in spans:
  head+=f'Dialogue: 0,{ts(a)},{ts(b)},Main,,0,0,0,,{t}\n'
 (folder/'words.ass').write_text(head,'utf-8-sig')
def makewhite():
 plan=rd(H/'plan.json');out=w/'_internal';files={};items=[];chapters=[];foot=[]
 for k,v in plan.items():
  work=H if v['n']==33 else I/'contact3'
  path=work/(k+'.mp4');blend=work/k/'island.blend'
  files[k]=dict(clip=rel(path),sha256=sha(path),source=rel(blend),source_sha=sha(blend),frames=v['frames'])
  foot.append("file '"+path.as_posix()+"'")
  chapter='s%d'%v['n'];chapters.append(dict(id=chapter,title=chapter.upper()+' · '+('逆风的叶子'if v['n']==32 else '硬挡不住，借势破藤'),t=v['offset']))
  for j,(name,t,end)in enumerate(zip(v['shots'],v['times'],v['times'][1:]+[v['frames']/24])):
   snap=out/('b_'+chapter+'_%02d.jpg'%j);shutil.copy2(work/k/'frames'/('s%04d.jpg'%round((t+end)*12)),snap)
   t+=v['offset'];end+=v['offset'];text=' '.join(o[2]for o in subs0 if o[1]>t and o[0]<end)
   items.append(dict(shot=snap.stem,title=name,chapter=chapter,t=t,end=end,detail=name,note=name,subtitle=text,image=rel(snap),badge='%.2f 秒'%(end-t)))
 (H/'concat.txt').write_text('\n'.join(foot),'utf8')
 y=np.zeros((round(48.5*sr),2),'f')
 for tid,ver,t,n in [(70,'A',0,10),(37,'game',9,15),(37,'B',22,21),(77,'game',42,6.5)]:
  y[int(t*sr):int((t+n)*sr)]+=edge(score(tid,ver,n,-24),.82,1.2)
 paths=[rd(Q/('ep1_s'+k)/'state.json')['path']for k in ('32_g1','33_g1','33_g2')]
 src=[wav(p)for p in paths]
 for z,start,end,t,level in [(0,4.4,6.8,.72,-29),(0,6.53,7.94,4.6,-26),(0,8.5,9.92,8.75,-21),(0,10.28,11.68,10.28,-17),(0,14.02,15.5,11.54,-22),(2,2.47,3.75,15.52,-17),(1,2.,4.96,17.88,-28),(1,5.57,7.85,20.6,-21),(0,15.56,18.31,23.01,-19),(0,21.54,22.78,24.63,-22),(1,7.65,9.91,28.72,-20),(0,10.43,11.42,29.23,-17),(2,.09,1.51,30.22,-21),(2,2.6,3.69,33.62,-17),(1,8,9.27,35.52,-20),(1,9.97,10.91,36.72,-21),(2,6.42,7.94,38.96,-16),(2,8.97,10.8,39.54,-20),(2,11.86,17.89,42.44,-29)]:
  seg=src[z][round(start*sr):round(end*sr)].copy()
  pos=round(t*sr);y[pos:pos+len(seg)]+=edge(seg,.095,.16)*gain(seg,level)
 voiced=(X/'parts.json').exists()
 for idx,(a,b,txt)in enumerate(subs0):
  left=int(sr*(a-.23));right=int(sr*(b+.35))
  y[left:right]*=1-.43*edge(np.ones_like(y[left:right]),.22,.33)
  if voiced:
   seg=wav(X/f'line{idx}.wav');pos=int(sr*a);y[pos:pos+len(seg)]+=edge(seg,.021)*gain(seg,-14,21)
 sf.write(H/'mix.wav',y,sr,subtype='FLOAT');captions(H,[(a,b,'（心声）'+v)for a,b,v in subs0])
 cut=w/('blade48_voice.mp4'if voiced else 'blade48.mp4')
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','concat.txt','-i','mix.wav','-vf','subtitles=words.ass','-af','loudnorm=I=-17:TP=-1.8:LRA=11,aresample=48000','-c:v','libx264','-preset','veryfast','-threads','6','-g','48','-crf','16','-c:a','aac','-b:a','192k','-movflags','+faststart',cut],cwd=H,check=True)
 wr(out/'sources.json',dict(clips=files,monologue=subs0,voiced=voiced,sound=paths))
 publish(w,cut,'林中遇袭 · 剑战白模','ep03',items,chapters,('心声已配音'if voiced else'心声用字幕标出，暂未配音')+' · 21 秒＋27.5 秒。白色是逍遥，绿色是叶妖。加上风咒与受击后撤，保留完整的格挡和低身闪避。',['素材来自重新打过的四场林战。主角普通剑击、防御和叶妖的风咒有实机依据。','第一扑先挡再砍。第二次硬挡风咒失手，退两步才稳住。横藤过来不再硬接，低头让过，趁它收回时跨步近身。','主动避藤、断藤时机和独白为改编。手掌只用球体示意。白模没有送去正式生成。'],[('实机动作对照',game),('迷宫实机分镜',m)])
def capture():
 game.mkdir(exist_ok=True);d=I/'lotus2/guard';sys.path.insert(0,str(R/'Pal98/_capture'));from frames import Frames
 os.chdir(R)
 f=Frames(d);p=game/'_internal';p.mkdir(exist_ok=True)
 seq=[(917725,920445,'举剑防御','先站稳再抬手。两只小妖先后扑来。'),(921780,923260,'第二次扑击','左侧叶团立起，扑到近身后立刻退回。'),(925874,929197,'主动出剑','右边的逍遥往前跨，普通斩击结束后回到原位。'),(952615,954712,'体力 147','这一轮先防御。注意左侧大妖展开叶片。'),(954712,956190,'风咒','风从地面升起包住逍遥。本轮结束，体力从147降到119。'),(968946,970971,'起手和收势','抬剑、踏入、劈下、脱离。慢放看脚下。'),(977322,981772,'再试一次','先是小妖夹攻，随后大妖施放风咒。'),(984452,986122,'近身受击','这次大妖扑近。防御姿态和受击停顿可以分别看到。'),(995216,997023,'反击还位','普通出剑，没有使用法术。'),(998388,1000090,'叶妖撤回','大妖冲过来再退开，白模据此增加低头避让。')]
 chapters=[];items=[];frames=[];words=[]
 for j,(a0,b0,note,detail) in enumerate(seq):
  if j in [0,3,6]:chapters.append(dict(id='source'+str(j),t=len(frames)/24,title={0:'小妖起扑',3:'防御与风咒',6:'围攻与还击'}[j]))
  t=len(frames)/24;count=max(90,round((b0-a0)*.052));frames.extend([f.at(t0)for t0 in np.linspace(a0,b0-1,count)])
  pic=p/('e%d.png'%j);f.still(frames[-count//2]).save(pic);b=len(frames)/24
  items.append(dict(shot='action'+str(j+1),chapter=chapters[-1]['id'],title=note,t=t,end=b,detail=detail,note=detail,image=rel(pic),badge='%.1f 秒'%(b-t)));words.append((t,b,detail))
 captions(d,words,30);dur=len(frames)/24;sf.write(d/'score.wav',edge(score(37,'game',dur),.52,1.04),sr,subtype='PCM_24')
 mov=game/'study.mp4';proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','320x200','-framerate','24','-i','pipe:0','-i','score.wav','-vf','scale=960:600:flags=neighbor,pad=1280:720:160:20:0x0B191F,subtitles=words.ass,format=yuv420p','-c:v','libx264','-threads','5','-g','48','-preset','veryfast','-crf','16','-c:a','aac','-movflags','+faststart',mov],stdin=subprocess.PIPE,cwd=d)
 for ix in frames:proc.stdin.write(f.frame(ix).tobytes())
 proc.stdin.close();assert proc.wait()==0;f.close()
 wr(p/'sources.json',dict(raw=rel(d/'frames.dat'),events=rd(d/'evidence.json'),ranges=seq))
 publish(game,mov,'林战 · 实机动作对照','ep03',items,chapters,'四场实机各先防御三轮，再只用普通攻击。选十个关键段落慢放，便于对照白模。',['原游戏人物在画面右，白模为配合影片行进方向调到画面左。','主动闪避来自改编。风咒出自大妖，绝非逍遥的技能。'],[('剑战白模',w)])
if __name__=='__main__':
 if not (game/'preview.json').exists():capture()
 makewhite()
