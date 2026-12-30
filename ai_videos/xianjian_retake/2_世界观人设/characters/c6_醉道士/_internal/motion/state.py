"""进度目录。只更新本人物，检测实际文件和当前版本。"""
from book import *
from film import S
ACTION_NAMES=['门柱边讨一口','接壶饮尽，起身一次','收笑约剑，跨槛离去','谢绝拜师，拂袖离庙','河上浮睡与上岸醒转','闻香辨气，点齐四物','伏案不应','近身察看雷灵珠','化蝶后反省旧誓','门前压低声音','笑荐门人','平息争执，劝阻入塔','雪地交物，认下师徒','背身叹别与再问']
NAMES={**{'k'+str(6000+i):t for i,t in S.items()},**{'a'+str(611+i):v for i,v in enumerate(ACTION_NAMES)}}
SKILLS=list(NAMES)[:7]
PLAYS=list(NAMES)[7:]
PHASE=dict(zip(list(NAMES),['山神庙','尚书府','黑蜘蛛','蜀山途中','临塔传艺','临塔传艺','临塔传艺','客栈','客栈','客栈','山神庙','京城','尚书府','尚书府','林中','化蝶后','蜀山门外','殿中','临塔劝阻','临塔传艺','雪地告别']))
NOTES=dict(zip(list(NAMES),[
    '人先落地，壶飞向画右。十六把剑在上，聚空后右起，二十把插地。逍遥另学 345。',
    '四件材料齐备才开坛。左手执壶、右手持剑，三段起伏后伏案。元神离窍只在事后自述。',
    '无正式术名。队伍交锋结束后，喊声先到，落剑、消蛛、来人、察珠依次发生。',
    '称谓见抵达后的对话。飞行时一站两坐。弟子想学，尚未得到传授。',
    '师父自述独创，交酒两壶。巨像与砸坛取自弟子施术，仅供效果对照。',
    '传法发生在雪地。试步是表演提案，弟子周身细星与攻击次数有战场实证。',
    '传授时未见师父自己发术。呼吸是表演提案，战场双环和身法另据弟子实测。',
    '靠柱坐，讨酒时只肯承认要喝一口。可接递壶。',
    '白瓷壶交到手上，喝空。起坐跨越一次溶变，排演补足中段。',
    '先用笑带过亏欠，再认真交代明晚三更。离场淡出，步越门槛为补动作。',
    '目光垂向跪者。拒收的手势放在身前，远声自报发生在离开后。',
    '不救和再次相救分别复走。河面转岸边，中间打捞未实见。',
    '香味打断闲谈，找方向，认出妖气后才交代所需四物。',
    '人伏在桌上，旁人再问仍睡。继承法坛收势，保留呼吸。',
    '等剑不再可见才查珠。只处理辨认，赠珠是另一个时刻。',
    '化蝶后回顾年轻时旧誓。眼神收回，留一口气给下山以来的懊悔。',
    '怕师兄听见，提醒别人不要再喊师父。声音和靠近程度属表演设计。',
    '面向师兄荐人，回身看晚辈。笑声与询问相隔一个事件。',
    '争执中发言劝阻。横在两人之间属可选调度，不假造扭打。',
    '交珠与符，传法后称为师。赠酒见 k6005，避免同一物件交两次。',
    '短叹，话止。再问时仍在原处，不编走远或御剑离别。']))
def status_rev(cue):
    # Only numbered, complete production exports. Scratch and independent checks never supersede them.
    for q in reversed(sorted((M/'takes').glob('v[0-9][0-9][0-9]'))):
        if not (q/cue/'export.ok').exists() or not (q/'source.json').is_file():continue
        page=head(cue)
        if not page.is_file() or f'/unity/{q.name}/color.mp4' not in page.read_text(encoding='utf8'):continue
        if all((outpath(q.name,cue)/k).is_file() for k in ('white.mp4','color.mp4')):return q.name
    return None
def pct(a,b):
    if not b:return '不适用'
    return f'{a}/{b}（{a/b:.1%}），余 {b-a}'
def page_links(cue,rev):
    t=M/'takes'/rev/cue
    if (outpath(rev,cue)/'white.mp4').is_file():t=outpath(rev,cue)
    return unite([(t/'color.mp4','彩色'),(t/'white.mp4','白模')])
def project_link(rev):
    info=load(M/'takes'/rev/'source.json')
    return filelink(C/info['artifact'],'工程 '+rev)
def score(cue,rev):
    q=dest(cue);id=cue
    out=M/'takes'/str(rev)/cue
    g=M/'checks'/str(rev)/cue
    facts={'source':'未检','pack':'未检','review':'未审','web':'接入未完成','original':'待审','art':'待审' if cue in SKILLS else '不单列','final':'待验'}
    for key in ('source','pack','review','web','original','art','final'):
        src=g/(key+'.json')
        if src.exists():
            r=load(src)
            if r.get('cue')==cue and r.get('revision')==rev and r.get('state'):
                ok=True
                if key=='pack':ok=head(cue).exists() and digest(head(cue))==r.get('page')
                if key in ('review','original','art','web','final') and r.get('report'):
                    report=M/r['report']
                    ok=report.is_file() and digest(report)==r['signature']
                    if r.get('archive'):ok=ok and r['archive']==load(out.parent/'source.json')['archiveSha']
                    if ok and key in ('review','original','art') and r['state']=='通过':ok=head(cue).is_file() and digest(head(cue))in report.read_text(encoding='utf-8-sig')
                if key in ('web','final') and r.get('state')=='通过':
                    live_review=g/'review.json'
                    body={k:v for k,v in r.items() if k not in ('checker','recorded','reference')}
                    ok=ok and r.get('page')==digest(head(cue)) and live_review.is_file() and r.get('signature')==load(live_review)['signature']
                    ok=ok and hashlib.sha256(json.dumps(body,sort_keys=True,ensure_ascii=False).encode()).hexdigest()==r.get('reference')
                    if ok and key=='web':
                        ok=r.get('project')==load(M/'takes/v009/source.json')['archiveSha']
                    if ok and key=='final':
                        sub=r.get('technical',{})
                        ok=facts['web']=='通过' and r.get('web')==load(g/'web.json').get('reference')
                        ok=ok and sub.get('source')==digest(g/'source.json') and sub.get('package')==digest(g/'pack.json') and sub.get('review')==digest(live_review)
                        ok=ok and r.get('editable',{}).get('reopen')==digest(M/'checks/v009/reopen.json')
                facts[key]=r['state'] if ok else '需复核'
    proofn=sum(x.is_file() for x in proofs(cue))
    art=len(list((q/'ref/film').glob('*/*.png')))
    holds=bool(rev) and all((out/f).exists() for f in ['Front.png','Back.png','Side.png','ThreeQuarter.png','Top.png','core.png','bare.png','white.png','Master.png','probe.txt','contact.csv'])
    if holds:
        holds=len(set(digest(out/(f+'.png'))for f in ['Front','Back','Side','ThreeQuarter','Top']))==5
    stats=load(out/'quality.json') if (out/'quality.json').exists() else {}
    decoded={k:bool(stats) and stats['tracks'][k]['decoded']==stats['frames'] and not stats['tracks'][k]['black'] for k in ['color','white']}
    same=bool(stats) and digest(out/'color.csv')==digest(out/'white.csv')==digest(out/'pose.csv')==stats['sameFrameCSV']
    again=bool(rev) and all((out/(f+'.played.json')).is_file() and load(out/(f+'.played.json'))['ended'] for f in ['color','white'])
    return dict(**facts,**decoded,version=rev,evidence=proofn,nart=art,angles=holds,pair=same,played=again)
def produce_inprogress(cue,r):
    page=head(cue)
    label=NAMES[cue]
    h=page.read_text(encoding='utf8') if page.exists() else ''
    if h and '## 已完成的取证' not in h:return
    evidence=source_set(cue)
    preview=M/'takes/v003'/cue
    content=[f'# {label}','','**醉道士 · 酒剑仙**　c6_base-01　/　J43　/　'+PHASE[cue]+'　/　'+cue,'',NOTES[cue],'',
       unite([(HOME_R/'baseline'/evidence[0]/'play.mp4','连续原速'),(C/'交付核对.md','最新进度'),(C/'behavior.md','表演与连戏'),(C/'skills/README.md','技能目录')]),'']
    rev=r['version']
    if rev:content+=[f"**已制作 · {rev}**　"+page_links(cue,rev)+'　'+project_link(rev)+'。详细使用参数整理中。','']
    else:content+=['**制作中**　已做 Unity 初排，待正式双版。当前替身及静帧不作批准版。','']
    if cue in SKILLS:
        peak=cover(int(cue[-1]),'v01/peak.png',1)
        content+=[inline(peak,'电影美术候选'),'','### 已出静帧 · 审核前','']
        for path in sorted((dest(cue)/'ref/film').glob('*/*.png')):
            if path.stem=='peak':continue
            label={'reverse':'反角','close':'局部','journey':'飞行段落','phases':'关键姿势'}.get(path.stem,path.stem)
            content+=[ref(path,label+' · '+path.parent.name),'']
    if (preview/'Master.png').is_file():
        content+=['### Unity 初排 · v003　仅用于校正','',unite([(preview/(f+'.png'),l) for f,l in [('Master','总览'),('Front','正面'),('Side','侧面'),('Back','背面'),('Top','俯视'),('ThreeQuarter','前侧'),('bare','裸动作'),('white','白模校准')]]),'']
    content+=['## 已完成的取证','',proof(cue)]
    textfile(page,'\n'.join(content))
def production_versions():
    rows=[]
    for cue in NAMES:
        for d in reversed(sorted((M/'takes').glob('v[0-9][0-9][0-9]'))):
            if (d/cue/'export.ok').is_file() and (d/'source.json').is_file() and (d/cue/'quality.json').is_file():
                rows.append((cue,d.name))
                break
    return rows
def refresh(eta='约 3–5 小时',block='分批独立复核，正式入口由统筹核对。',prepare=False):
    frozen=M/'checks/baseline/SHA256SUMS'
    info={cue:score(cue,status_rev(cue)) for cue in NAMES}
    if prepare:
        for cue,row in info.items():produce_inprogress(cue,row)
    def count(k,group=NAMES,value=None):
        return sum(bool(info[a][k]) if value is None else info[a][k]==value for a in group)
    records=sum((p.parent/'receipt.json').exists() for p in HOME_R.glob('*/*/video.json'))
    when=datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M')
    status=f"技能双版已制作 {pct(count('version',SKILLS),7)}。表演双版已制作 {pct(count('version',PLAYS),14)}。独立通过 {pct(count('review',NAMES,'通过'),21)}。"
    lines=['# 酒剑仙 · 交付核对','',unite([(C/'behavior.md','表演与连戏'),(C/'skills/README.md','技能目录'),(C/'实机索引.md','实机索引'),(C/'C6Motion/README.md','Unity 操作')]),'',
       '**c6_base-01 · J43**　'+when+' 北京时间。'+status,'',(f'当前预计还需{eta}。' if eta else '')+block,'',
       '## 独立复审与返修','',
       (M/'checks/revision_notes.md').read_text(encoding='utf8').strip() if (M/'checks/revision_notes.md').exists() else '见逐项记录。','',
       '## 当前版本','','表中工程包对应彩色和白模原始导出。编辑全部条目使用上方的 v009。静帧数含退回和过程稿，采用范围以对应招式档案和复审结论为准。终验只覆盖动作资产制作和入口实测。','']
    if all(r['final']=='通过' for r in info.values()):
        record=load(M/'checks/observed/navigation132/receipts/checks.json')
        nav=record['coverage']
        assert nav['grouped']==nav['overlap']==0 and nav['visibleDestinations']==nav['permanentFiles']+nav['permanentRoutes']
        insertion=lines.index('## 独立复审与返修')
        lines[insertion:insertion]=['## 用这套资料排戏','',
            '1. 先在人物资产里点“醉道士 · c6”，展开“个人技能”。首屏可同时看定妆主图、实机、彩色和白模。点播放器下的动作名，两条视频一起停在标明的 U 帧。全屏原图在“电影图组”，旧稿在“版本记录”。',
            '2. 排戏时打开 '+ref(C/'motion/v009/README.md','v009 工程')+'。按拍摄需要切机位、切层、调动作。U 号属于排演的 30 帧时钟，F 号属于实机的变化帧，按每条的对照表找同一拍。',
            '3. 从左栏“AI Videos → 仙剑奇侠传 → 1_资产库 → 人物资产 → 醉道士 · c6”进入。展开“个人技能”或“人物动作”查找单项。当前资料、复玩证据、逐帧图和历史版本都在这个人物下面，刷新后仍会选中原文件。','',
            f"本轮含 {record['film']} 张现用电影图、{record['beats']} 个双版定位点和 {nav['replays']} 条实机复玩。实机原件含 {nav['changes']:,} 个变化帧，已逐条核对画面、按键与事件摘要。醉道士目录下常驻 {nav['permanentFiles']:,} 个文件，含 {nav['documents']} 份文稿。加上人物和造型，共 {nav['visibleDestinations']:,} 个独立入口。",'',
            '复查源图时，展开对应技能的“实机对照”。在 unity → v006 下能找到 155 张旧版机位图、动作分析和分解帧，film 下另保留 8 张源稿。它们沿用原始文件名。排戏选图请以技能卡标有“电影 · 入选”的图为准。','',
            '表内终验记录本轮动作资产的独立复审和网页实测。人物库的“已验收”由本人确认后单独计数。','']
    newer=[(cue,rev) for cue,rev in production_versions() if info[cue]['version']!=rev]
    if newer:
        lines+=['### 已导出，主页仍在校对','','以下是正待换入的动作，不代表内容审查通过。下表的旧版页仍可回查。','']
        for cue,rev in newer:
            r=score(cue,rev)
            lines+=[f"- {cue} {NAMES[cue]}　{page_links(cue,rev)}　{project_link(rev)}　工程{r['source']}，原速双版{'已播到尾' if r['played'] else '待核'}。"]
        lines+=['']
    for group,title in [(SKILLS,'技能与传授'),(PLAYS,'日常、转折与交接')]:
        lines+=['### '+title,'','| 阶段与条目 | 制作 | 实机条 / 静帧 | 一 · 工程 | 二 · 导出归档 | 独立 | 原作 / 美术 | Web | 终验 |','|---|---|---|---|---|---|---|---|---|']
        for cue in group:
            r=info[cue]
            col=page_links(cue,r['version'])+' '+project_link(r['version']) if r['version'] else '已初排，待双版'
            decision=r['review']
            meta=M/'checks'/str(r['version'])/cue/'review.json'
            if meta.is_file() and load(meta).get('report'):
                decision=ref(M/load(meta)['report'],decision)
            lines+=[f"| {PHASE[cue]} · {ref(head(cue),cue+' '+NAMES[cue])} | {col} | {r['evidence']} / {r['nart']} | {r['source']} | {r['pack']} | {decision} | {r['original']} / {r['art']} | {r['web']} | {r['final']} |"]
        lines+=['']
    lines+=['## 检查口径与覆盖率','','| 指标 | 当前 |','|---|---|']
    f=bool(frozen.is_file()) and digest(frozen)=='c2b0cf98ea5205565296e8775f3e56ff67021f45cdbf48c6a44bea388107da65'
    for label,k,total in [
       ('可定位存档亲玩、独立复现与冻结',14 if f else 0,14),
       ('逐招情境实测，含传授',7 if f else 0,7),
       ('本人直接展示或施法',4 if f else 0,4),('师父传授、弟子复战对照',3 if f else 0,3),
       ('技能五角度与分层图齐备',count('angles',SKILLS),7),('技能电影级图组通过',count('art',SKILLS,'通过'),7),
       ('各条工程自动检查通过',count('source',NAMES,'通过'),21),
       ('复杂动作与武打 · 本人演剑、设坛、救场及飞行工程实测',count('source',SKILLS[:4],'通过'),4),
       ('彩色完整解码',count('color'),21),('白模完整解码',count('white'),21),('双版同源逐帧对照',count('pair'),21),('两版网页实播到尾',count('played'),21),
       ('导出与归档自动检查通过',count('pack',NAMES,'通过'),21),('逐条独立复审覆盖',sum(v['review'] in ('通过','退回') for v in info.values()),21),
       ('独立复审通过',count('review',NAMES,'通过'),21),('正式技能 Web 通过',count('web',SKILLS,'通过'),7),('日常表演 Web 通过',count('web',PLAYS,'通过'),14),
       ('技能终验',count('final',SKILLS,'通过'),7),('表演终验',count('final',PLAYS,'通过'),14),('全部动作与技能终验',count('final',NAMES,'通过'),21)]:lines+=['| '+label+' | '+pct(k,total)+' |']
    lines+=['',f'连续实机记录 {records} 次，含不同条件重走。14 个触发档各有基线和独立复现。未知支线和无署名段落未穷举。实测分母以目前发掘结果为准。','',
        '首次建档为 4 项剧情展示、3 项传授、14 条表演，共 21 条。弟子的法术战斗只用于对照。当前无证据支持将本人另列为战斗菜单角色。影视补动作不扩大原作技能分母。','',
        '## 从左栏打开','',
        '看表演时，从“人物动作 → 动作总览”按剧情找条目，或直接展开对应编号。例如客栈门柱讨酒是 a611。看实机时，从“实机索引”按情节找录像。需要查旧版时，点开招式下的“版本记录”或展开“替身预演与工程”。v009 用于继续编辑，v007、v008 等旧包留作对照。人物库的本人确认单独计数。','',
        '按 2026-12-29 提速版执行。服装、发丝和低模简化不影响参考时只作备注。实际动作有争议时重看冻结原件并按需补录。','']
    if f:lines+=['实机基线指纹　'+chr(96)+digest(frozen)+chr(96)+'。原件和盲区汇总在本人物 _internal/motion/checks/baseline。','']
    textfile(C/'交付核对.md','\n'.join(lines))
    idx=C/'skills/README.md'
    s=idx.read_text(encoding='utf8').split('\n## 版本进度')[0]
    s=s.replace('当前均为候选，未取得独立通过或用户确认。','正式状态见下方版本进度和逐项证据。')
    textfile(idx,s.rstrip()+'\n\n## 版本进度\n\n'+status+'　'+ref(C/'交付核对.md','逐条核对')+'\n\n'+
       '\n\n'.join(ref(head(c),c+' '+NAMES[c])+'　'+(info[c]['version'] or '替身初排')+'　独立'+info[c]['review']+'　'+info[c]['web'] for c in SKILLS))
    print(when,status,flush=True)
    return info
if __name__=='__main__':refresh(*sys.argv[1:])
