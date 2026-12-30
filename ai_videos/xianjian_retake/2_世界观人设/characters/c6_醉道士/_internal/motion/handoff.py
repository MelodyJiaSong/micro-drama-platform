"""逐条填写接入信息，坐标、净空和端点从本版本轨道回读。"""
from pages import *
from state import NAMES,PHASE,SKILLS
import collections,math
CONTACTS={
'k6001':[('初落双足',68),('酒壶脱手后',150),('近身接剑',317),('第一击',331),('第二击',347),('满阵',428),('落剑在前',493),('群剑回收',572),('翻身',652),('人再着地',673),('上方留空',682),('末剑倒悬',703)],
'k6002':[('左手饮',61),('右手剑显',223),('第一段',444),('横扫',520),('第二段',609),('第三段',744),('前扑',935),('案面停住',961)],
'k6003':[('首次见剑',74),('目标相交',114),('入地',120),('目标退尽',177),('剑独留',201),('人显',215),('右足承重',242),('左足落',249),('掌下压',250),('末剑退尽',287)],
'k6004':[('示意',50),('切入云层',85),('同乘',288),('远去',610),('回地面',649)],
'k6005':[('举双壶',55),('受者托住第一壶',104),('叮嘱',136),('右手交出',195),('左手交出',239)],
'k6006':[('右足踏实',51),('左足跟',78),('左足落',91),('左足撤回',129),('右足收回',163)],
'k6007':[('双掌提',82),('吐气前',96),('呼出',122),('沉到低点',157),('归位',213)],
'a611':[('探掌',66),('收回',120)],'a612':[('接住白瓷壶',31),('送口',73),('饮尽',92),('收足',136),('站定',175),('归还',197)],
'a613':[('指点',65),('右脚起',126),('右落',148),('左落',171),('续步',184)],'a614':[('拒绝',52),('拂袖',100),('第二步',136),('离开',180)],
'a615':[('水面',37),('切前',85),('岸上',86),('伸腰',130),('回看',181)],'a616':[('察香',75),('判断',100),('交代',170)],
'a617':[('案头',1),('呼吸',67),('未醒',130)],'a618':[('探珠',47),('离台',60),('正视掌珠',99),('起身',120),('移开目光',151)],'a619':[('追蝶',43),('自省',125),('回身',175)],
'a620':[('察看',31),('压声',69),('落掌',104)],'a621':[('示意',29),('笑',66),('等待',117)],'a622':[('前进',40),('隔开',67),('对方让位',78),('收手',190)],
'a623':[('取至胸前',44),('放低',85),('双方托底',144),('放重',165),('交毕',201)],'a624':[('松手',38),('转背',86),('微偏头',111),('另次交谈',165),('回身',205),('面向来人',228)]}
NEXT={'k6001':['a613','a614'],'k6002':['a616','a617'],'k6003':['a617','a618'],'k6004':['a619','a620'],'k6005':['a623','k6006','k6007','a624'],'k6006':['a623','k6005','k6007','a624'],'k6007':['a623','k6005','k6006','a624'],
'a611':['a612'],'a612':['a611','a613'],'a613':['a612','k6001'],'a614':['k6001','a615'],'a615':['a614','a616'],'a616':['a615','k6002'],'a617':['k6002','k6003'],'a618':['k6003','a619'],'a619':['a618','k6004'],'a620':['k6004','a621'],'a621':['a620','a622'],'a622':['a621','a623'],'a623':['a622','k6005','k6006','k6007','a624'],'a624':['a623','k6005']}
LIMITS={'k6001':'另留 6.5 × 4 米空地和 4.5 米净高，学生站在落剑区外。','k6002':'桌前与两侧不得有人探入剑弧。案面、香炉及左手壶另按工程核。','k6003':'落点 X −0.66，Z +0.012 米。先给剑留竖直通道，再开右上方人的落区。','k6004':'移动通道预留 14 × 32 米，高 5 米。云中以葫芦局部坐标放置三人。','a612':'递出者根 (−1.031, 0, −0.471)，靠近时两人之间只容一壶。','a615':'漂睡和站立分开接。','a622':'两侧人物连同让步至少留出 3.2 米宽。','a623':'受方根 (−1.092, 0, −0.468)，留掌下托举空间。'}
def device(rev,cue):
    folder=M/'takes'/rev/cue
    p=parse(folder/'pose.csv');w=parse(folder/'swords.csv')
    points=['rPalm','lPalm','head','hip','rFoot','lFoot','rElbow','lElbow','rKnee','lKnee','rShoulder','lShoulder']
    bodies=[r for r in p if r['visible']]
    group=collections.defaultdict(list)
    for row in w:group[int(row['frame'])].append(row)
    def span(a):
        vs=[r[k+a]for r in bodies for k in points]+[r[k+a]for r in w for k in ('tip','grip','pommel')]
        return min(vs),max(vs)
    lim=[span(a) for a in 'XYZ']
    motion=tuple(bodies[-1]['hip'+a]-bodies[0]['hip'+a] for a in 'XYZ')
    points_text='，'.join(f'{a} {x:.2f} 至 {y:.2f}'for a,(x,y) in zip('XYZ',lim))
    vals=', '.join(f'{v:+.3f}'for v in motion)
    txt=['## 接入手册','','**前后可查**　'+unite([(head(k),k+' '+NAMES[k]) for k in NEXT[cue]]),'',
         f'本条可见根位首尾差 ({vals}) 米。骨架采样点与兵器端点扫过的范围为 {points_text} 米。范围不含道具外轮廓、他人、衣摆和安全余量。'+LIMITS.get(cue,'先按两端的足位接根，再对齐视线和掌心。'),'',
         '下列编号可供联演定位。每个时刻显示一个角色的双侧脚踝中心和头部朝向。兵器栏为握点 → 剑尖。多剑同帧仅列首把，完整数据见该条 swords.csv。坐标按 X、Y、Z 排列。','',
         '| 事件 | 时间 | 右踝 / 左踝 | 朝向 | 兵器 |','|---|---|---|---|---|']
    moments=[('起',0),*CONTACTS[cue],('收',len(p)-1)]
    for i,(label,f) in enumerate(moments):
        r=p[f];items=group[f];a=items[0] if items else None
        feet=vec(r,'rFoot')+' / '+vec(r,'lFoot') if r['visible'] else '人物未入场'
        axis=vec(r,'look') if r['visible'] else '—'
        b=vec(a,'grip')+' → '+vec(a,'tip')+(' 等 '+str(len(items))+' 把' if len(items)>1 else '') if a else '—'
        txt+=[f'| {cue}.{i:02} {label} | {sline(f)} | {feet} | {axis} | {b} |']
    txt+=['','表内为离散节拍。换轴或过场的根位差不代表中间存在连续步行。可拆用白模的完整动作段，保留发力、接触与卸力。对方均为排练站位，暂无跨人物联演结论。']
    return '\n'.join(txt)
PASSES129={
'a611':'修正门柱下 F83 的发话人。原版行动、双片和机位保留。',
'a612':'把饮酒、坐立叠影、站稳和事后对话分开标时。人物只起身一次，保留原动作和双片。',
'a613':'v006 过槛收步两鞋交叠。改为右、左、右三步，分别看 U148、171、184 和 Contact 机的槛顶。重取约定已显示的证据帧。',
'a614':'补全自报名号文字与弟子习得的各自落点。原动作通过后另查出转身支撑问题，新版用交替换步离开。',
'a615':'保留浮睡、水岸切换与原机位，不添加打捞过程。根据显字时间调整证据。',
'a616':'补到第四件物品实际显字的画面，保留辨气、报数和转向。',
'a617':'保留伏案呼吸，Detail 上移至桌面上方，避开遮挡。新图补到第二次询问显字。',
'a618':'v006 珠体与头相交。改为抬珠后保持前距，U81–122 视线跟珠。重新核对蛛退尽、落地、辨珠的先后。',
'a619':'保留自省动作与工程，依照显字校准誓言和离开的先后。',
'a620':'v006 抬手止于眉际。改为竖起一指，U69 到唇前，收回前保留空隙。补门前提醒的读字帧。',
'a621':'分开举荐之前的话和举荐本身，起止证据按能读全的画面校正，动作沿用。',
'a622':'明确劝阻入塔。两侧站位 U65–78 同时后让，正侧机位独看本人，三人位置看全景和俯视。原版从侧面看不到本人。',
'a623':'v006 双掌埋进符包，接收者遮住镜头。降低递者掌心，双侧分担重量。U144 以 Contact 机核对两人手位。分开给符、传法、送酒和认师。',
'a624':'v006 转身双腿相交。按左右脚支撑重排背身段，U165 另起再次询问的回身，单用告别时在此之前截断。',
'k6001':'v005 旋降不足、换步失稳、末剑来向有误。重排旋降、支撑、出画和最后倒悬，换掉有歧义的真人分解。十六剑全景沿用。',
'k6002':'保留三段不等长节奏。补左右脚先后落位，转腰时由站稳的一侧承重。',
'k6003':'剑先落、蛛先退、人后到。调整着地左右腿和撑地掌，剑尖入地约 34 毫米。核对手、肩与蜘蛛的消失次序。',
'k6004':'重排视野、飞行纵深和足向。出发与到达两处保留换景，不连成一条走路轨迹。',
'k6005':'分别计算两只酒壶的把持、托住和转手。Side 与 Detail 单列师父，Contact 检查双方。',
'k6006':'收低髋部，先落右脚再跟左脚。调整跟步和踏雪反应。',
'k6007':'双掌随呼吸平提再落。战场效果只留在受教者的对照原片。'}
REVPLAYS={'teach':'r129_sword','first':'r129_sword','altar':'r129_balance','gift':'r129_balance','drink':'r129_balance','parting':'r129_turn','forest':'r129_land','trial':'r129_gifts'}
def printout(rev,cue):
    artists=cue in SKILLS
    p=M/'takes'/rev/cue
    source=load(p.parent/'source.json')
    heading='## 证据与修改沿革'
    refpage=ref(C/'交付核对.md','本条两轮检查与独立结论')
    versions=f'{refpage}。当前候选 {rev}，同一母工程的封存快照。适用范围以 {cue} 的输出为准，下载包中的其他条目各自看版本记录。'
    log=[]
    if cue in ('a612','a613','k6002','k6003','k6005','a623'):
        k={'a612':'drink','a613':'drink','k6002':'altar','k6003':'forest','k6005':'gift','a623':'gift'}[cue]
        log.append((HOME_R/'alignment006'/k/'play.mp4','受影响段补录','另起档复测，按事件对齐，勿套用基线绝对帧号。'))
    history={
    'a612':'将白瓷壶嘴对准口，双手托柄与底。补齐受者，原来悬空的来手已弃。',
    'a613':'前轮替身鞋底与门槛相交，本版拆开两足着地时刻并重排髋部过槛。',
    'k6002':'按实际三段间距分配节奏。首段与末段时长不同，不套等长循环。',
    'k6003':'前轮落剑过深，上方入场缺空间，掌离地。本版限制入地至 34 毫米，调整接触与人入场时刻，重新计算撑手。',
    'k6005':'对面改用有根和肩肘的中性替身，第一壶与第二壶分别换手。',
    'a623':'接收侧补足肩肘与全身，交接由双掌托底。'}
    if cue in history:versions+=' '+history[cue]
    versions+='\n\n本次改动　'+PASSES129[cue]
    if not artists or cue=='k6001':
        oldrev='v005' if artists else 'v006'
        worker='r01' if artists else ('r02b' if cue in ('a611','a615','a616','a619','a621','a622','a624') else 'r03')
        record=M/'reviews'/worker/'report.md'
        log.append((record,worker+' 原轮独立结论',oldrev+'，详列争议位置、范围及初核摘要。'))
        oldpage=M/'history'/oldrev/cue/head(cue).name
        if oldpage.is_file():log.append((oldpage,'改前条目 '+oldrev,'保留原图注、资料和测量结果供对照。'))
    if rev!='v006':
        old='v005' if cue=='k6001' else 'v006'
        for track,label in [('color','彩色'),('white','白模')]:
            log.append((M/'takes'/old/cue/(track+'.mp4'),'改前 '+old+' '+label,'仅作差异核查，勿用于新动作。'))
    for clip in source_set(cue):
        if clip in REVPLAYS:
            log.append((HOME_R/REVPLAYS[clip]/clip/'play.mp4','本轮复玩 · '+names[clip],'另入原档，操作等待时间不同，以相同画面与事件为准。'))
    if cue=='a612':log.append((HOME_R/'control/drink/play.mp4','不交酒的对照','只交谈，未发生饮尽起身。'))
    if cue=='a615':log.append((HOME_R/'decline/canal/play.mp4','不救的对照','在第一次选择停下，不推断其他后果。'))
    if cue=='a617':log.append((HOME_R/'baseline/sleep/play.mp4','原位再问','重读时仍伏案。'))
    if cue in ('k6005','k6006','k6007'):log.append((HOME_R/'control/trial/play.mp4','第三轮普攻对照','保留酒，观察普通武器连击。'))
    for k in ('color','white'):
        evidence=[]
        for g in (p/'web_trials').glob(k+'_*.json'):
            t=load(g);evidence.append((t['stamp'],t['dropped'],t['total']))
        if evidence:versions+='\n\n'+('彩色' if k=='color' else '白模')+'网页播放诊断，按实播次序列出浏览器掉帧数 / 报告总帧数。'+' → '.join(f'{d}/{n}' for _,d,n in sorted(evidence))+'。文件逐帧解码与这项设备负载记录分开判断。'
    return previous(versions,log)
def act(cue,rev='v006'):
    import ordinary
    t=NAMES[cue];w=outpath(rev,cue)
    opening,research,details,bars=ordinary.ABOUT[cue]
    phase=PHASE[cue]
    assert all(0<=row[-3]<=row[-2]<qload(rev,cue)['frames']for row in bars)
    driver='Acting.cs、Business.cs' if cue!='a617' else 'Acting.cs、Encounter.cs'
    parts=[intro(cue,t,phase,rev,w/'Master.png',opening),
       '## 从实机到表演\n\n**实机与边界**　'+research+'\n\n**接戏设计**　'+details+'\n\n原作的对白和转场只约束前后次序。以下 U 区间是独立的表演节奏，不用作原片逐帧计时。替身头手、重心、表情和走位均为影视补足。',
       timeline(bars),device(rev,cue),gallery(rev,cue,t),proof(cue),
       audit(rev,cue,t,driver,[i for _,i in CONTACTS[cue]]),printout(rev,cue)]
    assemble(cue,parts)
if __name__=='__main__':
    for cue in sys.argv[1:]:act(cue)
