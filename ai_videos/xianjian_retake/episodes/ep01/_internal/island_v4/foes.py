from proof import *
base=R/'Pal98/_capture';sys.path.insert(0,str(base))
from frames import Frames
foe=I/'lotus2/guard'
# Novel defensive counters are intentionally kept separate from gameplay.
sets=[
('c72','leafimp','绿叶小妖','林中精怪 · 贴地扑咬',
'实机里两只小妖轮流扑近。小妖膝高，根足短，靠前叶伏地隐藏。拍摄时先压叶蓄力，蹬地扑向胸口，碰上剑脊反弹，落地先收根再起跳。','先抢视线，再抢落脚点。第一只吸引剑锋，第二只从持剑侧掠入。单只出场时，第一扑被挡，落地再弹起，逍遥这次迎上去斜砍。',
'没有拍到它主动架挡。实机能见扑完回位、挨剑后受击。影视备选为受惊时将前叶收拢护眼，露出后侧根足，不能凭空免伤。',
'守住中线，不要伸手抓。斜着卸开第一扑，再趁它落地压叶抢一步。长剑普通斩击，不许放剑气。',[
('pounce','压低，扑近，再收回',917750,919172,[.20,.65,1.10,1.33],'选防御后第一只小妖独自出手。'),
('flank','同伴紧跟扑来',919172,920492,[.04,.65,.92,1.24],'另一只接上。完整一轮体力从 150 降到 149。'),
('hit','被剑击中后失去战力',929260,931108,[.09,.60,.92,1.74],'普通斩击后场上少了一只，不能把受击误写成格挡。')],[(126,130,133,138),(175,178,179,183)]),
('c73','leafspirit','绿叶妖精','林中精怪 · 风咒与近身突袭',
'腰高，墨绿叶冠。实机有两类攻击。施咒时看叶冠和逍遥脚下的气流，近身时看整只妖精扑向人后回位。影视补充双藤，一条引开剑，另一条横扫。','先用风咒逼他退步，右藤砸向肩，左藤扫向头。右藤被砍断后不能再生，左藤趁他拔剑回身时反抽。',
'实机能确认回位和受击。没有拍到主动防御技能。影视备选为收回两藤交叉护叶心，两藤都在时才能用。断藤后只能侧身退让，叶心朝空侧暴露。','风咒不是硬挡就能化解。屈膝稳住，架偏第一藤，低身躲第二藤。趁回收削断一藤，再避反扫，跨步近斩。',[
('wind','起咒，风卷到人身上',952658,956053,[.17,1.67,2.45,3.23],'同轮先有小妖，后有风咒。防守者体力从 147 到 119，28 点是整轮净损失。'),
('jump','扑近后回位',984426,986052,[.14,.68,1.24,1.52],'妖精本体近身，区别于留在原位施咒。'),
('combo','两只小妖之后再施咒',977322,981850,[.38,1.83,3.5,4.38],'小妖分先后扑来，再卷风。此轮体力从 132 到 103。'),
('hit','被剑击中，随后战斗结束',971307,973142,[.07,.41,.82,1.47],'只见普通剑击后战斗结束，不推断防御数值。')],[(260,272,282,294),(319,338,375,398),(407,421,426,438)]),
('c40','c40','罗刹鬼婆','梦中追击 · 凌空逼近',
'梦中以婶婶为原型的年老幻影。实机这里只能看到洞内从高处逼近和阴影围拢。影视改编时她无剑悬飞，始终在逍遥背后。','收肘蓄力，宽袖后扬，甩掌打出风刃。风刃飞过逍遥击落前方碎岩，镜头先看清出手方向，下一镜再见落石。','洞内原片没有主动防御证据。影视备选为收袖护脸、侧滑避开落岩，放下袖子才能再次出招。不得瞬移到对手身前。','逍遥绕第一块，压低身体避开第二块，出口被撞落的岩石封住才失控。只用梦里学会的御剑，不能套入醒后的林战。',[
('close','由上方靠近',28470,31200,[.11,.88,1.79,2.45],'梦中接近，不算可用战斗技能。'),
('surround','影子围拢',31200,34266,[.04,.9,1.85,2.59],'游戏原片的梦境变化。风刃与坠石属于改编。')],[])]
def generate(row):
 code,cid,name,role,summary,method,defense,counter,clips,blends=row
 dest=E/'previews'/('foe_'+cid);dest.mkdir(exist_ok=True)
 assets=fold(code)/'skills';data=assets/'_internal';data.mkdir(exist_ok=True,parents=True)
 if code!='c40':f=Frames(foe)
 else:
  f=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',R/'Pal98/3.AVI','-an','-pix_fmt','bgr24','-f','rawvideo','-']),np.uint8).reshape(-1,180,288,3)
 def get(t):
  if code!='c40':return cv2.cvtColor(f.frame(f.at(round(t))),cv2.COLOR_BGRA2BGR)
  return f[int(t*.015)]
 notes=[];items=[];words=[];frames=[];sources=[];pict=[];acts=[]
 for ix,(key,title,a0,b0,holds,note)in enumerate(clips):
  path=assets/key;path.mkdir(exist_ok=True)
  t=len(frames)/24;count=round((b0-a0)*.024);parts=[]
  for i,at in enumerate(holds):
   im=get(a0+1000*at);im=cv2.resize(im,(640,400),interpolation=cv2.INTER_NEAREST)
   p=path/f'phase{i+1}.png';cv2.imencode('.png',im)[1].tofile(str(p));parts.append(dict(label='%.2f 秒'%at,path=rel(p)))
  pict.append(dict(label='实机 · '+title,pictures=parts));sources.append(dict(label='原速 · '+title,path=parts[2]['path'],replay=dict(video=rel(dest/'game.mp4'),time=t)))
  frames.extend(cv2.resize(get(a0+1000*n/24),(640,400),interpolation=cv2.INTER_NEAREST)for n in range(count))
  end=len(frames)/24;words.append((t,end,name+'　·　'+title))
  items.append(dict(shot=key,title=title,t=t,end=end,note=note,detail=note,image=parts[2]['path'],chapter='moves',badge='%.2f 秒'%(end-t)))
  acts.append(dict(id=key,name=title,origin='game',start_ms=a0,end_ms=b0,notes=note,frames=parts))
 if code!='c40':f.close()
 else:del f
 for idx,seq in enumerate(blends):
  group=assets/('block'+str(idx));group.mkdir(exist_ok=True)
  pics=[]
  for j in seq:
   path=I/'spar5'/('ep1_s32_g1'if j<236 else 'ep1_s33_g1')/'frames'/('s%04d.jpg'%(j if j<236 else j-236))
   dst=group/path.name;shutil.copy2(path,dst);pics.append(dict(label='%.2f 秒'%(j/24),path=rel(dst)))
  label=(['近身遇挡，回落','再扑碰到斜劈']if code=='c72'else['风咒破防','格挡、闪避与断藤','避开反扑后近斩'])[idx]
  pict.append(dict(label='白模改编 · '+label,pictures=pics))
  acts.append(dict(name=label,origin='choreography',video=rd(w/'preview.json')['video'],frames=pics))
 captions(data,words,33);dur=len(frames)/24
 sf.write(data/'review.wav',edge(score(37 if code!='c40'else 70,'game',dur,-21),.21,.36),sr)
 video=dest/'game.mp4'
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','640x400','-framerate','24','-i','pipe:0','-i','review.wav','-vf','scale=1024:640:flags=neighbor,pad=1280:720:128:6:0x0b191f,subtitles=words.ass,format=yuv420p','-c:v','libx264','-g','12','-preset','veryfast','-crf','15','-c:a','aac','-movflags','+faststart',video]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE,cwd=data)
 for fr in frames:p.stdin.write(memoryview(fr))
 p.stdin.close();assert p.wait()==0
 for z in items:
  path=assets/z['shot']/'game.mp4'
  subprocess.run(['ffmpeg','-v','error','-y','-i',video,'-ss',str(z['t']),'-t',str(z['end']-z['t']),'-an','-c:v','libx264','-crf','15','-preset','veryfast',path],check=True)
  rec=next(x for x in acts if x.get('id')==z['shot']);rec.update(clip=rel(path),sha256=sha(path))
 publish(dest,video,name+' · 原速动作资料','ep03' if code!='c40' else 'ep01',items,[dict(id='moves',title=name,t=0)],'实机原速，音乐为审看时另配。'+summary,[note for *_,note in clips]+[defense,counter],[('对照剑战白模',w)] if code!='c40'else[])
 info=dict(id=code,hero=cid,name=name,brief=summary,design=method,defense=defense,counter=counter,reference='仅审看，不能直接作为角色造型参考。',actions=acts,origin=rel(foe/'evidence.json')if code!='c40'else 'Pal98/3.AVI',sha=sha(foe/'evidence.json')if code!='c40'else sha(R/'Pal98/3.AVI'))
 wr(data/'moves.json',info);notes=['# '+name+'的动作','',summary,'','[看原速实机片段](http://localhost:8766'+link(dest)+')','','## 实机观察','']
 for z in acts:
  if 'id'in z:notes+=['- ['+z['name']+']('+z['id']+'/game.mp4)　'+z['notes']]
 notes+=['','## 武打设计','',method,'','## 它怎么防守','',defense,'','## 对手怎么接','',counter,'','动作分解图只供审看。正式参考应独立选取获认可的造型和走位。','']
 (assets/'动作卡.md').write_text('\n'.join(notes),'utf8')
 return dict(id=cid,role=role,summary=summary,evidence=method+' '+counter,studies=dict(title='如何出手、如何防守',note=defense,groups=pict),sources=sources)
if __name__=='__main__':
 for row in sets:
  rec=generate(row);wr(I/(row[0]+'foe.json'),rec)

