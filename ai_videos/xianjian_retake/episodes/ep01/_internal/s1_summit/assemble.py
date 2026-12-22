from align import *
C=Cut();marks=[];cues=[];layers=[];offset={}
def prior(key,ending):
    return rel(next((pack('ep1_s1_'+key).parent/'renders').glob('*/*_'+ending+'.mp4')))
def mark(n,t,title,detail,photo=None):
    assert not marks or t>marks[-1]['t'],(marks[-1],n,t)
    marks.append(dict(shot='st'+str(n),t=round(t,5),title='S1 · st%d · '%n+title,detail=detail,chapter='s1',flag='pending',photoAt=photo))
def shot(k,i,o,why,db=None,*,length=None,grade='',zoom=1,pan=.5,tilt=.5,inf=.035,outf=.035,points=None):
    time=C.put(k,i,o,grade=grade,zoom=zoom,pan=pan,tilt=tilt,comment=why,length=length)
    if db is not None:
        l=frames(i)/24;r=frames(o)/24
        speed=(r-l)/(C.total-time)
        if abs(speed-1)<1e-5:speed=1
        layers.append(((k,time,l,r-l,db,(inf,outf)),dict(speed=speed,why=why,points=points)))
    return time
def sound(*a,**kw):layers.append((a,kw))
def push(n,amount,x=.5,y=.5):
    return f",scale=2880:1620:flags=bicubic,format=yuv444p,zoompan=z='1+{amount}*(1-cos(PI*min(1,on/{n})))*0.5':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d=1:s=1280x720:fps=24,format=yuv420p"
light='eq=saturation=.945:brightness=.002:contrast=1.018,colorbalance=rm=-.008:bm=.010'
bed='eq=saturation=.908:brightness=.004:contrast=1.003,colorbalance=rm=-.014:bm=.013'
# The lead foot lands at source time 3.33 seconds. The following pine branch wipes the lens.
take=shot('g1',1.625,6.91667,'只留最后一步助跑。双靴落剑，松梢从镜前掠过。',-21.7,length=4.75,grade=light,inf=.065,outf=.08)
mark(1,0,'剑追上脚步','松林尽头，一柄银剑从左后掠到脚边。',.48)
mark(23,.86,'落脚即飞','逍遥一跃踏实，掠过崖顶的松枝。',2.16)
valley=shot('g2',0,6.50,'顺松枝接谷底。人物掠过近峰后收成一点，切他的一丝笑。',-25,grade=light)
mark(24,valley,'越过山肩','崖边一下落空，谷底露出一线江水。',valley+.79)
mark(26,valley+4.667,'得意','迎风露出一丝笑，身后却起了动静。',valley+5.37)
exec((work/'attack.inc').read_text(encoding='utf8'))
exec((work/'cave.inc').read_text(encoding='utf8'))
wake=C.total
shot('g4',0,8.91,'从梦话追到反问。靠近婶婶的神情，再顺他的动作松回中景。',grade=bed+push(210,.099,.62,.15))
shot('g4',8.91,19.125,'他一掀被子滑坐下去，把失态怪在床脚。',grade=bed)
shot('g8',9.792,10.167,'木楔已经滑到床脚外面，照应最后的修床。',length=.875,grade=bed+',fps=24'+push(21,.068,.32,.72),zoom=1.3,pan=.49,tilt=.66)
sound('g4',wake,0,20,-20.2,(.12,.021),why='梦话、反问、滑落、赖床')
mark(2,wake,'梦话','还没睁眼，他先把梦里的话嚷了出来。')
mark(3,wake+4.65,'鬼婆？','婶婶右手提着锅铲，反问他认不认得自己。')
mark(4,wake+8.09,'惊醒','看清来人，他慌忙掀开被子。')
mark(5,wake+9.9,'滑下床','一下没坐稳，他落在了床沿下。',wake+11.55)
mark(6,wake+16.55,'怪床脚','他先瞄了一眼床脚，抢着替自己辩解。')
mark(36,wake+19.125,'松动的木楔','床脚松了，木楔露在外面。')
exec((work/'stand.inc').read_text(encoding='utf8'))
parents=shot('g6',.125,25.96,'留着两人之间的停顿，让她背过身再回头，视线从木剑回到人。',grade=bed)-.125
mark(11,parents+.125,'鸳鸯侠侣','他提起父母的名号，神情里满是骄傲。')
mark(12,parents+5,'这一走','婶婶收了笑，转头看向床边。')
mark(13,parents+13.625,'你也想走啊','她轻轻拉住他的衣袖，压低了声音。')
mark(14,parents+21.042,'惦记的饭','他侧头看她，拿最馋的那口饭逗她。')
mark(35,parents+24.917,'听懂了','婶婶移开目光，嘴角微微松开。')
sound('g6',parents+.125,.125,25.84,-20.1,(.075,.13),points=[(0,0),(2.35,0),(2.52,-65),(4.81,-65),(5.02,0),(13,.4),(18,.6),(21,0)],why='原声保留到说出爹娘，换准确的称号')
sound(prior('st11','d5271e55'),parents+2.575,2.545,2.755,-20.1,(.048,.055),speed=1.13,why='原角色同一台词念作侠侣')
hero=shot('g7',.25,10.955,'亮铲之前保持两人的完整动作，给锅铲停住的喜剧节拍。',grade=bed)-.25
shot('g7',10.955,19.79,'敲门声打断玩笑，随她转身轻推。',grade=bed+push(212,.103,.41,.33))
sound('g7',hero+.25,.25,19.54,-20.4,(.08,.17),why='想拔剑的玩笑与楼下客声')
mark(15,hero+.25,'大侠','他伸手摸向腰带，装起大侠。')
mark(16,hero+4.31,'慢了一步','婶婶的锅铲先到了，他忍不住抗议。',hero+6.43)
mark(17,hero+11.72,'楼下有客','笑声刚停，楼下来了动静。')
mark(18,hero+17.25,'这就来','他看着婶婶转身走开。')
hatch=shot('g8',.68,9.79,'低头朝暗门看，楼下那声大侠让他愣住。',grade=bed+push(218,.112,.46,.57))-.66666667
shot('g8',9.79,15.99,'插回木楔，顺着衣摆接到门边，摘巾出门。',grade=bed)
shot('g8',16,17,'空房留一个短尾音。',grade=bed+',fade=t=out:st=.58:d=.4'.replace('=.','=0.'))
sound('g8',hatch+.66667,.66667,16.333,-20.4,(.12,.3),why='暗门和脚步，木楔顶回去的轻响')
mark(19,hatch+2/3,'暗门','他弯腰抬起木板，想出一条溜走的路。',hatch+6.05)
mark(20,hatch+7,'李大侠','一声招呼从楼下追来。他乖乖应了声。')
mark(21,hatch+9.792,'修床','出门前，他把木楔推回了床脚。',hatch+11.5)
mark(22,hatch+14.1667,'白巾','他快步摘下白巾，门口只剩一片晨光。',hatch+15.33)
for k,o in [('g4',wake),('g5',stand),('g6',parents),('g7',hero),('g8',hatch)]:
 for idx,(x,y,t)in enumerate(markers(k,verbose=False)):
    assert x is not None and y is not None,(k,idx,t)
    if k=='g4'and idx==3:t='哎呀！婶婶'
    if k=='g6'and idx==1:x=2.65;y=4.98
    if k=='g7'and idx==2:x=7.03;t='哎！你倒让我拔一回剑呢！'
    if k=='g8' and idx==3:y=10.07
    shift=offset.get((k,idx),0)
    cues.append([round(o+x-.04+shift,3),round(o+y+.098+shift,3),t])
for x,y in zip(cues,cues[1:]):x[1]=min(x[1],y[0]-.018)
for m,n in zip(marks,marks[1:]+[{'t':C.total}]):
    if m['photoAt']==None:m['photoAt']=round(m['t']+.5*(n['t']-m['t']),4)
    assert m['t']<=m['photoAt']<n['t'],m
assert [t['shot']for t in marks if int(t['shot'][2:])<26]==[h['id']for h in read(ep/'storyboard/storyboard.json')['scenes'][0]['shots']]
assert len(set(t['shot']for t in marks))==len(marks)
write_caps(cues,stage/'zh.srt')
save(stage/'edl.json',dict(edits=C.edits,sources=C.files,fps=FPS,duration=C.total,marks=marks,subs=cues))
print('edits',C.total,len(marks),len(cues),flush=True)
if 'check'in sys.argv:quit()
if 'mix' not in sys.argv:C.picture()
C.sound()
for a,kw in layers:C.track(*a,**kw)
track=C.track
game='ai_videos/xianjian_retake/0_research/game_capture/_internal/G001/r01/track31.wav'
motif=rel(ep/'cue/_internal/s1_bedside/ff50f1d6-a344-546c-af55-3e40929222cf-0.wav')
score=read(ep/'cue/_internal/s1_summit/job.json')['file']
track(score,.48,44.28,witch+.23-.48,-26.3,(1.32,.77),points=[(0,-3),(2,-1),(5,1.4),(8,0)],why='《两崖之间》拨弦进入，随山谷打开管弦')
track('Pal98/3.AVI',witch-.31,10.08,min(tunnel-witch+.65,13.21),-28.7,(.41,.92),points=[(0,-2),(1,1.2),(5,-1),(8,-.4),(10,0)],why='从游戏开场的妖笑和低铜管接两击，降低原片冲击声')
track('Pal98/3.AVI',tunnel-.44,23.02,min(grab-tunnel+.48,11.2),-33,(.68,1.01),why='入洞后留下原游戏中的稀疏回音')
track(game,wake+5.65,0,stand+10.83-wake-5.65,-34.6,(.95,1.8),why='游戏原曲接床边斗嘴')
track(motif,stand+10.1,0,hero+.58-stand-10.10,-33.4,(1.58,1.9),points=[(0,0),(5,1),(11,-1),(19,1),(28,-1),(30,0)],why='《床脚那片木楔》接谈起爹娘')
track(game,hero+.12,9.11,19.8,-35.3,(.95,1.28),why='情绪落下后回到客栈曲')
track(motif,hatch+9.61,40.64,C.total-hatch-9.61,-31.5,(.86,.74),why='修床出门，拨弦收尾')
C.mix()
movie=stage/'s1_summit_cut.mp4'
ffcmd('-y','-i',stage/'picture.mp4','-i',stage/'mix.wav','-i',stage/'zh.srt','-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-c:a','aac','-b:a','256k','-ar',48000,'-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','title=简体中文','-disposition:s:0','0','-movflags','+faststart',movie)
print('movie',sha(movie),flush=True)

