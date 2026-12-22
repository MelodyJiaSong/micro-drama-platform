from align import *
C=Cut();marks=[];cues=[]
def mark(n,t,name,desc):
    marks.append(dict(shot='st'+str(n),t=round(t,4),title='S1 · st%d · '%n+name,detail=desc,chapter='s1',flag='pending'))
def prior(key,ending):
    return rel(next((pack('ep1_s1_'+key).parent/'renders').glob('*/*_'+ending+'.mp4')))
inside=prior('g2','1ec4e4b7');crash=prior('g3','b59158ca');fall=prior('st25','1e27d286');reach=prior('st25','83cd9f71')
bedroom='eq=saturation=.94:brightness=.006:contrast=1.01,colorbalance=rm=-.009:bm=.011'
cavern='eq=saturation=.93:brightness=.016:contrast=1.008'
forest=C.put('g1',1.48,8.708,comment='风穿林地，银剑破土，紧跟红柄离画。')
mark(1,0,'林中起风','风压下来，他绕过岩石，飞剑掠过膝侧。')
mark(23,4.17,'飞剑破土','贴地跟随红柄飞剑，转到脚步。')
run=C.put('g2',.21,5.792,grade='hflip',comment='翻转侧面助跑使剑尖朝右，完整保留蹬地、踏实、后脚站稳。')
mark(24,run,'一跃踏剑','助跑、起跳、双脚先后踩实。')
cloud=C.put('g2',5.792,21.96,comment='出云、追兵、回望、紫光迫他进洞在同一条素材中连贯完成。')-5.792
mark(33,cloud+5.792,'出云','云散时他望见山河，脸上有了笑意。')
mark(26,cloud+12.78,'身后有人','银发老妪甩出一道紫光。')
mark(27,cloud+14.42,'回头','他听见身后的动静，笑意消失。')
mark(28,cloud+17.375,'压低剑尖','紫光从背后逼近，他俯下身避让。')
mark(29,cloud+19.8,'冲进山洞','他贴着洞口掠进暗处。')
tunnel=C.put(inside,13.667,14.9167,grade=cavern,comment='取旧洞内逆光剪影，避开旧演员正脸。')
mark(30,tunnel,'洞道收窄','光口在身后缩小，留给他转向的余地越来越小。')
hit=C.put(crash,0,1.334,grade=cavern,comment='特写以火星为切点，剑身停住，红柄在半空震动。')
mark(31,hit,'剑尖卡住','剑尖撞上石壁，火星一闪，剑留在高处。')
drop=C.put(fall,2.3,3.874,length=49/24,grade=cavern,comment='俯视远景交代他向下跌落，切在落地前。')
mark(32,drop,'脚下落空','剑停了，人还往前冲，从剑上跌下。')
grab=C.put(reach,4.917,6.46,zoom=1.96,pan=.765,tilt=.014,grade=cavern,comment='裁至手指和红柄，紫袖挡住手与剑，不切回旧脸。')
mark(25,grab,'差一寸','一声呼唤，手还没够到剑，紫袖盖住了眼前。')
def push(n,amount,x=.5,y=.5):
    return f",scale=3200:1800:flags=bicubic,format=yuv444p,zoompan=z='1+{amount}*on/{n}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d=1:s=1280x720:fps=24,format=yuv420p"
wake=C.put('g4',0,4.292,grade=bedroom,comment='攥空拳的梦话')
C.put('g4',4.292,8.083,grade=bedroom+push(91,.116,.54,.22),comment='顺反问向她推近。')
C.put('g4',8.083,19.08333,grade=bedroom,comment='攥空的拳头接梦里伸手。惊醒、滑下床、怪床脚都用同一条。')
C.put('g8',9.708333,10.125,length=22/24,grade=bedroom+',fps=24'+push(22,.165,.41,.73),zoom=1.135,pan=.39,tilt=.7,comment='把床脚和木楔放进一句抱怨，收尾再回到同一位置。')
mark(2,wake,'梦话','醒来时手里什么也没有。')
mark(3,wake+4.29,'鬼婆？','婶婶掂着锅铲，学他说话。')
mark(4,wake+8.08,'惊醒','她敲了一下，他一骨碌坐起。')
mark(5,wake+10.54,'滑到地上','好容易坐稳，疼劲才上来。')
mark(6,wake+14.08,'赖床脚','他撑住床沿，指给婶婶看。')
mark(36,wake+19.08333,'松开的木楔','视线落在床脚边滑出的木楔上。')
stand=C.put('g5',1.085,5.042,grade='eq=saturation=.91:brightness=.008:contrast=1.014,colorbalance=rm=-.01:bm=.014',comment='从床沿撑起，木剑一直靠在旁边。')-26/24
C.put('g5',5.042,6.542,grade=bedroom+push(36,.087,.4,.7),comment='推近柜边木剑，锁定木色。')
C.put('g5',6.542,12.96,grade='eq=saturation=.91:brightness=.008:contrast=1.014,colorbalance=rm=-.01:bm=.014',comment='顺嘴问娘。')
mark(7,stand+26/24,'扶床起身','婶婶催他自己修床。')
mark(8,stand+5.04,'木头剑','床边的木剑露了出来，锅铲仍在婶婶手里。')
mark(9,stand+6.54,'像你爹','婶婶嘴上嫌弃，手里还在替他整衣领。')
mark(10,stand+9.92,'那我娘呢','他借着娘的事反将一军。')
mama=C.put('g5',14.25,18.99,grade=bedroom,zoom=1.113,pan=.63,tilt=.42,comment='缩短反问后的停顿，轻推近看她眼里起了笑。')-14.25
mark(34,mama+14.25,'偏偏','她想起当年那一对。')
parents=C.put('g6',.18,25.37,grade=bedroom,comment='顺着手切衣领，留完整双人戏和婶婶的表情变化。')-4/24
mark(11,parents+4/24,'鸳鸯侠侣','提起爹娘，他又得意起来。')
mark(12,parents+5.5,'这一走','她把手放下，笑意也淡了。')
mark(13,parents+12.79,'你也想走啊','话说到这里，她终于问了出来。')
mark(14,parents+18.21,'舍不得饭','他笑着哄婶婶。')
mark(35,parents+22.79,'放心','她看着他，没再追问。')
hero=C.put('g7',.17,19.66,grade=bedroom,comment='让拔剑落空、锅铲截住和离开在同一轴线上。')-4/24
mark(15,hero+4/24,'大侠','他扬言要守住客栈。')
mark(16,hero+3.79,'还没拔剑','手刚摸向腰间，锅铲就拦了过来。')
mark(17,hero+9.62,'先帮婶婶','她指给他眼下能做的事。')
mark(18,hero+15.92,'这就来','等人走远，他又有了别的主意。')
grade='eq=saturation=.905:brightness=.004,colorbalance=rm=-.014:bm=.012'
hatch=C.put('g8',.33,9.708,grade=grade+push(225,.215,.48,.64),comment='靠近低声自语的伙计，停在被叫住的停顿。')-8/24
C.put('g8',9.708,16.71,grade=grade+',fade=t=out:st=6.71:d=0.29',comment='压回床脚木楔，出门。')
mark(19,hatch+8/24,'地板下','他想从暗门溜出去。')
mark(20,hatch+6.94,'李大侠','楼下这一声叫得正是时候。')
mark(21,hatch+9.71,'修床','他弯腰把滑出来的木楔推了回去。')
mark(22,hatch+13.8,'上工','白巾搭肩，他快步出了门。')
cues=[[grab+.086,grab+.63,'逍遥'],[grab+.707,wake+.25,'李逍遥！']]
for k,o in [('g4',wake),('g5',stand),('g6',parents),('g7',hero),('g8',hatch)]:
 for x,y,t in markers(k,verbose=False):
    if k=='g5'and x>14:o=mama
    if k=='g7'and x==7.48:t='你倒让我拔一回剑啊！'
    if k=='g6'and x==3.14:y=5.58
    if k=='g8'and x==9.48:y=10.06
    cues.append([round(o+x-.035,3),round(o+y+.09,3),t])
for x,y in zip(cues,cues[1:]):x[1]=min(x[1],y[0]-.018)
write_caps(cues,stage/'zh.srt')
save(stage/'edl.json',dict(edits=C.edits,sources=C.files,fps=FPS,duration=C.total,marks=marks,subs=cues))
print('edits',C.total,len(marks),len(cues),flush=True)
C.picture();C.sound()
track=C.track
track('g1',0,1.5,run+.19,-22.6,(.14,.21),why='风和剑鸣')
track('g2',run-.16,.048,tunnel-run+.24,-22.9,(.16,.11),points=[(0,-1),(4,0),(8,-1),(12,-2),(15,.3),(17,0),(21,1)],why='脚步、破云与追击')
track(inside,tunnel-.15,13.517,hit-tunnel+.22,-24,(.2,.08),why='洞道风声')
track(crash,hit,0,1.57,-21.6,(.002,.18),why='撞击与剑身余振')
track(fall,drop-.16,2.14,1.984,-25,(.13,.12),speed=.891,why='坠落')
track(reach,grab-.3,4.617,1.92,-36,(.26,.17),why='紫袖掠过')
track(crash,wake-1.745,6.975,2.05,-20.2,(.115,.04),why='沿用同角色已录的两声呼唤，第二声接到枕上')
track('g4',wake,0,20.03,-20.25,(.29,.024),why='梦话、敲床和滑落')
track('g5',stand+1.036,1.036,11.978,-20.3,(.053,.099),why='扶床到反问')
track('g5',mama+14.21,14.21,4.81,-20.2,(.072,.085),why='偏偏就看上了你爹')
track('g6',parents+.134,.134,25.32,-20.6,(.09,.14),points=[(0,0),(2.785,0),(2.88,-60),(5.175,-60),(5.295,0),(18.5,0),(19,.9),(22.75,.6),(23.9,-1)],why='保留整段母子戏，替换错读的称呼')
track(prior('st11','d5271e55'),parents+2.96,2.548,2.755,-20.2,(.059,.085),speed=1.056,why='同角色前次同期声，读准鸳鸯侠侣')
track('g7',hero+.118,.118,19.62,-20.5,(.102,.12),why='锅铲再出场')
track('g8',hatch+.29,.29,16.48,-20.5,(.12,.41),why='暗门、楼下喊话、木楔')
game='ai_videos/xianjian_retake/0_research/game_capture/_internal/G001/r01/track31.wav'
motif='ai_videos/xianjian_retake/episodes/ep01/cue/_internal/s1_bedside/ff50f1d6-a344-546c-af55-3e40929222cf-0.wav'
track('Pal98/3.AVI',0,0,min(34.4,wake),-31,(.54,1.3),points=[(0,1),(4,2),(10,-1),(13,-2),(21,-3),(27,-2),(32,-3)],why='原版开场的风与动势')
track(game,wake+5.6,0,stand+11.02-wake-5.6,-34.6,(.95,1.8),why='原游戏客栈小调')
track(motif,stand+10.43,0,hero+.58-stand-10.43,-33.5,(1.58,1.9),points=[(0,0),(5,1),(11,-1),(19,1),(28,-1),(30,0)],why='即梦配乐《床脚那片木楔》接谈起爹娘')
track(game,hero+.1,9.11,19.62,-35.4,(.95,1.28),why='大侠玩笑回到市井曲')
track(motif,hatch+9.57,40.64,C.total-hatch-9.57,-31.6,(.86,.77),why='修床后出门，拨弦收尾')
C.mix()
movie=stage/'s1_x48_cut.mp4'
ffcmd('-y','-i',stage/'picture.mp4','-i',stage/'mix.wav','-i',stage/'zh.srt','-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-c:a','aac','-b:a','256k','-ar',48000,'-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','title=简体中文','-disposition:s:0','0','-movflags','+faststart',movie)
print('movie',sha(movie),flush=True)

