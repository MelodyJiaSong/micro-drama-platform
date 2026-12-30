"""Refresh the character's 17 existing native skill cards. Claims are sourced; no hand-written approval flags."""
from release import *
from collections import defaultdict
import progress
idx=c/'skills'
def doc(path,txt):
    value=txt.strip()+'\n'
    if path.exists() and path.read_text('utf-8-sig')==value:return
    path.parent.mkdir(parents=True,exist_ok=True)
    import uuid
    temp=path.with_name('.'+path.name+'.'+uuid.uuid4().hex+'.tmp')
    temp.write_text(value,encoding='utf8')
    # Windows file readers may briefly prevent rename while serving the old page.
    import time
    try:
        for attempt in range(13):
            try:
                os.replace(temp,path)
                break
            except PermissionError:
                if attempt==12:raise
                time.sleep(min(.08*2**attempt,1.5))
    finally:
        temp.unlink(missing_ok=True)
titles=[
'仙术 345，单敌。山神庙醉道士示范后，3 级前后未升级，原队伍清单新增御剑术。',
'仙术 346，全敌。此路线胜利后 11→12 级，level12 的 F8217 升级，F8221 出现习得字样。',
'仙术 363，全敌。34 级战后 F342 习得。剑神是招名，显现主体和青年分层。不能由剑圣或天剑代证。',
'仙术 296，己方一人。新游戏第一个可检查的人物清单已列出，无另学事件。菜单说明回复 75。',
'武技 377，敌单人。余杭 4 级读家传手卷 293 后获得。取得包袱和真正读卷分开。偷物与偷钱不等同伤害。',
'仙术 307，己方一人。余杭 4 级读手卷 293 获得。灵儿较早拥有同名术，不代证李逍遥会用。',
'仙术 349，单敌。7 级战后 F462 习得。与直接使用天师符分开。',
'仙术 311，己方。8 级战后 F641 习得。菜单称七回合内武器攻击威力加倍。',
'仙术 298，己方一人。10 级战后 F394 习得。菜单说明回复 220。',
'仙术 299，己方一人。17 级战后 F550 习得。菜单说明回复 500。',
'仙术 384，单敌。京城得到紫金葫芦后习得。菜单写体力低于四分之一，是否收得还须按目标实证。',
'仙术 390，己方。蜀山临别传艺。菜单称五回合内使用武器可连击两次。',
'仙术 393，己方。蜀山临别传艺。菜单称身法加倍九回合。',
'仙术 370，全敌。师承台词称酒神咒，战斗菜单显示酒神。蜀山授艺时说限九次。菜单 1 点不代表成功只扣 1 点。',
'仙术 310，己方。20 级战后 F340 习得。菜单防护时间和实际时序分证。',
'仙术 348，全敌。22 级战后 F342 习得。一柄巨剑悬停后出发，主体不按剑神处理。',
'仙术 392。26 级战后 F340 习得，战斗中返回地图。敌我退出与击倒分开。']
note=[
'法剑第一处在所选敌人斜上方。立剑顺时针转一周再 45°，短停后由右上掠向左下，两次可辨六处柄。没看见回手。换武器与改目标分别复玩。',
'身后单剑先升，画面空出一拍，剑群自上分批落下。先见三条，记录二十处柄端。两敌同拍亮，不能把每道影子计作一次伤害。',
'白发、红系带、白色宽袖，淡入时与本人相叠。主体约为青年像素高度 1.8 倍，低身抬双臂后，剑从右下向左上掠过全场。三敌各结算一次。',
'受伤本人 268→343，月如 325→400。满体力和受伤施法分开。体力回写与白光首帧分开看。',
'离位贴身后复位。对 444 未得物，另战取物 86、63 与 105，取钱 166。G465 首动另查。',
'健康目标可选并完成施放。菜单列定身、昏睡、疯魔、咒封，健康对象不足以证明四类解除。',
'禁地单敌实测，胜利控制组中物品 66 持有量 4→4。无符条件另核。',
'计数 7 含本轮。控制组与加持组同为 90 基数，下一轮分别实扣 97、282，加持组有暴击标记。',
'受伤 268→377 受上限限制。后园实战另见 64→284，足额 220。改选月如时环随月如收束，325→440，只补足 115。',
'另取低体力月如 55→555，全额 +500，数字出现后才起身。高体力本人 268→377、同伴 325→440 均封顶。',
'森林对 514 的低体力目标先后两次成功。满体力和 444 只剩 26 时的失败另存。文件名 hu_success 记录的实际结果为失败。',
'禁地 G542 中本人先用醉仙望月步，之后是同伴气剑指。另战证实一次攻击指令出两次挥击，实扣 94、97。',
'G542 中本人第二次施术，接月如一阳指。计数 9 含本轮，下一轮计算身法 128→384，结束后回到 128。',
'G542 消耗 1 份酒，真气 286→0。双敌结算，退场后人才复现。无酒仍能确认，提示后退回，仅扣 1 点。次数上限尚未完整耗尽验证。',
'计数 9 含本轮。对本人实测一次来招在护体计算步骤从 83 降至 41，另测同伴分支。',
'黄影变成近白单剑，停留后退成深钢色。一把剑沿左上飞去，掠过后列，三敌均结算。不能拆成三柄剑。',
'实测退出战斗，结算标志 65535，未得经验。回到地图后仍可能再遇敌。']
latest={1001:('v07','yu_post07'),1002:('b08','wan_post08'),1003:('b09','shen_post09'),1004:('life03','qi_life03'),1009:('life03','ning_life03'),1010:('life04','yuan_life04'),1016:('b08','tian_post08')}
latest.update({1014:('jug06','wine_post02'),1006:('ward03','bing_ward01'),1008:('ward03','gang_ward01'),1012:('ward03','zui_ward01'),1013:('ward03','feng_ward01'),1015:('ward03','protect_ward01')})
latest.update({1005:('hand05','probe128_close'),1007:('mark04','probe128_ink'),1011:('trail04','probe128_vessel'),1017:('mark04','probe128_leave')})
def menus():
    with Frames(take('menu34')) as v:
        from baseline import picked
        a=picked(v)
    assert set(a)==set(row[1] for row in facts)
    return a
def refs(n):
    return sorted((card(n)/'ref').glob('*/*_real.mp4'))
def real(n):
    k=NAMES[n-1001]+('_return' if n==1014 else '')
    return card(n)/'ref'/k/f'{k}_real.mp4'
@progress.lru_cache(maxsize=1)
def take_names():return [p.name for p in (home/'takes').iterdir() if p.is_dir()]
def receipts(n):
    d=card(n);raw=d/'ref'
    seq=['# '+facts[n-1001][2]+' · 实机取证与再入场','','98 柔情版。原帧是 320 × 200，F 从 0 开始，原始同刻帧均保留。原速工作片按原时钟取样，无音乐。一次进程可有多次施术，也可能产生有不同前后余量的片段。复玩数按独立进程计，片段数不计入技能通过数。','',
         '|本次取材|原速|证据|进程|触发次数|原始帧摘要开头|','|---|---|---|---:|---:|---|']
    seen=set()
    take_list=take_names()
    for film in refs(n):
        label=film.parent.name
        k=max((p for p in take_list if label==p or label.startswith(p+'_')),key=len,default='')
        if not k:continue
        rec=read(take(k)/'capture.json')
        with (take(k)/'events.tsv').open(encoding='ascii')as inp:
            count=sum(1 for row in csv.reader(inp,delimiter='\t') if row[5]=='begin_magic' and row[6]=='0' and row[7]==str(facts[n-1001][1]))
        if count:seen.add((rec['utc'],rec['pid']))
        src=link(raw,take(k)/'capture.json','存档与摘要')+' · '+link(raw,take(k)/'inputs.txt','输入')
        md=film.parent/'原速记录.md'
        if md.exists():src+=' · '+link(raw,md,'时钟')
        seq+=[f'|{label}|{link(raw,film,"播放")}|{src}|{rec["pid"]}|{count}|{rec["files"]["frames.dat"][:14]}|']
    seq+=['',f'本表共 {len(seen)} 个有效游戏进程。原始帧完整摘要以各次采集记录为准。动作事件只用于分段，命中与消退仍需看画面。']
    if (raw/'初学实测.md').is_file():
        seq+=['','以上只统计有原速片段的动作取材。另见'+link(raw,raw/'初学实测.md','初学后的首战与同档复玩')+'，按原帧存档，未重复计入本表。']
    doc(raw/'复玩索引.md','\n'.join(seq))
    return len(seen)
def old(n,d):
    # Keep prior text and all existing section links in the same directory.
    prev=d/'改版前记录.md'
    source=pathmd(n)
    if not prev.exists() and '当前交付口径' not in source.read_text('utf-8-sig'):
        txt=source.read_text('utf-8-sig')
        doc(prev,'# 改版前记录 · 历史留档\n\n初查阶段和旧视频口径，以下段落不代表当前进度。\n\n'+txt)
    return prev
def optional(d,items):
    return '　'.join(link(d,p,t)for p,t in items if p.is_file())
def film_index(n,out=None):
    d=stage(n);files=list(progress.present(n))
    if not files:return None
    if out is None and n<2000:out=current(n)
    verdict=progress.verified(n,out);picks=verdict[4] if verdict else []
    o=d/'cinema';lines=['# '+d.name.split('_',1)[1]+' · 真人质感动作图组','',
        '人物 c1_X48B-01。U 是替身工程的表演帧号，静帧用来判断材质、动作意图与空间读法。接触时点、净空和速度以同版 Unity 的测量为准。图中不含实机像素和标注。','',
        link(o,d/(d.name+'.md'),'返回动作')+'　'+link(o,d/'ref/原作观察.md','实机对照')+'　'+(link(o,out/'说明.md','同机位替身与实测')if out else '工程待核'),'']
    if (o/'核查.md').exists():lines+=[link(o,o/'核查.md','取舍及修订说明'),'']
    if picks:
        lines+=['## 已核选图','',f'共 {len(picks)} 张。'+link(o,d/'独立复审.md','逐图意见与签名')+'。只对本表列明的图片摘要有效。','']
    else:lines+=['## 候选记录','', '尚无包含全程与五个指定视点的整组签收。下表保留各次候选，包括需要修订的旧图。','']
    if picks and n==1010:
        lines+=['顶视图里两层光弧叠得较紧。核对层数时，请并看同一刻的侧面和全景。','']
    cols=['|版次与机位|时间点|图片|来源记录|图片 SHA-256|','|---|---:|---|---|---|---|']
    lines+=cols
    def rank(p):
        view,_,num=p.stem.rpartition('_')
        return view!='Wide',view!='Wide_Body',int(num),view,p.parent.name
    files=sorted(picks,key=rank)+sorted(set(files)-set(picks),key=rank)
    for p in files:
        if picks and len(files)>len(picks) and p==files[len(picks)]:lines+=['','## 旧版及未入选记录','','不得与上方已核选图混用。','',*cols]
        key=p.parent.name
        receipt=home/'stills'/f'k{n}'/key/(p.stem+'.log')
        if not receipt.exists() or 'rc=0' not in receipt.read_text('utf-8-sig',errors='replace'):continue
        with Image.open(p)as im:im.verify()
        assert sha(p)in receipt.read_text('utf8')
        m=re.search(r'_(\d{4})$',p.stem)
        tag='U'+str(int(m[1])) if m else '另记'
        hint='旧版 cuts05 已退回 · ' if n==2003 and key=='g01' else ''
        lines+=[f'|{hint}{key} · {p.stem}|{tag}|{link(o,p,"看大图")}|{link(o,receipt,"请求回执")} · {link(o,receipt.with_suffix(".txt"),"画面设计")}|{sha(p)}|']
    doc(o/'图组.md','\n'.join(lines));return o/'图组.md'
def current(n):
    if n not in latest:return None
    tag,key=latest[n]
    out=bundle(n,tag)
    if not all((out/file).exists()for file in ('说明.md','双版复验.tsv','SHA256SUMS',f'k{n}_Wide_White.mp4',f'k{n}_Wide_Composite.mp4')):return None
    return out
def write_one(n,m):
    code,k,name=facts[n-1001][:3]
    a=n-1001;d=card(n);ref=d/'ref';count=receipts(n)
    prev=old(n,d);pics=film_index(n);out=current(n);cost,fr=m[k]
    pre=ref/'原作观察.md';menu=ref/f'menu34_F{fr}.png';learn=take(LEARN[a]);src=NAMES[a]
    ff,m1=info(n);ff.close()
    title='# '+name;profile=f'李逍遥 · c1_X48B-01 · k{code} · 游戏对象 {k} · 菜单 MP {cost}'
    line=f'**当前交付口径**　个人技能　{count} 次有效进程　'
    line+=('Unity '+out.name+' 双版替身候选' if out else '双版已导出待重开' if progress.rendered(n) else '新版双输出待完成')+'　正式批准版暂无'
    before=[title,'',profile,'',line,'',note[a],'',
        link(d,real(n),'原版游戏实录 · 原速')+'　'+link(d,menu,'34 级菜单原帧')+'　'+link(d,ref/'复玩索引.md','动作复玩')+'　'+link(d,idx/'README.md','个人目录'),'']
    if (ref/'初学实测.md').is_file():
        before+=[link(d,ref/'初学实测.md','初学后的第一战 · 菜单、出手与结果')+'　'+link(d,idx/'初学实测.md','17 招实测对照'),'']
    if out is None:
        preview=progress.rendered(n)
        if preview:
            before+=['**'+preview.parent.name+' · 双版已导出，隔离重开和归档待核，不可送拍**','',link(d,preview/f'k{n}_Wide_Composite.mp4','试算彩色版')+'　'+link(d,preview/f'k{n}_Wide_White.mp4','试算白模版')+'　'+link(d,preview/'source.zip','本次试算工程'),'']
    if n==1010:before+=[link(d,d/'ref/yuan_low/yuan_low_real.mp4','本工程对应实录 · 同伴低体力 +500')+'　'+link(d,d/'ref/低体力与起身.png','回写后才起身'),'']
    if out:
        label=out.name
        publish='　'.join([link(d,out/f'k{n}_Wide_Composite.mp4','彩色完整版 · 导演审看'),link(d,out/f'k{n}_Wide_White.mp4','白模参考版 · Seedance 动作'),link(d,out/f'k{n}_{label}_Unity.zip','Unity 可编辑工程')])
        before+=[publish,'',link(d,out/'说明.md','机位、时钟、重算和打开命令')+'　'+link(d,out/'双版复验.tsv','双版同源验证')+'　'+link(d,out/'重开实测.txt','重开实测'),'']
        valid=latest[n][1];packet=ref/valid/'原速记录.md'
        if packet.exists():before+=[link(d,packet,'实机复现 · 基线沿用或复验')+'　'+link(d,out/'逐帧对照.tsv','游戏帧与 Unity 帧')+'　'+link(d,out/'SHA256SUMS','候选指纹'),'']
    else:
        if not progress.rendered(n):before+=['彩色完整版 · 导演审看　待完成　｜　白模版 · Seedance 动作参考　待完成　｜　Unity 双版工程　待复验','']
    if pics:
        report=progress.verified(n,out)
        val=(f'已逐图核对 {len(report[4])} 张入选。'if report and report[4]else '尚无整组美术签收。')
        before+=[link(d,pics,'电影级特效图组 · Seedance 视觉候选')+'　'+val,'']
        main=progress.select(n)
        if main and main.exists():before+=['!'+link(d,main,'美术候选 · 非批准版'),'']
    else:before+=['电影级特效图组 · Seedance 视觉参考　待制作与复核。工程校准图单列。','']
    evidence=[(pre,'原作拆拍'),(ref/'证据条.png','证据条'),(ref/'习得.png','习得帧'),(learn/'capture.json','习得取材'),(learn/'inputs.txt','操作'),(learn/'console.txt','前后清单'),(ref/src/'原速记录.md','施法时钟')]
    timeline=optional(d,[(t,t.stem) for t in sorted(ref.glob('*.md')) if t.stem not in ('refs','原作观察','复玩索引')])
    state=['## 学习与使用','',titles[a],'',optional(d,evidence),'',f'{LEARN[a]} 为本次习得或最早查见的观察点。实机选择见 menu34 的 F{fr}。取 {src} 的本人动作指令 {m1["t"]/1000:.3f} 秒至数值回写 {m1["end"]/1000:.3f} 秒，首个后继画面 F{m1["first"]}，回写后继画面 F{m1["last"]}，MP {m1["mp0"]}→{m1["mp1"]}。不以晚期存档推定首次可选。首次实际施展与主线时间的区别见[习得时间线](../习得时间线.md)。','',timeline,'']
    if not pre.is_file():state+=['原速已留存。逐帧观察、反例与动作判断尚未冻结，以上只登记可用的实测线索。','']
    history=optional(d,[(d/'版本记录.md','问题、修改与复测'),(d/'独立复审.md','独立复审原件与指纹'),(prev,'旧版归档'),(ref/'refs.md','初查索引')])
    text=before+state+['## 版本与独立复审','',history,'']
    if (d/'独立复审.md').exists():text+=['审查只对对应版本有效。旧替身结论不转签新的双输出版或电影美术。','']
    for p in sorted((d/'Unity').glob('*/说明.md')):
        if p.parent!=out:text+=[f'- '+link(d,p,p.parent.name+' · 旧版或存档') ]
    text+=['']+progress.digest(n,out)
    doc(pathmd(n),'\n'.join(text))
    return count,pre.is_file(),out,pics
def run_catalog():
    take_names.cache_clear()
    m=menus();timing=['# 李逍遥 · 习得与使用时间线','','98 柔情版，按本组新游戏、传艺事件和正常战后升级分别取证。等级线和主线事件只表示本路线，不假定固定在哪个地点达到某级。','',
    '梦境中乘剑、旁观示范、本人列表新增、菜单选中、成功施放是五种证据。梦中是否可控、最早见到和首次可选如果没有连续画面，仍为未知。当前的「施展」列表示已见本人的独立可复核实例，不能倒推为故事里第一次施放。','',
    '从各招初始清单或习得存档走到该分支的首战，见[17 招初学实测](初学实测.md)。下表另存 34 级菜单，用来核对名称和位置。','',
    '|节点|身份变化或条件|原件|34 级菜单|本人施展|','|---|---|---|---|---|']
    top=['# 李逍遥 · 个人技能目录','','**98 柔情版 · c1_X48B-01 · Unity 人物动作**　[制作与验收进度](制作进度.md)　[造型来源](造型依据.md)　[习得时间线](习得时间线.md)　[34 级菜单](_internal/menu34.png)　[合击占位](合击待协作.md)','',
        '[17 招初学实测](初学实测.md)　[验收分项](../actions/验收分项.md)　[表演与反例](../actions/表演与反例.md)','',
    '当前个人菜单分母 **17**。初查 18 级菜单有 13 项，真元护体、天剑、金蝉脱壳和剑神当时只有升级条件线索。正常练至 34 级后，四项均在菜单逐项选中、施放，17 项现均有实录。合击待其他人物完成后再做。道具、他人代施和梦境动作不增加此分母。','',
    '每招只维护一个主工程。原版实录、导演彩色版、白模动作参考、电影级静帧和评审分开。旧版单层、慢放、同屏只留作历史。没有正式批准版。不绑定已有分镜和影片，按资产本身验收。','',
    '|独立技能|对象|菜单与消耗|实机进程|原作拆拍|双版工程|电影级静帧|本版复审|','|---|---:|---|---:|---|---|---|---|']
    stats={};rev=[];tags=[]
    for row in facts:
        n,k,name=row[:3]
        count,beat,out,pics=write_one(n,m);stats[n]=count,beat,out,pics
        cost,fr=m[k];d=card(n)
        first=link(idx,pathmd(n),f'k{n} {name}')
        readout=link(idx,d/f'ref/menu34_F{fr}.png',str(cost)+(' 起' if n==1014 else '')+' MP')
        uni=link(idx,out/'说明.md',out.name+' 候选') if out else '已导出待核'if progress.rendered(n) else '待双输出'
        verdict=progress.verified(n,out)
        art=link(idx,pics,(str(len(verdict[4]))+' 张入选' if verdict and verdict[4] else '候选待审')) if pics else '待制作'
        top+=[f'|{first}|{k}|{readout}|{count}|'+(link(idx,d/'ref/原作观察.md','查拍点') if beat else '待拆拍')+f'|{uni}|{art}|{progress.review(n,out)}|']
        if out:rev.append(n)
        if pics:tags.append(n)
    for n in (1004,1001,1005,1006,1007,1008,1009,1002,1010,1011,1012,1013,1014,1015,1016,1017,1003):
        a=n-1001;k=facts[a][1];m0=LEARN[a];cost,fr=m[k]
        timing+=['|'+link(idx,pathmd(n),facts[a][2])+'|'+titles[a]+'|'+link(idx,take(m0)/'capture.json',m0)+' · '+link(idx,take(m0)/'console.txt','队伍')+'|'+link(idx,card(n)/f'ref/menu34_F{fr}.png','F'+str(fr))+'|'+link(idx,real(n),NAMES[a])+'|']
    doc(idx/'习得时间线.md','\n'.join(timing))
    def rate(value):return f'{value}/17（{value*100/17:.1f}%）'
    top+=['','## 真实进度','',
        '- 本人菜单实测和技能操作覆盖 '+rate(17)+'。有效复玩至少两个进程 '+rate(sum(t[0]>=2 for t in stats.values()))+'。施放不等于全部条件、持续时间或正反结果已验明。',
        '- 原作逐拍稿 '+rate(sum(t[1]for t in stats.values()))+'。新版双版视频、同源对照和干净重开均有候选记录 '+rate(len(rev))+'。电影级静帧开始制作 '+rate(len(tags))+'。',
        '- 每招按工程与依赖、导出与归档两轮自动检查和一轮独立复审执行。可从人物资产下的李逍遥进入个人技能。左栏、同步播放与逐帧实测见[逐项检查进度](制作进度.md)。未替用户确认。',
        '- 武打、日常、受作用、情绪、双人表演另列。未完成调查的无名剧情动作、装备特有触发、未踏遍的支线、合击和未做的联演不追认通过，完整人物分母仍可能变化。','',
        '从左栏「人物资产 → 李逍遥 → 个人技能」选择招式。点招式名可以同步播放彩色和白模，展开招式可以逐项进入原始文件、证据、旧版和独立 Unity 工程。']
    progress.total(stats)
    doc(idx/'README.md','\n'.join(top));print('versions',rev,'still groups',tags,'2+ independent runs',sum(t[0]>=2 for t in stats.values()))
if __name__=='__main__':run_catalog()
