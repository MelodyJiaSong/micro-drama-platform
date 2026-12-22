"""Build the review draft from authored scene/shot data; no media generation here."""
from pathlib import Path
import json, hashlib

ROOT = Path(__file__).resolve().parents[3]
DRAMA = ROOT / 'ai_videos/tonghuo_doushi_wo'
EP = DRAMA / 'episodes/ep01'

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding='utf-8')

def dump(path, value):
    write(path, json.dumps(value, ensure_ascii=False, indent=2)+'\n')

# id, title, duration, cast, action, dialogue, framing, image description
SCENES = [
('s1','四个人，一张脸','地下保管库前厅','认清同一张脸的四种状态，建立同伙带来的危险。',[
('st1','没受伤的我',6,['c1'],'周野钻进地下前厅，身后的入口闸门自动落锁。他放下工具袋，按下雇主交给他的圆形借时器。墙边有货梯，货梯旁的检修梯通向楼上；他扫过这两条路线。','','架设相机；全景，前厅、货梯与检修梯同框，缓慢向前推。','Wide shot: one clean short-haired East Asian male burglar in an olive bomber jacket enters a concrete basement vault lobby. Freight lift and a fixed maintenance ladder stand visibly side by side at screen right. Orange ceiling practicals, teal shadows.'),
('st2','先回来的是伤口',8,['c1','c2'],'借时器亮起，另一个周野跌落在地，左前臂的袖子已经割开，右手按着伤处。周野蹲下扶他的右肩。','五分钟我：先别碰箱子。里面有刀。','架设相机；中近景，干净的手与破开的左袖同框，固定。','Low medium shot of the same burglar twice: clean original kneels to help his identical double who grips his injured left forearm wrapped in rust-red fabric. Only a small dark stain, non-graphic. A compact amber circular device glows on the floor.'),
('st3','附赠一名警察',10,['c1','c2','c3','c5'],'又一个周野落地，右手被铐在一名女警的左手上。女警扶墙站稳，看见两个相同的人，立刻把他们全部纳入视线。','十分钟我：先帮我把铐子打开。 / 女警：都把手放到我能看见的地方。','架设相机；中景，铐链居中，人物左右分开，固定。','A third identical olive-jacket burglar materializes beside a female Chinese police officer in dark navy uniform. A visible handcuff chain joins his right wrist to her left. Both brace from a fall. The original and red-bandaged double are behind them.'),
('st4','最后一个带着火',12,['c1','c2','c3','c4','c5'],'第四个周野从光中踉跄出来，右肩衣料焦黑，脸上只有烟灰。他迅速检查身后，再盯住墙上的摄像头。女警挡在摄像头与众人之间，护住腰侧配枪。','十五分钟我：东西拿到以后，先去找雇主。他会杀我们。','架设相机；中近景，焦肩与摄像头方向形成视线，固定。','Close medium shot of a fourth identical burglar with a scorched right shoulder on his olive jacket and soot on cheek, but intact uninjured skin. He looks up toward a visible wall CCTV camera. The police officer protects her holstered pistol.'),
('st5','原计划很省钱',14,['c1','c2','c3','c4','c5'],'四个周野在工作台两侧排开，女警退到能同时看见他们的位置。干净的周野掏出任务手机，屏上是二百万报酬的短信；他再看自己被弄脏的工具袋。','周野：我只是想找三个不用分钱的。 / 五分钟我：现在还想吗？','架设相机；正面广角中全景，四张相同的脸一眼数清，固定。','Frontal ensemble composition, exactly FOUR identical adult male faces around a metal table: clean original, red left-forearm wrap, handcuffed double, scorched right-shoulder double. One female police officer stands separately. No extra people.'),
('st6','片名落在四张脸上',10,['c1','c2','c3','c4'],'周野把手机扣下，四个人同时伸手去拿桌上唯一一卷胶带，手撞到一起。他松开，先让受伤的人拿走。此镜收尾两秒留给片名后期叠加。','','架设相机；桌面俯拍，四只右手与一卷胶带；固定。','Overhead storyboard close-up of four right hands in matching olive sleeves reaching for one roll of tape on a metal table; one left forearm with rust-red wrap rests at the edge. Leave clean dark negative space at top for later title compositing, do not draw text.'),
]),
('s2','把坏消息说完','地下前厅工作台','把所有已知危险摊开；用一条规则解释不同未来，明确队伍各自的目标。',[
('st1','他们不是同一条未来',16,['c1','c2','c3','c4','c5'],'周野翻出借时器的说明卡，指向三个分叉箭头。女警戴着铐的一侧留在桌边，用另一手尝试电台；没有信号。其余人边听边给伤臂加压、擦烟灰、整理工具。','周野：只能用一次。借来的是三种未来，不是同一条路。 / 女警：来了还能改主意？ / 周野：能。人来了就留下，不会自动消失。','架设相机；中景，说明卡放前景，人物手上有活，固定。','A clean original burglar points at a paper card bearing only three simple branching arrows, no words. His three doubles work around the table while a female officer tests her radio. The red-bandaged double tapes his arm; scorched double wipes cheek soot.'),
('st2','五分钟的刀口',16,['c1','c2'],'五分钟我用桌上的折叠刀模拟箱内弹片的方向，在袖口比出切口位置；周野把一块金属挡板从工具袋中抽出，横放在箱子示意图前。','五分钟我：我开箱时，左边弹出一片刀。别用手接。 / 周野：用这个挡。','架设相机；近景，受伤左袖、右手与金属挡板清晰，固定。','Detail close-up: red-wrapped left forearm beside a small sketch of a black case. A clean hand places a flat steel guard plate beside the sketch. Focus on visible practical objects, no readable writing, no weapon instructions.'),
('st3','十分钟的警报',12,['c3','c5','c1'],'十分钟我指向货梯边的门磁，再抬起铐链。女警用钥匙解开两人的手铐，保留钥匙与铐子，检查他们没有趁机移动。','十分钟我：我拿箱子走货梯，警报响了。她抓着我，一起过来了。 / 女警：这座保管库，我已经查了三个月。','架设相机；中景，女警的解铐动作与货梯门磁处于同一方向，固定。','Female police officer calmly unlocks the cuff joining herself and the identical burglar, the freight lift sensor visible behind them. Another double watches with tools in hand. No confrontation pose.'),
('st4','十五分钟的焚毁',12,['c4','c1','c5'],'十五分钟我把焦黑右肩转给众人看，又指向货梯旁的检修梯和上方锁住的不透明口盖。他亲眼见过雇主持枪守在口盖旁；他拍了拍烧空的口袋，检查原版工具袋里的撬具。','十五分钟我：他有枪，口盖就在他脚边。当时工具包在火里，我打不开。','架设相机；中全景，以焦肩为前景、检修梯为背景，轻微上摇至不透明口盖。','Scorched-shoulder double points toward a clearly established vertical maintenance ladder beside the lift. At its top is a closed opaque locked access hatch beneath a glass-walled control room. Female officer listens in profile.'),
('st5','先确认退路',10,['c5','c1','c4'],'女警试拉入口闸门，机械锁没有松动；周野按对讲呼叫，楼上只有忙音。她回到工作台，将执法记录仪切成离线录像，对准四个人。','女警：门已经锁了。电台也不通。 / 周野：得上楼找他拿钥匙。','架设相机；入口闸门侧中景，女警试门后走回同框的工作台，固定。','Female police officer tests a firmly closed basement exit shutter with a visible mechanical lock. Clean original burglar stands beside a silent wall intercom, scorched double waits with black case. No older employer in the basement.'),
('st6','三个位置同时开门',8,['c1','c2','c3','c4','c5'],'周野展开雇主给的库门图。三个相距数米的机械操作位被圈出；他指向控制室与检修口的紧邻位置，决定先取箱换货梯放行，避免空手从持枪雇主脚边露头。他把工具分到三个自己手中，女警收好电台跟上。','周野：上面有枪。先拿箱子跟他换开门。','架设相机；桌面近景，三枚相同钥匙与三处圆圈，固定。','Overhead table detail: a simple floor diagram with three separated circular control stations, three identical brass access keys, tape, steel guard and black case outline. Four matching olive sleeves divide the tools, one navy police sleeve enters frame.'),
]),
('s3','这次一起开箱','库门与保险间','兑现未来情报的实际价值，并把偷取目标变成能追究雇主的证据。',[
('st1','同一个人分站三处',10,['c1','c2','c3','c4','c5'],'三名周野分别抵达三个操作位，确认彼此都举起钥匙。十五分钟我留在中间看门缝；女警站到能看见前厅和库门的位置。','','架设相机；全景，三个操作位、同脸三人及中间的第四人可数清，固定。','Symmetrical wide shot of a vault corridor with exactly three widely spaced manual key stations. Three identical men occupy the stations, a fourth scorched-jacket double waits centrally, and the female officer watches the approach. Simple readable architecture.'),
('st2','终于有用的同伙',12,['c1','c2','c3','c4'],'周野举起三根手指，逐根收回。三个操作位同时转动，厚门解锁。十五分钟我把重门推住，其余人抽出钥匙依次进入。','周野：三，二，一。','架设相机；门侧中全景，三个同步转动动作和开启的门同框，固定。','Three identical men turn separated vault keys simultaneously while the scorched-shoulder fourth double braces the heavy door. Freeze at first movement, clear physical contact and spatial logic, dramatic orange light spilling from the door.'),
('st3','不再用胳膊试刀',14,['c1','c2','c5'],'黑箱置于操作台。周野站在右侧，把挡板竖在左边；五分钟我从安全距离指明刀口。周野掀开一条缝，弹片击在挡板上。女警立即用证物袋接住弹出的金属片。','五分钟我：就是左边。 / 周野：这回知道了。','架设相机；侧面近景，箱盖初开、挡板和左侧空出的手位，固定。','Side close-up: original burglar opens a matte black case behind a protective steel plate. Red-bandaged double points from a safe distance; female officer holds an evidence bag. A small metal fragment hits the guard, no blood, no elaborate weapon mechanics.'),
('st4','钱只是诱饵',14,['c1','c2','c3','c4','c5'],'箱盖打开，上层只有几叠钞票，下面嵌着唯一一块硬盘。女警取出随身的通缉资料照片，对照硬盘壳上的三角缺口。周野翻开任务短信，第一次把手机远离自己。','女警：这是顾绍安公司的原始账本。我们一直在找。 / 周野：他雇我来偷自己的罪证？','架设相机；箱内近景，少量现金、硬盘独特缺角与资料照片，固定。','Open matte black case on a steel table, a few stacks of currency on top and a single silver hard drive with a distinct triangular corner notch below. Female officer compares it to a small reference photo. No legible writing.'),
('st5','楼上的主人',14,['c6'],'楼上玻璃控制室，顾绍安放大摄像头画面，确认警方已看到硬盘。他取下颈上的黄铜总控钥匙，插进焚毁控制台；另一手从抽屉拿枪。','顾绍安（对讲机）：只拿芯片。让警察把手拿开。','架设相机；中景，总控钥匙、对讲机与监控画面同框，固定。','A distinct older Chinese man in a charcoal suit inside an elevated glass control room, brass master key on a short neck chain inserted in a console. His other hand reaches into a desk drawer containing a compact pistol. CCTV images below are small and indistinct.'),
('st6','焚毁开始',14,['c1','c2','c3','c4','c5'],'早已关闭的入口闸门上亮起焚毁警灯。库房两侧的紧急延迟拉杆旁，红色警示灯开始闪烁。女警快步读应急图示，周野查看警示条；十五分钟我抓起箱子，转身面对楼上的玻璃。','顾绍安（对讲机）：把账本交上来。否则谁也别走。','架设相机；广角全景，已经关闭的闸门、左右拉杆和货梯都在画面中，固定。','Wide basement view: heavy shutter is already closed, two separated red emergency hold levers flank the wall, a red warning bar WITHOUT ANY DIGITS glows, freight lift remains visible. Four identical burglars and one policewoman react while moving toward practical controls.'),
]),
('s4','他决定只救自己','地下前厅／货梯盲区','用雇主的单人交易逼主角选择；把反击所需的换衣和梯路完整给观众看见。',[
('st1','他们的死也算',14,['c4','c1','c5'],'十五分钟我抓住周野的衣领，拉他看向焦肩。周野看着那个自己发抖的手，替他把领子放开；女警用肩膀顶住闸门，确认打不开后退回。','十五分钟我：我就是这样烧出来的。我不会再待在这儿。 / 周野：这次都出去。','架设相机；中近景，焦肩、两张脸和松开衣领的手，固定。','Two identical faces in tense close medium composition. The soot-marked double grips the clean original olive jacket lapel; original gently removes that hand. Scorched right shoulder is clearly visible; no melodramatic facial distortion.'),
('st2','两个位置都不能松',16,['c2','c3','c5'],'女警读完墙上的应急图示，和十分钟我分别拉住两侧的机械延迟杆，红灯由快闪变慢闪。五分钟我移到她身旁，准备用好手接替；他试握后点头。','女警：两边都拉住，只能拖时间。 / 五分钟我：你松手。我这只手还能用。','架设相机；全景，两根拉杆分居左右；女警交接前确认对方握稳，固定。','Wide shot with two separated red emergency levers: handcuff-marked double holds the right one; female officer begins handing the left lever to the red-bandaged double using his healthy right hand. Keep injured left forearm protected against torso.'),
('st3','只要原来的那个',14,['c1','c4','c5'],'摄像头转向干净的周野。对讲机里，雇主指定他乘货梯上楼；周野看一眼地上的三件备用工具，向摄像头举起黑箱。','顾绍安（对讲机）：没受伤的那个上来。钱照付。其他人留下。 / 周野：把货梯打开。','架设相机；监控视角来源明确；高角度中景，周野举箱面对镜头，固定。','High CCTV angle of clean original holding black case up toward wall camera, soot-marked double beside him, navy policewoman behind. Camera housing is visible at top edge, deliberately poor coverage behind the freight lift pier.'),
('st4','摄像头看不见的地方',14,['c1','c4','c5'],'周野与十五分钟我拎着箱子退进货梯侧柱后；墙上的摄像头视线被整根立柱挡住。女警靠柱外观察摄像头，手里握着取下来的记录仪。周野举起自己带来的小撬具，说明两条路线。','周野：你穿我的外套上楼，拖住他。我走梯子。 / 十五分钟我：盖子锁着。 / 周野：我带了工具。','架设相机；侧面全景，柱、摄像头视线、货梯与检修梯空间关系清楚，固定。','Side wide staging diagram rendered as cinematic sketch: massive concrete pier visibly occludes wall CCTV line of sight. Two identical men and policewoman stand behind pier, freight lift to their right and maintenance ladder beyond. No diagram arrows or text.'),
('st5','把自己换给自己',14,['c1','c4','c5'],'十五分钟我脱下焦肩外套，用干净内衬擦掉脸上烟灰，穿上周野的完整外套。周野穿上焦肩外套，取出自己的小撬具。女警把正在录像的记录仪夹进黑箱开口处，镜头露出，衣服和箱子交接都拍清。','女警：镜头别挡住。录到以后，先放下他的枪。','架设相机；中景，换衣三件事按顺序在一个连续画面发生，固定。','Behind concrete pier, original and soot double exchange olive bomber jackets. Original now wears scorched right-shoulder jacket; future double has clean jacket and wipes soot from his intact cheek. Policewoman clips tiny green-lit body camera into the black case rim, lens exposed.'),
('st6','一个上楼，一个爬梯',16,['c1','c4','c5','c2','c3'],'假扮干净周野的十五分钟我乘货梯上升，箱子镜头朝外。穿焦肩外套的周野在立柱遮挡下踩上检修梯。女警回到前厅，站在两名拉杆者都能看见的位置，检查门与警示条。','周野（压低声音）：我会把口盖顶开一条缝。看到缝再动手。','架设相机；中全景，货梯上升与检修梯攀爬同框，两条路线同时建立，固定。','Split-space wide composition in one realistic environment: clean-jacket double rides freight lift with black case; visibly scorched RIGHT shoulder original climbs adjacent fixed ladder behind a thick pier. In far background red-wrapped and cuff-marked doubles maintain opposite emergency levers, policewoman monitors them.'),
]),
('s5','四个人都知道怎么骗自己','楼上控制室／检修口','靠服装误认、预先交代的路线和同时行动反制雇主；不用新增时间能力。',[
('st1','雇主选错了人',14,['c4','c6'],'货梯抵达。顾绍安持枪站在门内，让穿着干净外套的周野把箱子放在桌上；假周野照做，确保记录仪镜头正对顾绍安。他没有向对方腰间的钥匙伸手。','顾绍安：算你聪明。 / 十五分钟我：先把钱给我。','架设相机；桌侧中景，枪不正对观众，箱上露出的镜头在前景，固定。','Control room medium shot: clean-jacket identical burglar sets matte black case on desk, a tiny camera lens visible at rim facing older suited employer. Employer holds a low pistol trained at burglar torso, brass master key visible. Tense restrained blocking.'),
('st2','口盖没有打开',18,['c1'],'检修井里，焦肩周野停在口盖下。他用随身小撬具缓慢松开简易插销，始终把不透明口盖托住，没有露出脸。口盖内传来谈价声；雇主被箱前的人拖住，没有走近检修口。','十五分钟我（画外）：先转账。到账我才把手拿开。 / 顾绍安（画外）：箱子已经在我面前了。','架设相机；检修井内部近景，只有原版、工具与关闭的不透明口盖；固定。','Close view INSIDE maintenance shaft: scorched RIGHT-shoulder original burglar on last ladder rung holds a CLOSED OPAQUE metal access hatch steady while quietly loosening its simple latch with a small pry tool. No gap showing his face, no employer in frame, no view through opaque metal.'),
('st3','把话说清楚',14,['c4','c6'],'假周野看着监控上拉杆的两个自己，手掌按住箱盖，没有递交。顾绍安沿桌边逼近，要求他离开箱子。记录仪绿灯藏在箱沿下，仍无遮挡。','十五分钟我：下面三个，你准备怎么处理？ / 顾绍安：关掉延迟，烧掉。警察也一样。 / 十五分钟我：他们也是人。','架设相机；箱沿记录仪视角，中近景记录雇主与清晰说话的口部，固定。','View from small body camera on black case rim: older suited employer leans closer and speaks, pistol held low. Clean-jacket double palm stays on lid at frame edge. Background CCTV shows two separated silhouettes at red levers, no readable monitor text.'),
('st4','他见过这把枪',16,['c4','c1','c6'],'原版从井内把已经松锁的口盖顶开一条缝，假周野看见缝隙便侧身，用箱盖挡开雇主抬起的枪口。焦肩周野随即向井内拉开口盖，从口中跨出抓住雇主持枪手腕。二人同时行动；关闭口盖此前一直遮住原版。','十五分钟我：你上次就是这么举枪的。','架设相机；侧面中全景，先看见口盖缝，再看见挡枪与控腕同时发生，固定。','Side medium wide action keyframe: clean-jacket double uses black case lid to push gun arm safely aside while scorched-jacket original steps from now-open service hatch and grips employer wrist. Three bodies separated, no firing, no gore, believable contact.'),
('st5','总控钥匙',16,['c1','c4','c6'],'两名周野把雇主按在桌边，取走枪并放远。周野从他颈上解下总控钥匙，插进同一个总控台，把开关拨回停止；红色警报灯熄灭。楼下两根拉杆回到原位，闸门抬起。','','架设相机；近景，总控钥匙进入先前展示的插孔，老板被另一人控制在背景，固定。','Close-up of scorched-jacket original turning the previously established brass master key at the control console. Clean-jacket double restrains suited employer in background. Red warning lamp goes dark. No invented hacking interface or readable text.'),
('st6','这次没有留下任何人',14,['c1','c2','c3','c4','c5','c6'],'女警带两名周野从货梯上来，先收起桌上的枪，再给顾绍安戴上手铐，取回记录仪确认正在录像。四个周野各自拿起工具或帮受伤的人整理绷带。','顾绍安：你到底是哪一个？ / 周野：你刚才说，烧掉都一样。 / 女警：现在跟我走。','架设相机；全景，四张同脸、女警和被铐雇主人数清楚，固定。','Wide control room aftermath: exactly FOUR identical burglars, female officer handcuffing distinct older suited employer. Original wears scorched shoulder; future-15 wears clean olive jacket; future-5 red left wrap; future-10 cuff marks. Officer has recovered pistol safely.'),
]),
('s6','分钱以前，先报名字','大楼外／警车旁','收束危险和证据，回收不分钱的开场；不让未来版本凭空消失。',[
('st1','一人扶一个',8,['c1','c2','c3','c4','c5','c6'],'天色将亮。女警押顾绍安出楼，四个周野紧跟，干净外套的那个帮红绷带那个提工具袋，焦肩周野扶住他的好手臂。镜头停在楼门与众人离开的方向。','','架设相机；楼外全景，角色从门内向镜头走，缓慢后退。','Pre-dawn exterior of an anonymous concrete office building. Female officer escorts older suited arrested employer out; exactly four identical olive-jacket men follow, one helping red-bandaged double. Quiet blue morning, no crowd or backup police.'),
('st2','先把证据交出去',10,['c5','c1','c3'],'女警在警车旁把原始硬盘装进证物袋，封口；她的电台恢复连接，报告嫌疑人与证据情况，不把四个周野当作已经无罪。周野把任务手机也交给她。','女警（电台）：嫌疑人控制，原始账本和现场录像都在。另有四个人，需要分别做笔录。','架设相机；警车引擎盖中近景，硬盘、记录仪、手机与封口动作，固定。','Medium close-up at police car bonnet: female officer seals distinctive notched hard drive into evidence bag, body camera and burglar phone beside it. Original gives phone openly. Two identical faces visible behind, soft blue dawn lighting.'),
('st3','四个都要登记',10,['c5','c1','c2','c3','c4'],'女警翻开记录本问姓名。四个人同时开口，随即互相看一眼。女警抬手分开他们，先指向左臂受伤的人。','女警：姓名？ / 四个周野（同时）：周野。 / 女警：一个一个来。','架设相机；正面中全景，四人并排但动作不同，固定。','Frontal medium wide shot of four identical adult male burglars lined up beside police car, all responding at once. Distinct clean coat, scorched right shoulder, red left wrap, cuff-marked wrists. Female officer with notebook calmly indicates the red-wrapped man.'),
('st4','两百万还作数吗',12,['c1','c5','c2','c3','c4'],'周野收好空了的工具袋，瞥见女警资料夹上的悬赏通知，问了一句。她合上资料夹，指向笔录本；其余三人已经凑过来听。','周野：账本的悬赏，两百万，还作数吗？ / 女警：先把案子查清。你们的事也得交代。','架设相机；中景，周野与女警对话，其他三人边处理各自衣物边听，固定。','Medium shot: original in scorched jacket looks at a reward notice inside police folder, officer closes folder and points toward notebook. Three identical doubles lean closer with practical restrained interest. Do not draw legible reward text; overlay later.'),
('st5','这回得分四份',10,['c1','c2','c3','c4'],'周野掏出手机计算器，按了二百万；三个自己分别伸手，把除号和数字四按上去。周野试图护住手机，最后松开，认下这个数。','周野：我一个人接的活。 / 十分钟我：我们四个干的。 / 周野：行。四份。','架设相机；手机与四只右手的俯拍近景，呼应开场胶带，固定。','Overhead close-up of four right hands around one smartphone calculator on police car bonnet. One scorched cuff, one rust-red forearm wrap, one cuff-marked wrist. Only simple large calculator numerals, no need for exact writing.'),
('st6','谁去做笔录',8,['c1','c2','c3','c4','c5'],'女警打开车门，指向第一个座位。四个周野同时后退半步，互相指向对方。女警忍住笑，把笔录本放到引擎盖上，先招呼受伤的人过来。画面在四个人重新挤到本子前结束。','女警：先从接活的那个开始。 / 周野：我来。','架设相机；全景，四人从互相推让到原来的周野上前；固定，留两秒落幕。','Wide final dawn composition: four identical burglars hesitate beside open police car door, then scorched-jacket original steps forward toward officer notebook while the three others make room. Understated black-comedy resolution, no title text, no crowd.'),
]),
]

VISION='先被几个“我”的互相拆台逗笑，再担心他们谁会被留下，最后享受他们联手反击的痛快。'
CORE='当自己也成了可以牺牲的别人，还愿不愿意只保全自己。'

def main():
    write(DRAMA/'README.md', f'''# 同伙都是我

## Vision（观众体验）

> {VISION}

核心：{CORE}

以上是依据用户选择的概念起草的候选，等待用户看本版故事板后定稿；未冒称用户已经确认。

## 看这一版

独立科幻劫案短片 · 中文 · 横版16:9 · v1讨论稿 · 计划7分30秒。

- [完整故事与图文故事板](episodes/ep01/故事板_v1.md)
- [完整故事](episodes/ep01/故事_v1.md)
- 原生故事板：管理站 `/drama?drama=ai_videos%2Ftonghuo_doushi_wo&episode=ep01&module=filming`。

关键改编：5、10、15分钟是三条不同可能未来的取样点，并非同一条必然时间线。来的人会留下，没有消失、重置或再开一次机器的解围。版本差异靠左臂红绷带、手铐、右肩焦衣辨认；高潮交换外套是明确拍出的剧情。

## 当前状态

故事与影视改编同时作为用户要求的候选故事板交付，均未确认。原有固定阶段顺序不妨碍这次直接提供可审阅候选；不代替正式上游定版。图片是草图关键帧，未生成动态视频、声音或生产级参考资产，未授权视频生成。作者自查与独立冷读记录在本集内部资料；正式出片前仍需当前版本制作清单与审查。
''')
    dump(DRAMA/'workflow.json',{'workflow':'three-module-v1','format':'film','episode_seconds':[360,540],'prompt':{'model':'seedance2.5','ratio':'16:9','style':'近未来现实主义科幻劫案；真实可拍的空间与克制表演','negatives':'人物自发光，多余人物，角色衣服凭空变化'}})
    scenes=[]; elapsed=0; board=['# 《同伙都是我》故事板 v1\n','讨论稿；计划7分30秒；36个连续镜头，6场。图片是构图草图，不是动态成片。\n','四种状态：周野（干净原版）／五分钟我（左臂红绷带）／十分钟我（起初带手铐）／十五分钟我（起初右肩焦黑）。高潮明确交换外套。\n']
    transcript=[]; dialogue_rows=[]; storybeats=[]
    cast_map={'c1':'周野','c2':'五分钟我','c3':'十分钟我','c4':'十五分钟我','c5':'女警林岚','c6':'顾绍安'}
    for sid,title,location,purpose,rows in SCENES:
        start=elapsed; shots=[]
        board.append(f'## {sid.upper()} · {title}\n\n地点：{location}。{purpose}\n')
        transcript.append(f'## {title}\n')
        for stid,shot_title,duration,cast,action,dialogue,camera,visual in rows:
            t0=elapsed; elapsed+=duration
            def tc(t):return f'{t//60:02d}:{t%60:02d}'
            framing=camera
            blocks='以本镜画面为参照，人物沿已展示的门、工作台、货梯或检修梯行动。'+('说话人转向台词所指的听者；听者继续本镜行动，并在听到关键信息时抬眼回应。' if dialogue else '视线跟随本镜正在处理的对象。')
            beats=f'0–1秒：进入本镜描述的起始构图，人物继续手上的事。1–{duration-1}秒：{action}'+(f' 对白在行动中自然说完：{dialogue}。' if dialogue else '')+f'{duration-1}–{duration}秒：动作落到结果，保留呼吸与环境声。'
            shots.append({'id':stid,'duration':duration,'cast':cast,'action':action,'blocking':blocks,'beats':beats,'camera':framing,'lighting':'地下暖钨灯与冷青阴影；警报段有红色实景警灯；楼外为清晨自然蓝光。','dialogue':dialogue,'point':shot_title+'：'+purpose})
            planning=EP/'scenes'/sid/'shots'/stid/'planning'
            planning.mkdir(parents=True,exist_ok=True)
            write(planning/f'{stid}_first_frame_prompt.txt',visual+'\nStoryboard draft composition, not a production reference.\n')
            img=f'scenes/{sid}/shots/{stid}/planning/{stid}_first_frame.png'
            board.append(f'### {sid}_{stid} · {shot_title} · {tc(t0)}—{tc(elapsed)}\n\n![{shot_title}]({img})\n\n{action}\n\n'+(f'**对白：** {dialogue}\n\n' if dialogue else '**声音：** 环境声与动作声，无对白。\n\n'))
            transcript.append(action+'\n\n'+(('\n'.join('“'+line+'”' for line in dialogue.split(' / ')))+'\n\n' if dialogue else ''))
            storybeats.append(f'- {sid}_{stid}｜抓人：'+('强' if any(w in shot_title for w in ['四','警察','火','钱','出口','原来','换','钥匙','刀']) else '中')+f'｜{shot_title}：{action}\n')
            for line in dialogue.split(' / ') if dialogue else []:
                speaker,text=line.split('：',1) if '：' in line else ('',line)
                dialogue_rows.append(f'| {sid}_{stid} {speaker}→在场听者 | {text} | 回应本镜眼前的危险或交易 | {shot_title}；具体事实与行动见镜头 |')
        scenes.append({'id':sid,'background':'','location':location,'time':'近未来，同一夜至次日清晨','purpose':purpose,'shots':shots})
        write(EP/'scenes'/sid/'decisions.md',f'''# {sid} {title} · 分镜决策

Vision：{purpose}，服务候选体验中的疑虑、协作与反击。

## 观众

本场承接上一场已给的信息，通过「{title}」改变短期目标。所有用于反击的空间和道具均先展示；不把新能力放到结尾。

## 目的

{purpose}

## 覆盖与镜头

最少覆盖，六镜。先交代位置，再用动作或道具近景给新信息；对白中人物持续执行手上任务。详见filming.json本场各镜point、camera、beats。

## 风险与待办

同脸多人和高潮服装交换需要生产参考与连续性审查。故事板为候选关键帧；不是已经通过的首帧生产资产。尚未做动态表演验证。
''')
        # Each single generated plate contains six storyboard keyframes, one per shot.
        prompt='''Create ONE original storyboard contact sheet for a Chinese near-future heist short film. Exactly SIX frames, in TWO COLUMNS and THREE ROWS, equal cells, strict grid, full-bleed panels separated by thin straight white gutters. Each panel is a single 16:9 cinematic composition; the whole sheet has aspect ratio 32:27. No text, no labels, no speech bubbles, no watermark. Use elegant hand-drawn production storyboard art: graphite and black ink contours, restrained charcoal shading, muted teal shadows and amber practical lights, small rust-red accents. Clearly drawn human faces, readable staging, not photorealism. No gore.

CHARACTER CONTINUITY: All four burglars are EXACTLY THE SAME fictional 32-year-old Chinese man, lean build, short slightly messy black hair, straight brows, clean-shaven, olive bomber over gray crewneck and charcoal trousers. Distinguish C0 clean original, C5 rust-red wrap on LEFT forearm, C10 handcuff right wrist initially, C15 scorched RIGHT jacket shoulder and removable cheek soot (not burns). Officer Lin is a distinct Chinese woman, early 30s, hair tied back, navy police uniform and compact body camera. Employer Gu is a distinct older Chinese man, 50s, swept-back graying hair, charcoal suit, brass key on short chain. After the explicit jacket exchange in scene 4, C0 wears scorched jacket and C15 wears clean jacket, face wiped clean. Never change faces, never add extra people.

Depict the following six panels IN READING ORDER left-to-right, top-to-bottom. Use the exact people and actions listed; each is one distinct shot. Do not merge panels.\n'''
        for n,row in enumerate(rows,1):prompt+=f'\nPANEL {n}: {row[7]}\n'
        write(EP/'_internal'/'image_prompts'/f'{sid}.txt',prompt)
    story='''# 《同伙都是我》完整故事 v1

独立短片；候选版本。结构设计与读图分镜合计7分30秒。并非单一必然时间线：借时器只能启动一次，取来三条可能未来的本人；和他接触的人可能一起到场。取样时间为5、10、15分钟。抵达后每个人独立行动、都是真人，不共享记忆，不会自动消失；没有第二次借人解围。此规则是本次改编提案，用户尚未定稿。

周野接下一份二百万的活：替雇主顾绍安从地下保管库拿出一只黑箱。开库需要三个人同时操作；他舍不得分报酬，决定用雇主给的借时器找未来的自己帮忙。进门时，身后入口闸门自动落锁，他以为是普通保管程序。第一个我左臂被箱中弹片割伤；第二个我因为报警被女警林岚抓住，连同铐在一起的林岚被带来；第三个我右肩衣服焦黑，说拿到东西后的第一件事是去找雇主，否则会被灭口。

他们没有互相藏情报。五分钟我交代刀口，十分钟我交代货梯警报，十五分钟我交代楼上雇主的焚毁开关、检修梯与被锁住的不透明口盖：当时他的工具包已在火里，没能开锁逃脱。他还亲眼见过雇主持枪守在口盖旁。林岚正在调查保管库，她解开铐子后试门，确认机械锁无法从里面解除；电台不通，楼上的对讲也不回应。他们必须上楼拿到总控钥匙，不能原路退出。检修口直接开进持枪雇主脚边，空手爬上去会正面暴露，因此他们决定先拿箱子作筹码，让雇主放行货梯，才有两路同时反击的机会。记录仪仍能离线录像，保全账本也能让楼上有所顾忌。林岚并没有承诺赦免盗窃。几个人此刻想要的不同：周野还想拿报酬，伤者要停止受伤，刚被抓的我想离开警察，焦衣的我只想活着出去。共同处是都不愿被雇主灭口。

三人同时开库，金属挡板代替胳膊挡住刀片，配合第一次奏效。箱内的几叠钞票只是遮掩，硬盘才是原始账本。林岚用早有的资料照片确认了它。顾绍安在楼上监视到这一幕，启动非法焚毁，早已关闭的入口闸门随之亮起警灯；他想拿回账本，也要销毁现场的人证。紧急图示说明两根延迟拉杆必须同时拉住，只能延迟，不能解除。两位周野占住左右拉杆。

顾绍安挑选没受伤的原版，提出只放他上楼、照付二百万，把剩下的人留在地下。周野答应开货梯。观众先感到他可能抛弃同伴，随后完整看见他的计划：立柱挡住摄像头，原版与十五分钟我交换外套，后者擦掉烟灰；他穿干净衣服拿箱子上货梯，真正原版穿焦衣，带上这一次没有丢失的撬具，爬旁边早就展示的检修梯。林岚把记录仪夹在箱沿，镜头朝外。两位拉杆者与警察都知道计划；没有为了反转把同伴蒙在鼓里。

假原版上楼后，以收到报酬才松开箱子的要求拖住雇主。原版在检修井内用随身工具松开简易插销，手一直托住不透明口盖；口盖没有打开，雇主并未看见他。假原版把镜头对向雇主，问他打算怎样处理楼下的人。顾绍安承认要关闭延迟，把警察与另外几个周野一起烧掉。原版把口盖顶开一条窄缝，作为二人事先约定的信号；假原版立刻用箱盖挡开枪口，原版同时从身后抓腕。二人共同夺枪，没有枪战，没有凭空出现的救兵，也不再让雇主替他们开路。

原版取下先前已看见的总控钥匙，关闭焚毁，闸门抬起。林岚与两位周野乘货梯上楼，给顾绍安戴上手铐。原始硬盘、灭口录像和非法焚毁现场都留下了。四个我全部活着走出大楼，没有谁因为时间规则被抹掉。

天亮，林岚装好证物，报告还需对四人分别做笔录。她问姓名，四个人同时回答周野。原版看见资料里的两百万悬赏，问是否还作数；林岚只说先查清案子，他们接活和入库的事也要说明。三个自己已经把他的手机计算器按成二百万除以四。他想争辩自己一个人接的活，最后答应四份。女警让接活的那个先做笔录，他这一次没有推给未来的自己，站了出来。

开头，他借人是为了不用分；结尾，他接受每个自己都是需要负责的一个人。赏金尚未发放、司法结果尚未下定论；故事的盗窃和求生冲突已经完整解决。
'''
    write(EP/'故事_v1.md',story)
    write(EP/'故事板_v1.md','\n'.join(board))
    write(EP/'story_beats.md','# 故事点清单 v1\n\n最强：开场带警察的自己、换衣后骗过雇主、四人分钱。最需验证：规则说明是否太长，楼上开口是否自然。原先确定性未来改为分支未来，明确等待用户审阅。\n\n'+''.join(storybeats)+'\n本次用户直接要求完整故事板，故提供全片候选，不把用户尚未逐点挑选伪记为已确认。\n')
    story_doc={'content':{'brief':'v1候选；用户选定概念后要求完整故事板。Vision、分支规则、故事与分镜均待本轮用户审阅。','text':story},'source_revision':None,'approved_revision':None}
    dump(EP/'story.json',story_doc)
    rev=hashlib.sha256(json.dumps({'content':story_doc['content'],'source_revision':None},ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    dump(EP/'filming.json',{'content':{'scenes':scenes},'source_revision':rev,'approved_revision':None})
    experience='\n'.join(f'| {s[0]} {s[1]} | '+['惊讶、发笑','理解规则、担心','合作的满足、发现骗局','担心抛弃、看到选择','紧张、兑现反击','松气、回收笑点'][i]+f' | {s[3]} |' for i,s in enumerate(SCENES))
    track='\n'.join(f'| {s[0]} | 已知：{s[3]} | '+['还有什么样的自己','能否避开已知失败','箱内到底是什么','原版会不会扔下别人','反击能否同时成功','四个人最后怎样收场'][i]+' | '+['延迟后兑现','兑现规则','颠覆偷钱目标','颠覆自私选择','兑现伏笔','兑现开场'][i]+' |' for i,s in enumerate(SCENES))
    positions='\n'.join(f'| {s[0]} | {"、".join(dict.fromkeys(cast_map[c] for r in s[4] for c in r[3]))} | {s[2]}；详细移动见各镜action与camera | 本场可见的摄像头、同伴、门与工具；柱后对话雇主不可见不可闻，其他在场人能听见 |' for s in SCENES)
    write(EP/'decisions'/'story.md',f'''# 故事决策 v1

本集体验：{VISION}
Vision：{VISION} 候选，未代替用户定稿。

## 六个问题

关于周野；想拿报酬又不分给别人；借来的自己带回三种失败；先整合情报开库；雇主要灭口而非付款；他最后让所有自己活下来、承担接活责任。

## 体验地图

| 段 | 体验 | 事件 |
|---|---|---|
{experience}

## 观众轨

| 段 | 知道 | 在等 | 处理 |
|---|---|---|---|
{track}

## 目标影响

| 事件 | 影响 |
|---|---|
| 借未来自己省掉分账 | +短期报酬；−带来警察与新危险 |
| 三条坏消息立即说清 | +避开伤害与报警 |
| 发现原始账本 | −失去雇主付款；+有反击证据 |
| 拒绝留任何人等死 | +共同求生；−原版单独脱身机会 |
| 换衣、两路上楼与录像 | +夺回钥匙、保全证据 |
| 接受四份、先做笔录 | +承担对其他自己与案件的责任；司法与悬赏未提前承诺 |

## 台词逐句

| 对谁 | 台词 | 为什么 | 新信息 |
|---|---|---|---|
{chr(10).join(dialogue_rows)}

## 站位与视线

| 场 | 谁 | 在哪 | 看得见 |
|---|---|---|---|
{positions}

## 改编选择与依据

- 1.1.1 观众·观众轨：先见不同自己，再解释分支规则。开场不先讲技术。
- 1.1.1 故事结构·人物都聪明：所有未来情报在第一轮就摊开，不拿隐瞒当悬念。
- 1.1.1 伏笔：检修梯、出口锁、总控钥匙、记录仪、服装差异先给后用。
- film：按短片尺度走完一条主线，不机械套长片分钟节点。
- 放弃固定时间闭环：需要更多解释主观年龄、出发点与重叠行程，挤占七分钟的冲突；此为提案，不冒称用户已批准改设定。
- 用户明确要求直接出完整故事板，故合并提供故事和改编候选用于讨论；不把两个模块写成已确定，也不跳过生产审查。

## 评分卡

等待用户看本版后反馈；没有代填分数。
''')
    write(EP/'decisions'/'filming.md',f'''# 影视改编决策 v1

Vision：{VISION}

36镜、6场、450秒。每镜为连续画面；场板每格对应一镜构图，绘画不承担动态表演验证。场景主要是地下前厅、保险间、楼上控制室，结尾为楼外。形象差异先建立，换衣过程完整展示；原版在换衣后穿焦肩衣，十五分钟我穿干净衣。双人控腕避免让四张同脸同时混战。

依据：1.2 影视改编·每镜写看点、镜与镜接得上、给剪辑留出余量；1.1.1 观众·一切相连。独立冷读提出的撤离理由与检修口问题已修订：入口提前锁住、原版自己开锁、不透明口盖保持关闭直到反击信号。正式生成前需进一步细化动作分拍、相邻镜头接点、资产与overhead；共用编译器的防分身默认语句与本片多版本同框存在冲突，届时需显式处理后才编译，不能带着互相冲突的指令出片。本轮不是已验收的生产拍摄包。出片清单未完成，不提交视频。
''')
    dump(EP/'_internal'/'storyboard_manifest.json',{'version':'v1','status':'discussion_draft','duration_s':elapsed,'scenes':len(scenes),'shots':sum(len(s['shots']) for s in scenes),'images_status':'pending','story_sha256':hashlib.sha256(story.encode()).hexdigest()})
    spec=ROOT/'specs/ai_video/tonghuo_doushi_wo'
    write(spec/'user_input'/'initial.md','# 用户目标\n\n成片不超过10分钟。用户从候选中选择《同伙都是我》，并要求：我们来试着做下1，帮我出好故事板，给我看。\n\n本轮交付可读图文故事板候选与本机预览；不把故事选择解释为视频生成授权。\n')
    print(f'Built {len(scenes)} scenes / 36 shots / {elapsed}s at {EP}')

if __name__=='__main__':main()
