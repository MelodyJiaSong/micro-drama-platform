"""从交付件回读的技术页。说明文字独立维护，签核不得从文件存在推断。"""
from book import *
from chart import parse
def vec(r,prefix):return '('+', '.join(f'{r[prefix+a]:.3f}' for a in 'XYZ')+')'
def at(seconds):return f'{seconds:.3f} s'
def sline(f):return f'U{f} · {at(f/30)}'
def seconds(raw):return f'{float(raw):.3f} 秒'
def part(rev,cue,title,base=None):
    q=qload(rev,cue)
    p=outpath(rev,cue,base)
    take=M/'takes'/rev/cue
    src=load(take.parent/'source.json')
    pack=C/src['artifact']
    assert pack.exists() and digest(pack)==src['archiveSha']
    return p,take,q,src,pack
def mainlinks(rev,cue,title,base=None):
    p,take,q,src,pack=part(rev,cue,title,base)
    return f"""| 彩色版 · 导演审看 | 白模版 · Seedance 动作参考 |
|---|---|
| {inline(p/'Master.png','导演审看峰值',432)} | {inline(p/'white.png','白模峰值',432)} |
| **{ref(p/'color.mp4','播放彩色')}**　{filelink(p/'color.mp4','下载 MP4')} | **{ref(p/'white.mp4','播放白模')}**　{filelink(p/'white.mp4','下载 MP4')} |

{filelink(pack,'下载 Unity 工程 '+rev)}　·　{ref(C/'C6Motion/README.md','怎么打开和改动作')}　·　{ref(C/'实机索引.md','历轮原片')}　·　{ref(C/'交付核对.md','交付进度')}

两版同一 Master 全景、U0–{q['last']}，{seconds(q['tracks']['color']['stream']['duration'])}，30 fps，1280 × 720，无声。Unity 为比例替身。观察细节在工程中调 Playback Speed 至 0.25，暂停后输入同一帧号切换 White。"""
def filmstrip(candidate,art,subtitle='电影美术 · 候选',notes=''):
    d=candidate.parent
    s=['## '+subtitle,'',notes,'']
    for p,label,timing,scope in art:
        if not p.is_file():continue
        s+=['### '+label+'　'+timing,'',scope,'',inline(p,label),'']
    return '\n'.join(s)
def gallery(rev,cue,title,base=None):
    p,take,q,src,pack=part(rev,cue,title,base)
    names=[('Front','正面'),('Side','侧面'),('Back','背面'),('ThreeQuarter','前侧四分之三'),('Top','空间俯视'),('Master','固定全景'),('Detail','局部'),('Contact','作用点'),('bare','去动态特效'),('core','核心层'),('white','白模'),('Master','全层')]
    result=[f"## 同帧空间对照 · {sline(q['peak'])}",'','Unity 逐机渲染。点入单张可检查原图。最后四幅使用同一固定主机位和时间。','']
    for i in range(0,len(names),4):
        subset=names[i:i+4]
        result+=['| '+' | '.join(l for n,l in subset)+' |','|---|---|---|---|','| '+' | '.join(inline(p/(n+'.png'),l,216) for n,l in subset)+' |','']
    result+=['### 顺序看动作','','固定全景原图。U 号为工程帧号，秒数从该条起点开始。','']
    frames=sorted(p.glob('f????.jpg'))
    assert frames and int(frames[-1].stem[1:])==q['last']
    for i in range(0,len(frames),3):
        batch=frames[i:i+3]
        row=[sline(int(k.stem[1:])) for k in batch]
        result+=['| '+' | '.join(row)+' |','|'+'---|'*len(batch),'| '+' | '.join(inline(k,label,286) for k,label in zip(batch,row))+' |','']
    result+=['### 运动分析','','世界坐标，+Y 向上。箭头和图例只在此图。灰线是特写机跟踪的位置，视线另记于 pose.csv 的 look。', '',inline(p/'analysis.png','轨迹与时标'),'']
    return '\n'.join(result)
def audit(rev,cue,title,driver,frames,base=None):
    p,take,q,src,pack=part(rev,cue,title,base)
    pose=parse(take/'pose.csv');blades=parse(take/'swords.csv');contact=parse(take/'contact.csv')
    pk=q['peak'];r=pose[pk]
    def span(k,rows):return tuple(x(rows) for x in (min,max)) if rows else (0,0)
    visible=[x for x in pose if x['visible']]
    def bounds(key,rows):return '，'.join(f"{a} {min(r[key+a] for r in rows):.2f} 至 {max(r[key+a] for r in rows):.2f}" for a in 'XYZ')
    line=[f"## 复用与复测 · {rev}",'',
          f"工程 C6Motion，Unity {q['driver'][0]}，{q['driver'][2]}。打开 C6 菜单的 Open stage，选 Motion desk → {title}（{cue}）。驱动位于 Assets/C6/{driver}，拍点在 Score.cs，编辑入口在 C6Player 与 Inspector。场内 1 格为 1 米，地面 Y = 0，原点为测试中心。默认面向 −Z。分镜、联演和真人精模另验。",'',
          f"Master 位置 {vec(r,'camera')}，朝向 {vec(r,'forward')}，垂直视野 {r['fov']:.2f}°。固定相机，改机位或动作后两版都须重算。彩色保留材质和环境，白模替换哑光材质并关闭装饰。工程默认种子 43。",'']
    if visible:line+=[f"可见骨盆范围　{bounds('hip',visible)} 米。",'']
    if blades:line+=[f"剑尖经过范围　{bounds('tip',blades)} 米。每一把另存握点、尖端和柄头，实体剑与飞行轨迹分层。",'']
    line+=["| 定位帧 | 骨盆 | 本人右掌 | 本人左掌 | 动作参考点 | 剑数 |","|---|---|---|---|---|---:|"]
    for f in sorted({0,*frames,pk,q['last']}):
        r=pose[f]
        xyz=[vec(r,a) if r['visible'] else '角色离画' for a in ('hip','rPalm','lPalm')]
        line+=[f"| U{f} | "+' | '.join(xyz+[vec(r,'focus'),str(int(r['blades']))])+' |']
    line+=['','参考点来自 Contact 镜位。实际兵刃位置由同帧 swords.csv 查证。几何检查采用骨段和基本碰撞体，只覆盖数值表里的接触点，衣物细部、扭腕和剪影另看画面。','']
    important={'groundR':'右脚底','groundL':'左脚底','coreMargin':'剑至躯干','headMargin':'剑至头','oppositePalm':'剑至另掌','tableGap':'案面','stepFootGap':'门槛','spiderMargin':'目标','tipY':'剑尖高度'}
    limits=q['limits']
    if limits:
        line+=['　·　'.join(f"{label}最小值 {limits[k][0]:.3f} m（U{limits[k][1]}）" for k,label in important.items() if k in limits),'']
    line+=['### 同源与文件校验','',
           f"确认两条逐帧记录与姿态表一致，含骨架、相机、跟踪点和时标。{q['editTest']}。导出 H.264，yuv420p，CRF 16，帧组长度 30。",'',
           '| 版本与材料 | 复核 | SHA-256 |','|---|---|---|']
    for k,label in (('color','彩色'),('white','白模')):
        x=q['tracks'][k];stream=x['stream']
        assert x['sha256']==digest(p/x['file'])
        play=take/(k+'.played.json')
        qty=f"{x['decoded']}/{q['frames']} 帧，黑场 {len(x['black'])}，材质异常 {len(x['broken_material'])}"
        if play.exists():
            ev=load(play)
            assert ev['sha256']==x['sha256'] and ev['ended']
            qty+=f"。网页 1× 到尾，回拖 {ev['seek']:.3f} s，浏览器报丢 {ev['dropped']} 帧"
        else:qty+='。正式网页原速实播待核'
        line+=[f"| {label} | {qty} | "+chr(96)+x['sha256']+chr(96)+' |']
    for name,detail,sha in [('工程包',rev,src['archiveSha']),('动作和相机','两版逐行比较',q['sameFrameCSV']),('兵刃','世界坐标',q['swordCSV']),('接触','逐帧测量',q['contactCSV'])]:
        line+=[f"| {name} | {detail} | "+chr(96)+sha+chr(96)+' |']
    line+=['','本地证据根　'+chr(96)+str(take.relative_to(C).as_posix())+chr(96)+'。同级目录中的 source.json 逐项列出封包依赖。原始坐标见 pose.csv、swords.csv、contact.csv、screen.csv。签名与批准仅依据独立审稿原件和人工决定。','']
    return '\n'.join(line)
def timeline(segments):
    lines=['## 原片与表演对照','','F 号是存档片段内的变化帧，U 号是动作从 0 开始的本地帧。原作可见与影视调度分栏。','',
           '| 原片区间 | 实机可见 | Unity 区间 | 本次排演与接续 |','|---|---|---|---|']
    for k,a,b,note,u,v,design in segments:
        lines+=[f'| {k} F{a}–{b}　{stamp(k,a)}–{stamp(k,b)} | {note} | U{u}–{v}　{u/30:.3f}–{v/30:.3f} s | {design} |']
    return '\n'.join(lines)
def intro(cue,title,phase,rev,hero,opening,base=None):
    skills=cue.startswith('k')
    first=HOME_R/'baseline'/source_set(base or cue)[0]/'play.mp4'
    p=outpath(rev,cue,base)
    revlabel=f"候选 {rev} · 未批准"
    return f"""# {title}

**酒剑仙 · 醉道士**　c6_base-01　/　J43　/　{cue}　/　{phase}　/　{revlabel}

{opening}

{unite([(first,'实机原速'),(p/'color.mp4','彩色原速'),(p/'white.mp4','白模原速'),(C/'skills/README.md','技能目录'),(C/'behavior.md','动作总览')])}

{inline(hero,title+' · '+('电影美术候选' if skills else 'Unity 替身'))}

当前审核候选。原作还原、电影美术、工程复用、Web 归档和用户确认分开核对。{ref(C/'交付核对.md','逐项复核状态')}。

{mainlinks(rev,cue,title,base)}"""
def previous(work,items):
    result=['## 版本与独立复验','',work,'']
    for p,n,m in items:
        if p.is_file():result+=[f'- {ref(p,n)}　{m}']
    return '\n'.join(result)
def assemble(cue,sections):
    body='\n\n'.join(s.strip() for s in sections if s.strip())
    textfile(head(cue),body)
    print('动作页',cue,len(body))
