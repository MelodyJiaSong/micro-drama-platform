from inventory import *
sys.path.insert(0,str(Path.cwd()))
from tools import scene_review as sr
vfolder=p/'ep03_lotus_take139'
cut=read(vfolder/'preview.json');checked=read(u/'verified.json')
assert checked['sha256']==cut['sha256']==sha(cut['video'])
captures=read(u/'links.json');policy=read(e/'_internal/reference_use.json')
historic=read(p/'ep03_lotus_take115/preview.json')
original={g['id']:g for g in historic['seedance']['groups']}
stages={k:sr.Scene(d.name,e.name,k)for k in ['s34','s35','s36','s37']}
titles=dict(s34='试叶与第一锤',s35='赶路与白影',s36='停手、换叶与第五锤',s37='最后一击与过桥')
meta={k:dict(title='EP3 试剪 139 · '+title,name=next(c['title'].split(' · ')[-1]for c in cut['chapters']if c['id']==k),storyboard=vfolder.name,before=ref.name,after=vfolder.name,issues=[])for k,title in titles.items()}
def prior(n):
 r=sources[n];g=cgrp[n]
 assert sha(r['video'])==r['sha256']and g['id']==r['group']
 return r['video'],g
def material(key,role):
 if isinstance(key,int):video,g=prior(key)
 else:video=(i/'lotus_take115'/key/'original.mp4').as_posix();g=original[key]
 assert sha(g['promptPath'])==g['promptSha256']and Path(video).is_file()
 refs=copy.deepcopy(g['inputs'])
 for f in refs:
  if f['kind']!='audio':
   v=policy['allowed'].get(f['sha256'])
   if v:f.update(referenceUse='generation-reference',purpose=v[0])
   elif f['sha256']in policy['review']:f.update(referenceUse='preview-only',purpose='blocking')
   else:f.update(referenceUse='preview-only',purpose='design',archiveOnly=True)
 return dict(role=role,referenceUse='preview-only',purpose='comparison',label=g['id']+' · 历史原条',model=cur['seedance']['model'],spec=f"{g['seconds']} 秒 · 720p · 16:9",video=video,prompt=g['promptPath'],refs=refs)
def issue(uid,anchors,problem,solution,removed,used,why,control,after,*,category='motion',who='review',check=None):
 ns=anchors if isinstance(anchors,list)else [anchors]
 c=clips[ns[0]-1]['chapter'];assert all(n in R and clips[n-1]['key']==R[n]['key']and clips[n-1]['chapter']==c for n in ns)
 previous=stages[c].latest.get(uid)
 an=copy.deepcopy(previous['analysis'])if previous else {}
 if previous:who=previous['origin']
 how='原条首尾逐帧比对，接上动作前后各一镜。看人物先得到什么信息，再看视线、表情、手上物件和身体重心是否接得上。'
 tech='检查历史上传的原件摘要，剔除仅供审看的位置图、灰模和粗糙空景。仅给模型提供获核准的实景与当镜需要的人物和道具。'
 common='沿用现有检查'
 evidence='134B 的 '+ '、'.join(label(n) for n in ns+removed)+'。'
 for a in removed:
  evidence+=' '+label(a)+' 原位置 '+display(ct[a-1][0])+'。'
 if previous:
  evidence+=' 前次依据见 '+stages[c].codes[uid]+' 的历史轮。'
 if category=='visual':
  rationale='TC-0007 可按摘要拦截仅预览图。TC-0068 针对定位色块，不能据此认定水面、石台和人物已经协调。场景质感需按实拍尺度复查，暂不增加跨剧用例。'
  risk='旧条生成时的参考与今天的准入不同。'
  prevention=tech
  pre='可以检查输入的用途和画面质感。素材合规仍需另看片。'
 else:
  rationale='TC-0007 检查文件用途，TC-0068 检查定位色块。两者都不判断人物意图。反应时长和是否允许跳接依剧情而变，保留在本剧复查。'
  risk='上一版按单镜筛选，镜头合起来才出现这一处问题。'
  prevention=how
  pre='分镜和有声预演能核对动作、目标、信息先后和接点。眼神、重心和细部形变仍需看回片。'
 if check:pre=check
 oldcause=an.get('cause','')
 if category=='visual'and previous and oldcause and oldcause!=why:why=oldcause+' '+why
 an.update(cause=why,precheck=pre,miss=risk+control,prevention=prevention+' '+control,decision=common,rationale=rationale,evidence=evidence,postcheck=after,postEvidence='139 · '+cut['sha256'][:12]+' · '+display(loc(ns[0]))+'。正片与试听音频同源，旧参考只供回看。当前剪辑等观众确认，不代表新一批生成资格。')
 mm=[material(x,y)for x,y in used]
 meta[c]['issues'].append(dict(id=uid,origin=who,shots=[R[n]['key']for n in ns],removedShots=[clips[n-1]['key'] for n in removed],problem=problem,solution=solution,state='noted',analysis=an,materials=mm))
def old(*ids):return [(x,'134B · '+label(x))for x in ids]
def same(*ids):return [(x,'两版共用 · '+label(x)) for x in ids]
def new(*ids):return [(x,'139 · 换用原条')for x in ids]
def visual(*a,**kw):issue(*a,category='visual',**kw)
visual('lotus_st12_plate',14,'ST12 的铜叶像悬空圆盘，池水贴着叶缘打转。','换成逍遥在台边蹲下的镜头。接花瓣落在叶上的局部，再看靴尖。',[],old(14)+new('S34-G02-2'),'139 选同一场的另一条，取原条帧 1–50。','看水线能否托住叶片，确认叶片与石台之间有距离。','保留铜色与水面反光。蹲身时能看清脚落在石台上。')
visual('lotus_st13_step',15,'ST13 的脚像直接踩在一块贴图上。','同条侧上方机位重新取靴尖与叶缘的近景，接前一镜花瓣的位置。',[],old(15)+new('S34-G02-2'),'旧条的叶片和台沿体积感弱。','观察台边支撑点和脚底接触影，前后两镜同看。','原条帧 52–80。后一镜的双靴离开台边，保留上叶后身体摇晃。')
issue('lotus_trial_weight',[13,14,15,16],'脚下没有反应，他却长时间抬头看天，随后一步就踏了出去。','缩短抬眼，切到蹲下试叶。接脚从石台迈上铜叶，再切回上身失衡。去掉原条后面多出的一条叶路。',[],same(13,16)+old(14,15)+new('S34-G02-2'),'ST11 的眼神落点比下一镜的叶片高，ST14 的起步方向又和前镜不同。','让低处的叶片先引起注意，区分试踩和站稳。','ST11 从 59 帧收至 11 帧。ST14 将本条的靴子和人合在同场空台上。蹲下到起身仍有省略，重点看重心和手臂边缘。',who='review')
issue('lotus_petal_track',[15,16,18,19,21],'靴尖靠近叶缘时，叶心有一片白花瓣。站上去后花瓣不见，像是换了另一片叶子。','取同条第 72 帧的花瓣，跟随叶心的角度和位置移动。石柱经过时按遮挡裁切。',[],new('S34-G02-2')+same(16,18,19,21),'替换试叶原条后，后续几条的叶心没有相同的花瓣。','逐帧看鞋与花瓣、柱边和叶心，留意尺度、边缘发亮和遮挡。','仅在叶心可见期间加入该花瓣。柱子完全遮挡期间保留原帧。花瓣贴叶，叶片自身仍偏硬。')
issue('lotus_st22_landing',[21,22],'褐叶刚靠岸，逍遥已走到另一侧的石像旁，看不到他如何踏上台。','缩短在叶上站着等的部分，留到石边，切石武士近景再见人已上台。',[],same(21,22),'前镜站姿与后镜上台走动之间缺一段抬脚落脚。','看靠岸位置与脚离开叶片的先后，核对切回时石像、人和台面的相对位置。','石像近景 28 帧给登台留出时间。跨步发生在画外，仍缺正面拍到的连续接触。')
visual('lotus_st22_scale',22,'重拍原条中人快和石像一样高。靠近以后，后面的锤击画面又把石像放大。','重拍原条只用于前 28 帧的石像局部。其后 31 帧沿用已校正身高差和抬头时机的版本。',[],same(22),'剪近景后必须检查接回的是哪一段，原条没有后续的比例校正。','对照校正版每帧解码数据，再看人脚与地面的接触。','编码前的 31 帧与 134B 第 1108 至 1138 帧完全相同。没有把人物原比例带回。')
issue('lotus_first_fall',[25,26],'石像从底座倒下，镜头下方未继续出现同样的底座。水响刚起来就切走。','先跟石像上半身裂开，再切堤边落水，把水声带到下一尊。',[],same(25,26)+new('S34-G04-2'),'上台、落锤和倒下跨了几个景别，台面细节没有拍齐，声音又随画面硬切。','核对石裙下摆、堤沿位置以及水花和声音的尾部。','保留 42 帧上半身和 14 帧溅水。原声多留 9 帧渐弱。相邻画面同样裁近，已消除原条切远景造成的单帧闪跳。近处没有补出完整底座。')
visual('lotus_st20_top',21,'ST20 的俯拍像把白柱放在磨砂板上。','略去重复交代，褐叶启动后直接靠岸。',[20],old(20)+same(19,21),'高机位和短柱让水道显得很小。','若另拍，先用对岸和水雾建立纵深，再审远景中的人物比例。','ST20 已移除。用 ST21 定位两版接点。')
visual('lotus_st23_hammer',[23,24,25],'ST23–25 的柱子、石甲和水面换了质感，锤子的位置也跳变。','改用仰望、从包边取锤、锤落石甲三段。把回忆里的六尊嘱咐留在取锤时。',[],old(23,24,25)+new('S34-G04-1','S34-G04-2')+[(23,'138 沿用该段声音，画面另选')],'原先多条单独拍，背景材质与锤的位置一并变化。','同时核对手、锤头、石膝与水面，试剪切掉松手的尾部。','出锤和石甲开裂用同一条。落锤后先收近石甲，再接落水。六尊嘱咐延续到 ST24，没接回莲子段。')
issue('lotus_first_eyeline',[22,23,24,25],'逍遥面对石像先转向了另一边，挥锤前又有一拍抬腿定住。','ST22 在靠岸和登台之间插石武士近景，身体转开前切到仰视。取锤后切到石武士的脸，再接双手挥锤。',[],same(22)+old(23,24,25)+new('S34-G04-1','S34-G04-2'),'走近的后半截转向画外，下一近景重新面向石像。','对齐目标方向和握锤顺序，在走近、取锤、接触三个时刻逐拍对比。','取重拍 ST22 原条帧 0 至 27 单看石像，人物入画接 134B 帧 1108 至 1138。取锤是低位近景，调整握法发生在石像侧脸的 18 帧内，第一尊的溅水声延续至下一站。',who='review')
visual('lotus_st12_garden',28,'第二尊所在堤岸偏绿，周围短柱和大叶仍显拥挤。','第一尊溅水后直接到林边第二尊，画框收紧到人与石像。第二尊落石时转向水路，省掉最后一段持锤定姿。',[],same(28)+[('S35-G02-2','审过未采用 · 角色未出击石像便倒')],'旧备选里人物一直垂手，石像自行倒下。','先确认有击打，再看尺度和植被能否连到下一堤。','ST12 由 81 帧收至 65 帧。取中间 768 × 432 区域，周围短柱变少，青叶仍然偏大，落水接林边有省略。')
visual('lotus_st15_dike',27,'ST15 的折堤和柱子像沙盘。ST9 之后切到林间，容易把对岸那一尊认错。','删 ST15，第二尊之后再看 ST9，沿水面望见第三尊。',[29],old(29)+same(27,28),'折堤全景把远像与脚下碎石并列，三处地点难以区分。','连看树下的碎石、褐叶上的双脚和堤尾的石像。','ST15 的 43 帧全部移除。ST9 现在排在 ST12 后，沿用原镜号便于追溯。')
issue('lotus_reflection_early',32,'先给完整的白像倒影，观众已经认出来了，逍遥却像没看见，仍然举锤。','只留水面的淡影。第三尊倒下后他赶到下一座，举锤才停。',[33],same(32)+new('S36-G01-1','S36-G01-2'),'ST23 的倒影先揭露了下一场才要认出的身份。','用第一眼可辨的画面逐帧确认人物知道多少。','ST21 留 34 帧。去掉 ST23 的 72 帧。到下一场看见白袍，转向石刻，最后才看见面容。',who='review')

issue('lotus_first_surprise',[6,7,8],'第一次踩叶时两臂先举开又突然垂下，睁眼惊讶的表情拖到了整句末尾。','先切背影和反应，再把后半句留给靴子重新试压，背面镜头镜像以对齐挎包。',[],same(4,6,7,8),'惊讶过后没有及时放松，反打时两条肩带的方向也不一致。','以接触、发现没沉、再试一次为三个节点，比对眼睛和双臂。','原 45 帧脸部反应只留 21 帧。后半句仍是同一次录音，起步时肩膀和脚的姿势仍需复核。')
issue('lotus_hit_look',[30,31],'第三尊被击中时逍遥看向镜头，石像入水后还在保持发力的姿势。','保留蓄力，挥到石甲时切成受力点的特写。水花升起就走。',[],same(30,31),'旧近景的视线偏离了锤头，前几锤又都有相似的停手。','逐帧看锤头接触、离手和石像倾倒，角色的视线要跟着落点走。','近景取原帧 1566–1578 右侧。倒像留 22 帧，接到白影。原眼神没有在特写中出现。')
visual('lotus_st1_approach',[34,35],'白像前的路像拼起来的石块，镜头切开后举锤位置和人像大小都跳了。','换用同一条，从赶到白像前连续看到锤子举到半空。',[],old(34,35)+new('S36-G01-1'),'分开的两条使用了不同的路面和距离。','在衣摆、脚下和锤头停住的位置核人物比例。','原条第 9 至 35 帧举锤，座铭之后接第 36 至 69 帧抬眼。眼睛、前臂和锤在同一画面中。')
visual('lotus_st6_return',36,'认出菩萨后又切到不协调的墙面和朝镜头用力的表情。','撤下回头那条画面，改看座铭和向上的白像，台词落在白像和垂下的锤头上，省去嘴唇可见却不说话的侧脸。',[37],old(37)+new('S36-G01-2')+same(36),'原条把回话与换手拍在一块，眼神和手势显得过重。','让声音落在身份揭晓时，核对是不是还像要挥第二锤。','撤下 ST6 画面，保留原台词。先见白衣，再见座铭和白像。录音起点标记在切白像后 5 帧，末尾用同场放锤的局部。')
issue('lotus_pause_gaze',[34,35,36],'上一版在已经能认出菩萨时还要举锤，随后正对镜头发狠。','跑到像前，他顺势举锤，认出白衣后停住。先看座铭，抬眼看清白像，才把锤子放低。',[],old(34,35,37)+same(36)+new('S36-G01-1','S36-G01-2'),'把识别身份的线索放得太早，停手的前因与脸上的反应没有连起来。','看锤头何时停止、眼神何时抬起，分开判断白衣和座下文字。','举锤和迟疑来自同一次表演。座铭 52 帧，抬眼 34 帧。切到白像后原声才起，再用 16 帧锤头落出画面。握法变化仍在画外。')
visual('lotus_st17_rubble',40,'第四尊之后地面变成方块堆，接着像往空水面迈步。','删掉台面方块和向外扑出的两镜，保留第四尊崩开到手腕卸力。',[41,42],same(40)+old(41,42),'旧条用硬边方块代替了落石，破碎前后没有相同的轮廓。','比对残块形状、平台与脚底接触点。','两镜全部移除。第四尊改为近景，并省略上台的过程。')
issue('lotus_fourth_size',40,'第一尊与第四尊的左下花、远山和柱子几乎重合。第四尊前人物还从叶上跳到了台上。','略去第二条同机位远景，乘叶接近后切近景看崩裂。',[],same(38,40)+old(39),'旧 ST12 有两次同号记录，最后 19 帧与下一镜几乎同角度，却换了立足点。','核对到岸前和出锤时台沿是否仍在画面同一位置。','删除重复的 M045，保留原 ST12 的 S36-G03-1。M046 用 832×468 的局部，把花和平台全景让出画面。')
visual('lotus_st20_route',44,'台边的叶片像铺在同一平面上，跳出时不清楚落点。','移除远处起跳，从铜叶上的第一步切入。',[43],old(43)+same(44),'空台和第一片叶之间没有可信的支撑点。','先看到承重面，再看身体重心转过去。','起跳前的空台撤下，人从铜叶出发。前两步看脚，最后一步右手带锤。')
visual('lotus_st23_landing',46,'落到褐叶时人手里突然多了锤，水里有硬边方块，绿叶像塑料。','撤下 M052。先跟靴子经过两片青叶，俯拍落到褐叶时，把本剧 P12 锤子接回原有的右手。',[],old(46)+new('S36-G04-1'),'旧落脚镜与前面换叶不是同一条。','核对每一步的手、脚、叶形和次序。','脚步与落脚都出自 S36-G04-1，右手带锤共 23 帧。画面避开了白柱，两片青叶仍很规则，远处握持细节有限。')
visual('lotus_st25_chain',47,'一串橙色圆盘和整齐的几何石块占满身后水面。','切到第五尊前的同场近景，锤从腿侧提起。',[],old(47)+new('S36-G04-2'),'前后镜的岸线、柱数和叶片形状不同。','对照人物和石像比例，逐格检查远处杂块有没有抢眼。','上一镜右手已经有锤，落脚后切到另一座石台再挥锤。两地之间的路程仍有省略。')
issue('lotus_hammer_route',[44,45,46,47],'换叶时锤的有无、起跳和落地时机没有接上。','同一条依次落在两片青叶、褐叶。前两步只见靴子，落到铜叶时右手带锤。随后切到第五尊前提锤。',[],same(44,45)+old(46,47)+new('S36-G04-2'),'旧镜在半空中换了道具状态，人物也突然改为大步冲刺。','如需重拍，从上一尊收锤开始交代去向，直到再次提锤，包含完整落脚。','换叶 71 帧，前两步以脚为主。落到铜叶的 23 帧按右手位置合成 P12。第四尊离台到上叶、褐叶到下一座石台仍有省略。')
visual('lotus_st28_blocks',49,'第五尊碎成几个尺寸相同的方块。直接剪掉又看不清这尊到底有没有倒下。','弃用原画面，取 M046 中没有人的石裙碎落局部，翻转方向接到第五锤。',[],old(49)+[(40,'139 · 借第四尊局部，原条第 22 至 37 帧')],'方块不能表现石裙崩开。缺少受力到碎落的结果会让观众少数一尊。','核对冲击方向、碎石形状以及开裂后有没有落地，另查是否认出借镜。','16 帧局部特写，接原碎石声。借镜保留了类似石台和柱子，需审看有无重复感。')
issue('lotus_fifth_reaction',[48,49,50,51],'上一锤只崩掉一角，他就对前方发怔。说剩最后一尊时不易看出他为何担心。','先让碎石落下，听着碎响低头，切锤柄裂纹，再抬眼看向最后一尊。',[],same(48,50,51)+old(49)+[(40,'139 · 第五尊落石借用此条')],'裂纹在远景左下，人物视线和石像会把注意力分走。','先验击中到崩落，再验低头与锤柄、抬头与远像。','ST30 删去开头直盯前方的 20 帧，ST31 开头 19 帧取锤柄近景。原台词整句保留。')
visual('lotus_st5_borrow',56,'最后一击后背景的柱子和叶片突然变成粗糙的模型。','从原条保留石像倾倒、碎裂和飞溅。用后面同场的雾湖替换水面远景。',[],old(56)+[(57,'139 · 同场水面与雾气')],'原结尾借镜的水面、柱子和叶片与紧接着的空湖不一致。','核水线、倒下时的边缘和飞沫，切换前后湖面远近要接得上。','换景使用 35 帧。倒像和碎裂本身仍为旧原条。')
visual('lotus_st12_return',[57,59],'乘叶返回时人长时间站在两排柱子之间，水面和柱子显得扁平。','删去 ST12。看懂座铭后抬眼，接回到原处的四块砖。',[58],same(57,59)+old(58)+new('S36-G01-2'),'静止背影不能交代人物为何移动。身后的柱子还过分规整。','先看水面是否有反应，再看人物用什么线索决定回头。','移除整条 ST12，不保留铜叶上原地踏步的过渡。回程中段省略。')
issue('lotus_remembers_way',[57,59],'最后一尊倒下，他看着空湖，下一镜已在回程。为什么回去不够清楚。','先给他低头和无路的水面，闪回「回头是岸」四字，接抬起的眼神和曾经踏过的那座石台。',[58],same(57,59)+old(58)+new('S36-G01-2'),'原镜开头因石块像方盒被剪掉，同时失去了失望和思考的反应。','先看反应再看行动，查刻字能不能第一次就看懂，并核实没把删掉的支线带回来。','ST9 依次是低头 13 帧、空水面 25 帧、刻字 36 帧和抬眼 23 帧。之后直接接先前的石台。')
issue('lotus_white_tile',[59,60,61],'未上台时反复亮灯，到切近景两脚已经在砖上。','取回原条下叶登台的 34 帧，中央沿用旧版白光。插入亮砖近景，给走到中心留出时间。',[],same(59,60,61),'起步不完整，转金前又等了太多拍。','核对方砖白光、靴底接触和转金先后。','第 146 到 179 帧来自 S37-G05。双脚已从叶上移到石台，白光近景占 14 帧，金光留到下一镜。走过外圈的部分留在画外。')
issue('lotus_bridge_exit',[64,65],'在桥上跑了几步后又回到桥头站着。','先在桥头踩稳，再切人已经跑到桥上，接着跑入桃林。进桃林先低头辨字，闻声再看远桥。',[66],same(64,65)+old(66),'原片把早先的站定镜接回奔跑之后。','跨场逐步核对速度、朝向、脚下位置与停步理由。','ST32 已去掉。桥头双靴 10 帧，跑动声音提早 4 帧。念字后回头才切远桥，23 帧之后回背影。远桥仍偏虚。')

issue('lotus_green_onto_stone',[10,12],'他还踩着青叶，登台俯拍却像从褐叶上来。下一次又蹲下试褐叶，踩过哪一种不容易看懂。','舍去接岸处变成褐叶的俯拍，从青叶抬脚直接接靴底踩砖。',[11],same(10,12)+old(11),'上下两镜之间换了叶子颜色，也让试探褐叶显得多余。','连续看脚下接触，确认先走青叶，褐叶靠岸后才第一次试它。','原 ST9 的 23 帧已移除。落在砖上的脚和暗格保留。')

issue('lotus_leaf_look',[17,18,19],'转头看身后的台，下一镜已经低下头。乘叶的惊讶和叶子离岸隔得远。','从身体转向直接切靴子与叶缘，短 20 帧接柱后转身说话。',[],same(17,18,19),'多给了 20 帧俯拍，还把他的头压在了动作刚开始的位置。','逐帧看脖颈和视线，核对台词不能和可辨的嘴形拆开。','保留 M020C 全部 89 帧与原声同步。前镜缩短，未把可见说话动作单独和声音错开。')
issue('lotus_last_grip',[54,55,56],'最后一锤落下时，木柄断裂和石甲飞散挤在一起，第一眼容易只看见石像倒下。','先把锤头和紧张的眉眼放在一起。接触后切手里的断柄和飞起的木屑，再给石像与水花。',[],same(54,55,56)+[(57,'139 · 湖面来自同场后镜')],'原来全景里木屑比石屑小，手上的动作太小。','对比发力前视线、双手握法、受力点和断裂结果，避免把画外情绪当作已出现。','举锤前 30 帧收近，最后一击后 28 帧取锤柄局部。没有补拍眼睛看裂纹的动作。')
if __name__=='__main__':
 for c,r in stages.items():
  keys=list(dict.fromkeys(key for j in meta[c]['issues'] for key in j['shots']))
  oldAnchors=r.preview(ref.name,keys);newAnchors=r.preview(vfolder.name,keys)
  assert newAnchors['sha256']==checked['sha256']
  assert oldAnchors['sha256']==cur['sha256']
  assert r.storyboard(vfolder.name)['sha256']==checked['audioSha256']
  for j in meta[c]['issues']:
   for obj in j['materials']:
    assert Path(obj['video']).is_file()
    for ref1 in obj['refs']:assert ref1['sha256']==sha(ref1['path'])
  print(c,len(r.rounds),len(meta[c]['issues']),len(keys))
 print('prepared only',sum(len(x['issues'])for x in meta.values()))
