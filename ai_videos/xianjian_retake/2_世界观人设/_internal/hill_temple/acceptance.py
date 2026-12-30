"""环境分项 v2。读独立审查原件和正式资产，派生两张实例表及三张空间表，进度不写回资产。"""
from district import *
from dossier import home_file,figures,details
from datetime import datetime
from collections import Counter
import re,yaml,hashlib
WEIGHTS=(20,20,10,15,15,10,5,5)
CRITERIA=[
 ('原著还原度','实机复走、路向、地标和可见事实一致，推断标明依据。','实机格与帧、地标、接缝、正式图'),
 ('空间结构与尺度','实测建成尺寸、邻接、方向、层高、通道和人体比例。','工程几何、位置、通路、静态净空'),
 ('家具和道具','固定物数量、用途、朝向、状态和使用余量。','实机帧、布局、物件几何、触及点'),
 ('材质与光影','逐向核对粗糙度、纹理尺度、反射、曝光与两时段明暗。','材质、贴图、光源、摄影机、色值'),
 ('电影美术质量','多角度构图、远中近景、细节与地域特征足以支持近看。','定装五向、实渲、全景、细部'),
 ('基础拍摄可用性','站位转身、门洞、静态可达性、遮挡和基准机位实际可用。','等身标尺、地面、碰撞、基准机位'),
 ('环境资产完整性','正式字段、版本、状态、来源、视图、摘要、层级和交接。','正式登记、schema、交接、文件'),
 ('页面及工程可用性','从层级进主页、预览、实例下载、打开文件并查资源依赖。','页面、响应文件、工程摘要与开档')]
SCOPES={'hill':'hill','temple.court':'temple','temple.hall':'shrine_hall','@hill':'hill','@temple':'temple'}
TARGETS={'hill':['hill','@hill'],'temple':['temple.court','@temple'],'shrine_hall':['temple.hall']}
STATES={'通过','待审','证据不足','未通过'}
META=HERE/'reviews'
def entries(text):
    out={}
    for raw in text.splitlines():
        parts=[p.strip() for p in raw.strip().strip('|').split('|')]
        if len(parts)!=6 or parts[0]not in SCOPES:continue
        key,num,decision,path,issue,test=parts
        assert decision in STATES and num.isdigit() and 1<=int(num)<=8 and all((path,issue,test)),raw
        assert (key,int(num))not in out
        out[key,int(num)]=(decision,path,issue,test)
    return out
def hashes(k):
    return [sha(p)if p.is_file()else '' for p in [master(k),layout(k),*(home_file(k,n)for n in ANG)]]
def review_rows():
    result=[]
    for p in META.glob('*/audit.json'):
        w=p.parent
        if not(w/'frozen.txt').exists() or not (w/'interaction.json').exists():continue
        z=load(p);record=w/'report.md';start=load(w/'start.json')
        assert z['report']==sha(record) and z['thread']==load(w/'interaction.json')['thread']
        raw=record.read_text('utf-8-sig')
        head=yaml.safe_load(raw.split('---',2)[1])
        assert head['worker_id']==w.name and head['status']=='complete'
        task=load(w/'scope.json')
        marks=entries(raw)
        assert sorted(marks)==sorted((q,int(i))for q,items in task['check'].items() for i in items),w.name
        anchor=load(w/'registry.json')
        group=[anchor['project']['sha256'],anchor['layout']['sha256'],*(anchor['files'][q]['file']['sha256']for q in ANG.values())]
        result.append((start['time'],start['version'],w.name,start['area'],head['verdict'],task,marks,group))
    return sorted(result)
def current(k,signatures=None):
    proof=ROOT/'checks'/(k+'.json')
    if not proof.is_file():return {}
    d=load(proof);home=load(REG)['environments'].get(k,{})
    a=signatures if signatures is not None else hashes(k)
    if (d.get('project')==a[0] and d.get('layout')==a[1] and d.get('views')==home.get('views')and home.get('blender',{}).get('sha256')==a[0]):return d
    return {}
def inherited(q,no,version,ticket):
    # 只有实际写明依赖未变且能举证的旧栏才保留。原报告始终不改。
    lease=ROOT/'复核沿用.md'
    if not lease.exists():return False
    for line in lease.read_text('utf8').splitlines():
        fields=[v.strip()for v in line.strip().strip('|').split('|')]
        if fields[:4]!=[q,str(no),version,ticket] or len(fields)!=7:continue
        note,source,sha0=fields[4:]
        assert len(note)>12 and sha(HERE/source)==sha0
        return True
    return False
def evaluated(signatures=None):
    rows={q:{i:('待审','—','尚无独立结论','首审',None)for i in range(1,9)}for q in SCOPES}
    closed=set();history=[];marked=set()
    versions=signatures or {k:hashes(k)for k in TITLES}
    for time,version,name,k,verdict,task,marks,group in review_rows():
        live=version==REV and group==versions[k]
        summary=Counter()
        for (q,no),choice in marks.items():
            if not live and not (choice[0]=='通过' and inherited(q,no,version,name)):continue
            if rows[q][no][0]=='通过'and choice[0]!='通过':closed.discard(q)
            rows[q][no]=(*choice,name);summary[choice[0]]+=1
            marked.add(q)
        if live and task['phase']in ('终审','终审补证')and verdict=='PASS':
            for q in task['check']:
                if all(v[0]=='通过'for v in rows[q].values()):closed.add(q)
        history.append((name,version,k,task['phase'],verdict,dict(summary)))
    return rows,closed,history,marked
def ratio(done,n):return f'{done}/{n}（{100*done/n:.1f}%）' if n else '0/0，暂无已审样本'
def report():
    signatures={k:hashes(k)for k in TITLES}
    rows,closed,history,marked=evaluated(signatures)
    points={q:sum(WEIGHTS[i-1]for i,r in v.items()if r[0]=='通过')for q,v in rows.items()}
    number=[sum(row[d][0]=='通过' for row in rows.values())for d in range(1,9)]
    c={k:current(k,signatures[k])for k in TITLES}
    approved={k for k,b in c.items() if b.get('final')and NODES[k]in closed and '@'+SITES[k]in closed}
    ins={s for s in BOTH if all(k in approved for k in TITLES if SITES[k]==s)}
    modeling=sum(master(k).is_file() and layout(k).is_file() for k in TITLES)
    totalImg=0
    from PIL import Image
    seen=set()
    for k in TITLES:
        for d in ANG:
            pic=home_file(k,d)
            if not pic.is_file():continue
            with Image.open(pic)as im:
                w,h=im.size;im.verify()
            a=sha(pic)
            if w>=1280 and h>=720 and w>h and a not in seen and load(HERE/'photo'/k/VIEWS[k][d]/'receipt.json')['sha256']==a:
                totalImg+=1;seen.add(a)
    done=sum(p==100 for q,p in points.items() if not q.startswith('@'))
    inspected=len({k for _,ver,k,phase,verdict,_n in history if phase=='首审'})
    upgrades={k for _,ver,k,phase,verdict,_n in history if ver==REV and '复审'in phase}
    rechecked=sum(points[NODES[k]]==100 for k in upgrades)
    average=sum(points.values())/5
    date=datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %z')
    a=['# 十里坡及山神庙｜环境验收进度','',f'{date}　交付版本 {REV}　依据本剧《环境资产并行制作》模板第九、十、十三节。以下原件以组内路径标识。','',
       f'**综合 {sum(points.values())}/500（{average:.1f}%）**。三个空间、两个基准实例分别计分，五表等权。分项只累计有有效原始证据的独立通过项。','',
       '| 分项 | 权重 | 通过表数 | 验收依据 |','|---|---:|---:|---|']
    for i,(name,why,deps) in enumerate(CRITERIA):a.append(f'| {name} | {WEIGHTS[i]}% | {ratio(number[i],5)} | {why} |')
    a.extend(['',f'- 建模文件覆盖 {ratio(modeling,3)}，五向原图 {ratio(totalImg,15)}，球面全景 {ratio(sum((stage(k)/"panorama"/(k+".json")).is_file()for k in TITLES),3)}。',
        f'- 独立首审覆盖 {ratio(inspected,3)}，当前版独立增量复审覆盖 {ratio(len(upgrades),3)}，八项通过占已复审空间 {ratio(rechecked,len(upgrades))}。正式 schema 实测 {ratio(sum(bool(x.get("schema"))for x in c.values()),3)}，页面 {ratio(sum(bool(x.get("web"))for x in c.values()),3)}。',
        f'- 独立终审通过 {len(closed & set(NODES.values()))}/3 空间，{len(closed & {"@hill","@temple"})}/2 实例。最终验收 {ratio(sum(NODES[k]in closed and "@"+SITES[k]in closed for k in TITLES),3)}。正式发布 {len(approved)}/3 空间、{len(ins)}/2 实例。',
        '', '## 分工与版本','', '最早两张旧卡均待验收，正殿此前没有独立主页。旧进度及早期测试在 evidence/v1/范围调整前进度.md 保留。原始首审按工单存档，已通过且依赖未变的分项逐条列入本版复核沿用表。当前发布器另查最后两份报告与同版图件，分项表不改写该结论。',
        '', '只交付空景及静态几何校核。原有下游引用不改动。动态表演和 Unity 不在本批范围。','',
        '| 空间 | 实机可走格和连接 | 工程及摘要前 12 位 | 五视图实渲 | 静态标尺 | 交接 |','|---|---|---|---:|---|---|'])
    for k in TITLES:
        root=stage(k);site=SITES[k];obj=root/(site+'_walk.json')
        g=load(obj).get(k)if obj.exists()else None
        real=load_grid(k)
        v=sum(i.is_file()for i in figures(k).values())
        links=f'{TITLES[k]} · {NODES[k]} · game/loop_{k}1/walk.json'
        cells=f"{len(real['seen'])} 格"+('、'+str(g['neighbours'])+' 边'if g else '，待量测')
        blend=f'{version(k)}/{site}.blend · '+signatures[k][0][:12]
        check=f'{version(k)}/clearance/{k}.json'if (root/'clearance'/(k+'.json')).is_file() else '待实测'
        handoff=f'{version(k)}/说明/{k}.md'if (root/'说明'/(k+'.md')).is_file() else '整理中'
        a.append(f'| {links} | {cells} | {blend} | {v}/5 | {check} | {handoff} |')
    for q,k in SCOPES.items():
        label='基准实例 · '+NAMES[k] if q.startswith('@')else '空间 · '+TITLES[k]
        a.extend(['',f'## {label}　{q}　{points[q]}%','',f'版本 {version(k)}　工程 {signatures[k][0][:12]}　布局 {signatures[k][1][:12]}　独立终审'+('已签收' if q in closed else '待审'),'',
          '| 分项 | 依赖 | 状态 | 独立审查人及证据 | 问题或结论 | 复测 |','|---|---|---|---|---|---|'])
        for n,(name,why,deps)in enumerate(CRITERIA,1):
            state,path,issue,test,actor=rows[q][n]
            evidence=f'reviews/{actor}/report.md · {path}' if actor else '尚无独立签收'
            a.append(f'| {n} {name} | {deps} | {state} | {evidence} | {issue} | {test} |')
    a+=['','## 审查与修复记录','']
    if not history:a.append('首轮独立审查尚无已归档报告。')
    applied=load(ROOT/'落实记录.json') if (ROOT/'落实记录.json').exists()else {}
    for actor,ver,k,phase,verdict,st in history:
        a.append(f'- reviews/{actor}/report.md　{TITLES[k]}　{ver}　{phase}　{verdict}　计入记录 {st}　'+applied.get(actor,''))
    if (ROOT/'修订依据.md').exists():
        a+=['',f'本组 {REV}/修订依据.md、{REV}/复核沿用.md 和 {REV}/两版依赖实测.json 记录修订和沿用依据。最新分项以原始签收单为准。']
    a+=['','- 联景曾有五处边缘接缝探针失去承托，已改为接缝共点对齐。以每版 joined.json 实测为准。',
        '- 山径下层树干和上层树枝曾妨碍通行。按三角面碰撞复测后移除冲突株。湿土镜面、路旁近草、板根与露叶已调整。',
        '- 外坪调整井缘地表及山嘴岩脚，补下层盘道外树林。殿内补残灯、旧匾、破栅与砖面磨损。工程使用同一门窗和屋面。',
        *(['- 复走后将外坪台面延至两排，修复西中窗下两处木板破损的轮廓。殿内补西墙矮方木件，复核四足落地，重做陶像、铜炉双耳及木牌。未能从实机确认的用途和细节已单列。'] if REV=='m11' else []),
        '- 建模和照片由作者检查，不自动计入八项得分。未通过、证据不足、修改及连带项单独复核。','']
    tmp=HERE/'进度.new';tmp.write_text('\n'.join(a),'utf8',newline='\n');tmp.replace(HERE/'进度.md')
    print('五表',points,'加权',average,'终审',sorted(closed),'发布',sorted(approved),'图片',totalImg,'/15')
if __name__=='__main__':report()
