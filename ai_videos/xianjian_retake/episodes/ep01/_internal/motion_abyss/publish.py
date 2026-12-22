from pathlib import Path
import sys,zipfile,shutil,json
w=Path(__file__).parent
sys.path.insert(0,str(w.parent/'s1_summit'))
from sluice_assets import *
w=Path(__file__).parent
dest=ep/'previews/block_dream_v3'
reel=ep/'previews/abyss_review_s1'
backup=w/'_internal/before'
backup.mkdir(parents=True,exist_ok=True)
def keep(p):
 f=backup/p.parent.name/p.name
 if not f.exists():
  f.parent.mkdir(exist_ok=True);shutil.copy2(p,f)
 return read(f)
newbl=read(w/'blend_audit.json');qc=read(w/'qc.json')
for key in ['A','B','joined']:assert qc['sha'][key]==sha(dest/(key+'.mp4'))
assert qc['sha']['blend']==sha(w/'chase.blend')
assert qc['same_decoded_frame_count']==827
descs=[
(0,.96,'剑追上来','从靴底的落地声起步，长剑从身后贴着崖顶追上来。'),
(1.50,1.88,'蹬地跃起','起跳靠腿蹬地。剑从身后赶到两脚下方，人在空中收腿。'),
(2.34,2.70,'双脚落剑','前脚先找准剑脊，后脚踩实，屈膝卸力。两脚都稳了才拉升。'),
(3.42,4.84,'崖外开阔','崖边松枝掠过，近山加速后退，远山移动很慢。拉远交代高度。'),
(6.43,7.21,'先听见，再回头','逍遥拧肩回头，镜头顺着视线找追兵。'),
(7.83,8.50,'鬼婆凌空追来','鬼婆始终落在他身后。身体前倾，袍尾悬空，脚下没有剑。'),
(8.97,9.51,'抬手蓄力','露出眉眼与抬起的手，攻势从掌心发出。'),
(9.72,11.14,'第一击擦下方','剑头抬高，逍遥压膝避开。越过他的是法术，鬼婆留在后方。'),
(12.17,13.73,'第二击封上路','拉宽看清追逃距离。第二击从后上方掠过去，打向前方崖口。'),
(15.79,16.84,'崩岩逼出低线','上方山石碎裂，原来的飞行路线被堵。逍遥收肩下压，从水帘下面穿过去。'),
(18.00,18.82,'水帘接镜','先看到水帘后的通道。镜头稍晚一步入水，A 和 B 在水雾里衔接。'),
(19.50,20.47,'第一道石柱','从同一片水雾里穿出。脚下是深谷，偏向右手侧，贴近柱缘飞过。'),
(21.69,23.15,'换边绕第二柱','重心横移，肩带动身体，剑身倾斜换边。'),
(24.12,25.46,'反打第三个弯','回压另一侧剑刃，连续变向，崖壁在前景掠过。'),
(26.32,27.03,'低头避石牙','抬眼发现洞顶向下收窄，先沉肩屈膝再俯冲，飞过石牙才回升。'),
(27.93,28.74,'新落石封路','巨石突然砸进原来的航线。镜头从背后抬高，同时看到落石和能躲开的空隙。'),
(29.04,29.32,'躲开，收不住','巨石从旁边落下。剑已经偏向侧壁，逍遥向反方向扳回身体，剩下的距离不够了。'),
(30.02,30.17,'剑停，人没停','剑尖斜卡岩缝。剑身停住，惯性把人甩向旁边的岩台。'),
(30.58,30.92,'撑地回身','手掌撑住，膝盖弯下，起身转头找剑。剑留在刚才的裂隙里。'),
(32.34,34.09,'还差一点','逍遥踮起脚伸长胳膊，指尖还差一点。停在抓空的手，下一镜才接床上醒来。')]
chap=[dict(id='a',title='A · 崖上追击',t=0),dict(id='b',title='B · 洞中险避',t=19.5)]
items=[]
pics=dest/'_internal/frames';pics.mkdir(exist_ok=True,parents=True)
for i,(t,poster,title,detail) in enumerate(descs):
 img=pics/f'{i+1:02d}.jpg'
 shutil.copy2(w/'frames'/('s%04d.jpg'%round(24*poster)),img)
 items.append(dict(t=round(t*24)/24,end=round(descs[i+1][0]*24)/24 if i+1<len(descs) else 827/24,chapter='a'if t<19.5 else'b',title=title,detail=detail,flag='pending',image=rel(img)))
def clip(key,title,lo,hi,note):
 sub=[dict(x,t=x['t']-lo,end=x['end']-lo) for x in items if lo<=x['t']<hi]
 assert len(sub) and sub[0]['t']==0 and sub[-1]['end']==hi-lo
 return dict(video=rel(dest/(key+'.mp4')),label=title,duration=hi-lo,items=sub,note=note)
clips=[clip('joined','连播',0,827/24,'游戏原声重剪'),clip('A','A 崖上追击',0,19.5,'无声动作参考'),clip('B','B 洞中险避',19.5,827/24,'无声动作参考')]
study=dict(title='S1 开场白模 · 追入水帘',description='两条长镜头在水帘处接上。白衣人双脚御剑，绿袍鬼婆凌空追击。点进度条下方的数字可停在相应动作上。',clips=clips)
def newimg(label,f):return dict(label=label,path=rel(f))
game=drama/'0_research/game_capture/_internal'
pole=game/'G065/r01/pole_3100.png'
if not pole.exists():shutil.copy2(w/'pole.png',pole)
doorframe=game/'G001/r01/hole.png'
book=keep(cc)
blade=get(book,'skyblade')
swordpath=(root/blade['images'][0]['path']).parent/'_internal/motion_study'
swordpath.mkdir(exist_ok=True,parents=True)
for n in ['profile','detail']:shutil.copy2(w/(n+'.jpg'),swordpath/(n+'.jpg'))
blade.update(summary='开场梦境专用。双刃开锋，青钢剑脊向剑尖渐收，旧铜云纹护手、深色交叉缠柄和短青穗。前后脚顺着中脊站。与卧房木剑、后期铁剑分开。',evidence='造型待审。两张白模图直接取自本次动作工程，供核对长度与轮廓。材质、纹理和人像留待动作确认后处理。',images=[newimg('梦中飞剑 · 整剑白模',swordpath/'profile.jpg'),newimg('铜格与缠柄 · 局部白模',swordpath/'detail.jpg')])
get(book,'c40')['summary']+=' 她凭空飞行，抬手发力。只有攻击越过逍遥，鬼婆始终在后方，脚下没有剑或其他载具。'
get(book,'drealm').update(summary='崖顶起跑，越过云海。崖口被击碎后从水帘钻入地下峡谷，在远高于谷底的空中连绕三道石柱，俯身过石牙，避开落石时擦上斜壁。')
bedtext='暗门齐平，机关藏在床尾内沿，木纹连贯。开门后洞中仅有一根竖直木杆。'
evidence='G001 卧房显示地板暗口。G065 柴房实录约 3.10 秒可见人物抓一根木杆攀爬。内藏木舌是本次改编设计。'
get(book,'wedge').update(name='床尾暗扣',summary='手指沿床尾内沿摸到一小段能动的木舌，向内压，暗板一角松开。外侧只看见一整条床沿，闭合靠板下的木舌复位。',role='藏在床沿内侧',evidence=evidence,images=[newimg('实机位置 · 暗扣藏在视线下方',doorframe)])
get(book,'hatch').update(summary=bedtext+' 第一场逍遥才探头就被叫住，不下洞。',evidence=evidence,images=[newimg('上方 · 卧房地板暗口',doorframe),newimg('下方 · 柴房独杆',pole)])
roomcard=get(book,'bed')
roomcard.update(summary='床头靠西，木柜与木剑在床头，东窗下有桌案。暗门在床尾和书桌之间。'+bedtext,evidence=evidence,images=roomcard['images'][2:]+[newimg('暗口位置 · 实机',doorframe),newimg('下层木杆 · 实机',pole)])
doc=dest/'开场动作与实拍.md'
url='/episode-preview?path='+rel(reel)+'&audio=1'
anchor='/episode-preview?path='+rel(dest)
notices=[
 dict(title='这轮看哪些动作',items=['A 在第 2.5 秒看双脚落稳，第 9 秒看鬼婆抬手。她悬空追击，只有逍遥用剑。','B 在连播第 28 至 30 秒看落石和回避。先躲开，再来不及纠正，最后斜擦。','浅灰和深绿用来分辨角色。动作确认后再拍真人效果。无声分条不含字幕、音乐或标记。']),
 dict(title='真人镜头如何落地',items=['崖边从低机位跟靴子起步。人物离地后，前景松枝先掠走，远山从云隙里慢慢出现。避免摄像机始终和人贴在同一个位置。','保留湿岩反光、洞口侧逆光、发丝和布料的惯性。法术照亮袖口和石面，亮度随距离下降。镜头前水滴只留几帧。','白模只约束走位、受力和镜头。角色看定妆，山体看真实自然光空景，剑按同一把道具定材质。真人故事板只供审看。']),
 dict(title='醒来后的修订 · 等动作确认',items=[bedtext,'不挂外露插销。第一场只探头，不下洞。游戏画面分别来自 G001 卧房与 G065 柴房。旧条仍可回看。'])]
save(dest/'preview.json',dict(title=study['title'],tagline='两镜连播 · 游戏原声重剪 · 20 个动作停点。下方可看新剑和密道实机。',video=clips[0]['video'],duration=827/24,chapters=chap,items=items,notes=notices,navigation=[dict(label='同页切换故事板、参考和白模',href=url+'&view=motion')],links=[dict(label='实拍与动作说明',path=rel(doc))],images=[dict(caption=a['label'],path=a['path'])for a in blade['images']+get(book,'hatch')['images']]))


doc.write_text("""# 开场动作与实拍

**当前审看动作。两条都等导演确认，尚未提交正式生成。**

逍遥一开始能越过云海，最后连离指尖一小截的剑柄也够不着。让观众先替他捏把汗，等他够剑时再笑出来。下一镜用同一只伸出去的手接卧房。

## A · 19.50 秒，1–468 帧

崖顶的跑动先入镜。剑从后方赶上，前脚接剑、后脚压实，屈膝起飞。摄影机在崖边短暂落后，松枝擦过前景，云层下才显出深谷。回头时跟随视线找到一位银发老妪。她自己凌空飞行，肩膀送出手臂，袍摆在身后拖曳。第一道攻势擦过剑下，第二道越过逍遥击碎前方上层岩檐。他压低身形，向仅剩的水帘通道俯冲。水滴先打湿头发和衣领，稍后才掠过镜头。

## B · 14.96 秒，469–827 帧

同一方向、同一速度穿出水帘。洞口冷天光留在肩背，远处瀑布向下延伸。看见第一根石柱，压一侧脚掌，换边连续过第二和第三柱。头顶石牙逼近，先沉肩再下潜。出口将近，巨石突然落进航线，镜头升高让观众看清两条去路。逍遥避开巨石，随即反扳重心，剑尖还是斜擦进侧壁裂缝。剑停在高处，他被抛到旁边岩台，撑地缓冲，抬头，回身，踮脚。剑穗渐停，手指够空。

## 把运动和真实质感分开审

- 白模只给空间和动作时序。等这两条确认后，再给真人定妆、无人实景空镜和同一把实物剑的材质参考。真人故事板仅供人看。预演里的低面数、标识色、几何轨迹、水线和光球全部留在预演中。
- 山体要能读出岩层、树的尺度和水落下的距离。摄影机由稳定跟拍过渡到有惯性的吊臂升高。人物有速度，远山移动慢。湿发贴脸、衣摆吃风，脚掌压剑和手掌落地都要看见真实的重量。
- 一束来自天光的主光贯穿两段。水帘遮光时脸上先暗下来，进入洞内才适应暗部。施法引起衣袍、山壁的局部反光，碎石按重量先后落下。关掉霓虹轨迹、均匀轮廓光、游戏式速度线和满屏锐化。
- 用靴子踩实、鬼婆出掌、穿水、避石、剑尖卡住和伸手抓空六处对比实拍感。两镜交接单独逐帧看剑柄方向、双脚、湿衣和光向。

## 醒来后的修订

床尾的开关藏在床沿内侧。逍遥不看床脚，手沿内沿一摸一压，暗板一角松开，木纹仍与地板连着。口内只有一根竖直木杆。刚探身就被楼下叫住，将暗板放平，内扣自己复位。保留叫住他和搭白巾的节奏。卧房沿用普通拍摄准备，不做白模。

实机 G001 仅示卧房暗口，G065 的柴房录像约 3.10 秒能看见人物手足夹杆。暗扣结构是改编选择。既有成片、上一轮图文与提交凭据留作历史对照，外露铜钮、木梯、朱柄旧飞剑退出下一版参考。

## 文件

Blender 5.2 工程按 24 fps 编号。A、B 为无声单镜，连播由两条原画面直接拼接，临时声轨剪自项目内的 Pal98/3.AVI。渲染按工程的几何体与逐帧相机、物体变换输出，工作台的默认灯光与审看视频的雾、阴影、快门采样有所不同。
""",encoding='utf8')
package=reel/'opening-motion.zip'
with zipfile.ZipFile(w/'_internal/pack.tmp','w',compression=zipfile.ZIP_STORED)as z:
 for f in [w/'chase.blend',dest/'A.mp4',dest/'B.mp4',dest/'joined.mp4',w/'camera.json',doc,swordpath/'profile.jpg',swordpath/'detail.jpg']:
  z.write(f,f.name)
(w/'_internal/pack.tmp').replace(package)
studies=[reel,ep/'previews/abyss_review_s1_s6',ep/'previews/abyss_photo_review']
for folder in studies:
 path=folder/'audio_preview.json';a=keep(path)
 a['motionStudy']=study
 a['tagline']='开场白模待审。故事板和模型参考沿用上版，可对照动作差异。新剑、床沿暗扣与独杆按本次修订。'
 a['navigation'].insert(0,dict(label='开场白模 · 逐段与新剑',href=anchor))
 a['notes']=notices+a['notes']
 a['links'].insert(0,dict(label='动作与实拍说明',path=rel(doc)))
 if folder==reel:a.setdefault('downloads',[]).insert(0,dict(label='下载白模、原工程与剑图',file=package.name))
 for item in a['items']:
  if item.get('chapter')!='s1':continue
  name=item.get('shot')
  if name not in ['st1','st23','st24','st25','st5','st6','st19','st20','st21']:continue
  item.update(badge='上版对照',flag='note')
  item['note']=('新版动作请切换到「开场白模」。仅逍遥御剑，鬼婆悬空追击。' if name in ['st1','st23','st24','st25']else '下版藏扣在床沿内侧，齐平暗板下只留一根竖杆。')+' 这里的旧图只供对照。'
  for pack in item.get('referencePacks',[]):pack['label']='上版记录'
 compact(path,a);assert path.stat().st_size<1000000
conf=keep(nav)
for target,data in [(cc,book),(nav,conf)]:
 entries=data['scenePreviews'];link=next(x for x in entries if x['id']=='s1-s1')
 entries.remove(link);link.clear();link.update(id='s1-s1',title='S1 · 开场白模 · 两镜连播与剑图',path=rel(dest),part='ep01')
 s1=next(x for x in entries if x['id']=='s1');s1.update(title='S1 · 木头剑 · 双版预览与白模')
 entries.insert(entries.index(s1)+1,link)
 compact(target,data)
assert read(nav)['scenePreviews']==read(cc)['scenePreviews']
save(w/'review.json',dict(state='awaiting_director',scene='s1',purpose='开场动作审看',submitted=False,episode=rel(ep),pack=rel(package),hashes=qc['sha'],text=rel(doc),motion_only=['opening_A','opening_B'],not_for_new_shoot=[rel(pin),rel(door),rel(flat),get(keep(cc),'skyblade')['images'][0]['path']],previous_cut='s1_abyss_cut',next='待用户确认当前版本后再准备真人实拍质感参考。'))
print(rel(dest),qc['same_decoded_frame_count'],len(items),package.stat().st_size)

