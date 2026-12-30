"""Per-action stage pages from checked releases and original timings."""
from recap import doc,progress,film_index,link,home,stage,sha,bundle,readonly_score
import pages,sys,gates,csv
import numpy as np
from floor_notes import shelf,works
def lookup(n):
    if n==2003 and (bundle(n,'spray03')/'SHA256SUMS').exists():return 'spray03'
    if n in (2001,2002,2003):return 'cuts05' if (bundle(n,'cuts05')/'SHA256SUMS').exists() else 'cuts03'
    return next((p.name for p in sorted((stage(n)/'Unity').glob('*'),reverse=True)if (p/'SHA256SUMS').exists()),None)
def meters(n,o,score):
    mo=np.loadtxt(o/'motion.tsv',skiprows=1)
    co=np.loadtxt(o/'contacts.tsv',skiprows=1)
    root=mo[:,2:5]
    distance=np.linalg.norm(root[:,(0,2)]-root[0,(0,2)],axis=1)
    base=[f'骨盆以米计。起点 X、Y、Z 为 {", ".join(f"{x:.3f}" for x in root[0])}。水平最大偏移 {max(distance):.3f} m（U{distance.argmax()}），结束时相对起点 {distance[-1]:.3f} m。骨盆最高 {root[:,1].max():.3f} m，最低 {root[:,1].min():.3f} m。','']
    if n==2003 and o.name.startswith('spray'):
        first=co[38,10:13];end=co[38,16:19]
        length=np.linalg.norm(first-end)
        gap=np.linalg.norm(co[38,13:16]-end)
        base+=[f'来者举坛仰饮，右臂将坛子送回身后。U38 口前至腕侧示意点的距离为 {length:.3f} m，白流前缘与该点相距 {gap:.3f} m。白流由粒子表示，目的是让演员接到来力方向。没有武器或垫头碰到手腕。','',
            '接触表沿用统一列名。此版 otherGrip 记录口前发射点，otherTip 记录喷流前沿的几何控制点，target 是接近左腕的瞄准点。U35 记录前缘起点，U36 首见粒子，U38 到达标记，喷流停下后坐标仍在。U45 躯干倾斜，U50 骨盆退距最大，U60 来者仍压在近处。','',
            '适用范围为李逍遥全身受击。陪练 U23–31 坛口和嘴唇有细缝，指节局部进入坛颈，不能直接用作对方握坛特写。','']
    elif n in (2001,2002,2003):
        t=score['impact']
        left,grip,tip,other,edge,point=co[t,1:19].reshape(-1,3)
        ref,tip2=(grip,tip)if n==2001 else(other,edge)
        ratio=np.dot(point-ref,tip2-ref)/np.dot(tip2-ref,tip2-ref)
        gap=np.linalg.norm(point-ref-np.clip(ratio,0,1)*(tip2-ref))
        start=np.linalg.norm(co[0,4:7]-co[0,10:13])
        speed=np.linalg.norm(np.diff(co[:,7:10] if n==2001 else co[:,13:16],axis=0),axis=1)*50
        action='本人剑尖' if n==2001 else '来剑剑尖'if n==2002 else '来方垫头'
        note={2001:'用对手衣前定位，U38 剑尖掠过，U40 进入余势。剑尖没有入体设计。衣料和人体的厚度不可从轴线倒算。',2002:'取李方格挡点到来剑轴线。U39 已初搭，U42 二剑相压，U45 松开退让。替身为中心线接近的排练示意，正式道具需另留锋厚，原作仅证防御后仍有扣血。',2003:'旧版退回。垫头在 U33–35 穿过左腕，U38 是相对躯干标记的最近点。原作来势为口前喷流，软垫预演不得用作原作参照。'}[n]
        base +=[f'首帧双方手上定位点相距 {start:.3f} m。{action}相邻采样速度的最高值为 {max(speed):.2f} m/s，在 U{speed.argmax()}→{speed.argmax()+1}。U{t} 的排练目标点位于 {", ".join(f"{x:.3f}" for x in point)} m，距{action} {np.linalg.norm(point-tip2):.3f} m，距该段轴线 {gap:.3f} m。','',note,'','场地右侧为李，左侧为对手。兵器长度、假人和速度均为测试参数。画面内无第二条飞剑或法术伤害。保持跨轴标记，复用时重查脚底支点、剑尖净空和受方响应。','']
    if (o/'ground.tsv').exists():
        heights=np.loadtxt(o/'ground.tsv',skiprows=1)
        assert heights.shape==(len(mo),11)
        lowest=np.min(heights[:,1:])
        labels=['左手','右手','左小臂','右小臂','左腿','右腿','左鞋','右鞋','衣摆','其余部位']
        minimal=lambda u:'、'.join(labels[j] for j,h in enumerate(heights[u,1:]) if abs(h)<=.002) or '无 2 毫米内的接地点'
        base +=[link(stage(n),o/'ground.tsv','逐帧离地表')+f'　以实际网格顶点的最低高度计算，单位米，不含接触阴影。全段最低点 {lowest:.5f} m。','',
              '　'.join(f'U{u} {minimal(u)}'for u in score['beats'][-5:]),'']
    if (o/'limbs.tsv').is_file():
        base+=[link(stage(n),o/'limbs.tsv','双侧关节实测')+'　从左到右依次是两侧的肩、肘、腕、髋、膝、踝，XYZ 单位为米。','']
    return base
def write(n):
    w=works[n];d=stage(n);r=d/'ref';v=lookup(n)
    from moments import adjust,captions
    corrected=(r/'时点复验.png').is_file()
    if corrected:adjust(n,w)

    md=d/(d.name+'.md')
    head=[f'# {w["name"]}','',f'李逍遥　c1_X48B-01　k{n}　{w["kind"]}　{w["era"]}。名称用于描述动作。','',
          link(d,shelf/'README.md','人物动作总览')+'　'+link(d,r/(w['take']+'.mp4'),'原作原速')+'　'+link(d,r/'原作观察.md','原作逐拍与近部')+'　'+link(d,r/'复玩索引.md','复玩、输入与版本'),'']
    replay=r/'修订后复玩.md'
    if replay.is_file():head+=[link(d,replay,'修订后重新进入游戏 · 核对画面与时钟'),'']
    palm=r/'右手复玩记录.md'
    if n==2006 and palm.is_file():
        head+=[link(d,palm,'退步至撑地 · 右手调整后的原作时序复验'),'']
    if not v:
        doc(md,'\n'.join(head+[w['source'],'','目前为原片记录。替身与独立审查未完成。']))
        return
    o=bundle(n,v);pr=home/f'runtime/open_r{n}_{v}/C1Motion'
    q=readonly_score(n,pr)
    assert q['name']==w['name'] and q['take']==w['take']
    pages.dual_guide(n,v,q)
    art=film_index(n,o)
    header=head+[f'**{v} · 替身预演**　'+link(d,o/f'k{n}_Wide_Composite.mp4','彩色全景')+'　'+link(d,o/f'k{n}_Wide_White.mp4','白模全景')+'　'+link(d,o/'说明.md','打开命令、角度和逐帧')+'　'+link(d,o/f'k{n}_{v}_Unity.zip','独立 Unity 包'),'']
    if art:header+=[link(d,art,'真人质感图组与取舍'),'']
    header+=['## 先看原片','',w['source'],'','!'+link(d,r/'原作分解.png','原作分解'),'','## 这一次怎么演','',w['direction'],'',
             '改编边界　'+w['limits'],'','!'+link(d,o/('sequence/Wide_Composite_%04d.png'%q['peak']),'替身排练 · 固定全景'),'',
             '## 时钟与身体','',link(d,o/'逐帧对照.tsv','实机 F 与排练 U')+'　'+link(d,o/'motion.tsv','身体')+'　'+link(d,o/'contacts.tsv','两方接触')+'　'+link(d,o/'transition.tsv','衔接记录'),'',
              '|U|排练秒|原片 F|原片秒|当前变化|全景|白模|','|---:|---:|---:|---:|---|---|---|']
    rows=list(csv.reader((o/'逐帧对照.tsv').read_text('utf-8-sig').splitlines(),delimiter='\t'))[1:]
    for u,label in zip(q['beats'],q['captions'],strict=True):
        a,b,ff,ms=rows[u][:4]
        if corrected:label=captions.get(n,{}).get(u,label)
        header+=[f'|{a}|{float(b)/1000:.3f}|{ff}|{float(ms)/1000:.3f}|{label}|'+link(d,o/f'sequence/Wide_Composite_{u:04}.png','彩色')+'|'+link(d,o/f'sequence/Wide_White_{u:04}.png','白模')+'|']
    header+=['','## 空间和衔接','',*meters(n,o,q),w['nextcue'],'','## 验收','']
    a,b,ind=progress.mark(n,o);folder=d/'_internal/检查'/v
    header+=[f'工程 {a}　导出 {b}　独立动作 {ind}　正式未批准。','']
    web=progress.web_evidence(n,o)
    snapshot=d/'_internal/检查'/('counter03' if 2016<=n<=2018 else 'counter02' if 2012<=n<=2015 else 'inn05')/'首审原稿/README.md'
    if snapshot.exists():header+=[link(d,snapshot,'首次审查时的原作说明与拆拍'),'']
    if web:header+=[link(d,web,'左栏、刷新与双版逐帧实测'),'']
    for report,label in [(folder/'工程检查.md','依赖与重开'),(folder/'导出检查.md','双版和归档'),(d/'支撑核查.md','支点与关节复算'),(d/'独立复审.md','独立意见'),(d/'版本记录.md','修订记录')]:
        if report.exists():header+=[link(d,report,label),'']
    header +=['本页只涉及李逍遥。陪练为反应与距离标记，不登记为其他人物的动作或造型。']
    doc(md,'\n'.join(header).replace('ref/原作分解.png','ref/时点复验.png') if corrected else '\n'.join(header))
def index():
    body=['# 李逍遥 · 人物动作','',link(shelf,shelf.parent/'skills/README.md','17 项个人技能')+'　'+link(shelf,shelf.parent/'skills/习得时间线.md','习得与使用')+'　'+link(shelf,shelf.parent/'skills/制作进度.md','技能进度'),'',
        '[验收分项](验收分项.md)　[表演与反例](表演与反例.md)','',
        '先看实机里谁先动，再看演员怎样把这一拍接过去。以下动作名只作工作名。F 是原作刷新帧，U 是每秒 50 帧的表演时间线，两边分开读。','',
        '|动作|场景|原片|工程与双版|工程|导出|独立动作|电影美术|','|---|---|---|---|---|---|---|---|']
    for n,w in works.items():
        if not next(shelf.glob(f'k{n}_*'),None):continue
        d=stage(n);v=lookup(n);md=d/(d.name+'.md');raw=d/'ref/原作观察.md'
        anchor=link(shelf,md,f'k{n} '+w['name']) if md.is_file() else w['name']
        seen=link(shelf,raw,'复玩')if raw.exists()else'待查'
        o=bundle(n,v)if v else None
        proof=link(shelf,o/'说明.md',v)if o and (o/'说明.md').exists()else'待封包'
        a,b,status=progress.mark(n,o);verdict=progress.verified(n,o)
        film=d/'cinema/图组.md'
        grade=verdict[1] if verdict else '未审'
        if film.is_file():grade=link(shelf,film,grade)
        body+=[f'|{anchor}|{w["era"]}|{seen}|{proof}|{a}|{b}|{status}|{grade}|']
    body+=['','替身用于排练。正式批准、精模与人物库功能分别核对，未代替用户作决定。战斗菜单、防御结果和真人接触的判断分开记录。']
    doc(shelf/'README.md','\n'.join(body))
if __name__=='__main__':
    ids=[int(v) for v in sys.argv[1:]] or list(works)
    index()
    for n in ids:
        write(n)
        if lookup(n):
            gates.run(n,True,lookup(n))
            write(n)
    index()
