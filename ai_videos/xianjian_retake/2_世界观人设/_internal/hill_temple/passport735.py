"""在管理站内展示交付与原件对照。外链只取组内官方两实例和三机位。"""
from acceptance import *
from dossier import locked,levels_for
from ui_nav735 import DRAFT,DOCUMENT,LABEL,SCOPE,PAGES,SHORTS,ORIGIN,paths
from urllib.parse import quote
from pathlib import Path
import os,sys,re
from datetime import datetime
from collections import Counter
FOLD=HERE.relative_to(REPO).as_posix()
BLENDER=Path('C:/Program Files/Blender Foundation/Blender 5.2/blender.exe')
SCENE={'hill':'十里坡山径','temple.court':'山神庙外坪','temple.hall':'山神庙正殿','@hill':'山径基准实例','@temple':'山神庙基准实例'}
ANGLES={'front':'正向','reverse':'反向','side':'侧向','wide':'广角','plan':'俯视'}
CALLOUTS={
    'hill':'从镇口看见两条路，走过高草和岔树才能把它们连起来。往回看时，谷底还留着余杭的灯。',
    'temple':'上到坪前先辨西侧的井，再看低台与常开的正门。绕到山墙一侧，可以从木板缺口看到屋架。',
    'shrine_hall':'由亮处进殿，先看近处偏西的铜炉，再看北墙下的坐像和桌上的一只碗。转身回望，门洞仍然框住山谷。'}
PICKS_GAME={'hill':(3,6,0),'temple':(1,2,6),'shrine_hall':(0,1,5)}
FEATURES={'hill':['herb_vermilion','herb_violet'],'temple':['broken_wood','well_side'],'shrine_hall':['altar_detail','ceramics']}
VIS='管理站左栏'
def safe(s):
    return re.sub(r'\s+',' ',str(s)).replace('|','｜').replace('[','［').replace(']','］').strip()
def code(s):return chr(96)+str(s).replace(chr(96),'')+chr(96)
def rel(p):return str(p.relative_to(HERE)).replace(chr(92),'/')if p.is_relative_to(HERE)else p.relative_to(REPO).as_posix()
def run_cmd(k):
    assert BLENDER.is_file()
    cmd="& '"+str(BLENDER)+"' --factory-startup --disable-autoexec --python-exit-code 1 --python '"+str(REPO/'tools/open_environment.py')+"' -- xianjian_retake "+SITES[k]+" "+k+" front"
    return chr(96)*3+'powershell\n'+cmd+'\n'+chr(96)*3
def label(k):return '['+SHORTS[k]+']('+PAGES[k][1]+')'
def caption(k,d):return TITLES[k]+' · '+d
def img(p,alt):
    assert p.is_file() and p.is_relative_to(REPO)
    q=quote(p.relative_to(REPO).as_posix(),safe='')
    return '!['+alt+'](/api/media?path='+q+'&v='+sha(p)[:16]+')'
def row(*s):return '| '+' | '.join(map(str,s))+' |'
def table(head,items):
    return [row(*head),row(*(['---']*len(head))),*(row(*r)for r in items),'']
def overview(r,reg,rows,closed,history):
    out=[]
    scores={q:sum(WEIGHTS[n-1] for n,entry in values.items()if entry[0]=='通过')for q,values in rows.items()}
    checks={k:current(k)for k in TITLES}
    judged={q for q,items in rows.items()if all(v[0]=='通过'for v in items.values())}
    audited={k for who,ver,k,phase,verdict,counts in history if phase=='首审'}
    delta={k for who,ver,k,phase,verdict,counts in history if '复审'in phase and ver==REV}
    done={k for k in TITLES if {NODES[k],'@'+SITES[k]}<=closed}
    released={k for k in done if checks[k].get('final')}
    instances={s for s in BOTH if all(k in released for k in TITLES if SITES[k]==s)}
    verified={k for k in TITLES if checks[k].get('schema')}
    pages={k for k in TITLES if checks[k].get('web')}
    total=sum(scores.values())
    final=len(released)==3 and len(instances)==2
    title='已通过终审并发布' if final else ('独立终审已通过，待核实正式发布' if len(done)==3 else '制作与验收中')
    out.extend(['# 十里坡及山神庙','',f'《仙剑奇侠传》真人重拍　／　第 05 组环境　／　{REV}　／　**{title}**','',
    '从余杭镇沿两条山路上行，途经药草和路牌，到庙外找井，再从低台走进正殿。外坪和正殿共享一座木庙。','',
    '## 在资产库打开',''])
    out+=table(['空间与登记号','正式机位','实例下载'],[
        ['十里坡山径　'+code('hill'),label('hill'),label('hill_instance')],
        ['山神庙外坪　'+code('temple.court'),label('temple'),label('temple_instance')],
        ['山神庙正殿　'+code('temple.hall'),label('shrine_hall'),'与外坪共用山神庙工程']])
    out+=['在左栏依次展开 **AI Videos → 仙剑奇侠传 → 1_资产库 → 场景背景 → 仙剑世界 → 十里坡**。选择地点下的 **基准 · 实例** 可下载 Blender 工程和布局。山径机位在实例下，庙宇机位分别在外坪与正殿下。机位页可放大查看五向原图和实机样张。','',
          '本页在同一「十里坡」目录下，名称为 **'+LABEL+'**。','',
          '## 验收概况','',
          f'**{total}/500 分（{total/5:.1f}%）**　五张表等权计分，共 {sum(v[0]=="通过"for items in rows.values()for v in items.values())}/40 项有有效通过证据。最终验收按空间及所属实例的独立终审共同计算。','']
    out+=table(['指标','本次结果'],[
        ['建模覆盖','3/3 空间，2/2 母工程，6/6 简化级'],
        ['图片完整','15/15 写实原图，15/15 同机位工程对照，3/3 球面全景'],
        ['独立首审覆盖',f'{len(audited)}/3 空间'],
        ['本版增量复审覆盖',f'{len(delta)}/3 空间'],
        ['已复审空间八项通过',ratio(sum(NODES[k]in judged for k in delta),len(delta))],
        ['登记结构校验与页面实测',f'{len(verified)}/3 与 {len(pages)}/3'],
        ['独立终审',f'{len(closed & set(NODES.values()))}/3 空间，{len(closed & {"@hill","@temple"})}/2 实例'],
        ['最终验收',ratio(len(done),3)],['正式发布',f'{len(released)}/3 空间，{len(instances)}/2 实例']])
    unresolved=[(SCENE[q],i,entry)for q,items in rows.items()for i,entry in items.items()if entry[0]in ('证据不足','未通过')]
    if unresolved:
        out+=['### 当前待解决','']
        out+=table(['范围','分项','未关闭原因'],[[name,CRITERIA[i-1][0],safe(entry[2])]for name,i,entry in unresolved])
    if not final:
        if len(done)<3:out+=['待审项未计分。只有完成同版独立复核、整体终审和发布校验后，才将相应空间记为已发布。','']
        for k,v in checks.items():
            gaps=v.get('releaseGaps',[])+v.get('spatialGaps',[])
            if gaps:out+=['- '+TITLES[k]+'仍缺'+'、'.join(gaps)+'。']
        out+=['']
    else:out+=['本版没有尚未关闭的环境验收阻塞项。以下说明列出实机无法直接确认的部分及下游表演边界。','']
    out+=['## 从实机到空景','',
        '每处先列 PAL98 柔情版的实机停步画面，再按相同方向并排展示写实定装与 Blender 工程空景。左图用于判断外观与摄影气氛，右图用于核对位置和遮挡。原作没有给出现实尺寸，实物位置以本版米制工程和布局为准。','']
    return out
def gallery(k,reg):
    folder=stage(k);home=reg['environments'][k]
    layoutData=load(layout(k))[k]
    shots=[]
    for ix in PICKS_GAME[k]:
        run,j,tag=SAMPLING[k][ix]
        g=HERE/'game'/('loop_'+k+str(run))
        it=load(g/'walk.json')[j]
        p=g/it['frame']
        assert sha(p)==it['sha256']
        name=f"{tag} · S{it['map']} ({it['u']:g},{it['v']:g})"
        shots.append((name,img(p,name)))
    out=['### '+TITLES[k]+'　'+code(NODES[k]),'',CALLOUTS[k],'']
    out+=table([x[0]for x in shots],[[x[1]for x in shots]])
    images=[]
    for a,desc in ANG.items():
        f=home_file(k,a);v=home['views'][desc]
        rec=load(HERE/'photo'/k/VIEWS[k][a]/'receipt.json')
        assert sha(f)==v['sha256']==rec['sha256']
        assert rec['width']>=1280 and rec['height']>=720
        actual=figures(k)[desc]
        images.append([ANGLES[a],img(f,caption(k,desc+'定装')),img(actual,caption(k,desc+'工程视图'))])
    out+=table(['视向','写实定装','工程机位'],images)
    from dossier import DETAILS
    tags=FEATURES[k]
    out+=table([DETAILS[k][d]for d in tags],[[img(folder/'details'/(d+'.png'),caption(k,DETAILS[k][d]))for d in tags]])
    if k=='shrine_hall'and (folder/'fixture.json').is_file():
        shot=HERE/'evidence/resume743/west_wood/006.png'
        assert sha(shot)==load(shot.parent/'walk.json')[6]['sha256']
        out+=['沿西墙由门向里，能依次找到立灯、倒匾、横倒的残灯、矮方木件和断栏。实机画面能辨认小方板与短足，用途未明。','']
        out+=table(['实机 · 西墙下的矮木件','侧看全貌','木脚与横灯'],[[img(shot,'实机停步 39,6'),img(folder/'close/west_wall.png','工程西墙一带'),img(folder/'close/west_foot.png','工程木脚落点')]])
    out+=table(['另一时段 · '+('清晨'if k=='hill'else '三更'),'静态站位与通道'],[[
        img(folder/'alternate'/(k+'.png'),caption(k,'另一时段')),img(folder/'clearance'/(k+'_map.png'),caption(k,'落点与静态净距'))]])
    out+=['**'+TITLES[k]+' · 球面全景展开**','',img(folder/'panorama'/(k+'.png'),caption(k,'球面展开')),'']
    return out
def setup(reg):
    byPath={a['path']:a for a in reg['assets']if a['id'].startswith(PFX)}
    join=load(ROOT/'joined.json')
    portal=load(stage('temple')/'threshold.json')
    grade=load(stage('temple')/'stone_landings.json')
    out=['## 空间与状态交接','',
        '游戏右下对应工程 +X，右上对应 +Y。+Z 向上，单位为米。坐标由可见轮廓和可走格换算。亮度、季候、细部植物、远山及不可见的梁架是复原设计。','',
        '- **山径**　S7／004。自镇侧 (175,63) 向西北上行，路牌旁转至 S8 (103,14)。止血草在 (64,48)，龙涎草在 (93,−22)。采集后可分别隐藏植株。与镇景联用时关闭 06 接景集合。镇内位置由相邻场地另校。','- **庙坪**　S8／005。靠东山口接山径，西侧有井。南面下坡另有枯树、矮几、白瓶和浅盘。门前 (76…77,11) 朝右上进庙。屋后能绕行。','- **正殿**　S12／019。由 (46,17) 入殿。空间目录内中心 (0,5.77,2.789) 已折算到相邻端点，场景中不要再移物件。倒匾残字按「有求必應」复原，原画无法逐字确认。','',
        f'山径为组内零点，庙工程整体平移 ({join["offset"][0]:.2f}, {join["offset"][1]:.2f}, {join["offset"][2]:.6f}) 米，保持同向、缩放 1。两边关闭 02 接景集合，保留一套天光及远景。对齐后 {join["sharedVertices"]} 个共点最大差 {join["maxSeamAfterSnap"]:.6f} 米，复测 {len(join["crossings"])} 处跨界承托。','',
        f'敞门实测净宽 {portal["door"]["width"]:.3f} 米，净高 {portal["door"]["height"]:.3f} 米。门内外各按对应的门柱定位属性取点。格窗固定。西排中窗有两处暗缺，实机未能判明是否贯穿，工程保留深色内层。石台约 14.85 × 15.08 米，覆盖 {grade["supported"]} 个可落脚台面格。外沿 {grade["outside"]} 格回到草地，单级落差 {grade["minimum"]*100:.1f} 至 {grade["maximum"]*100:.1f} 厘米。北侧遮挡段据可见两端推断。','',
        '山径第 1 帧为三更、第 49 帧为清晨。庙宇第 1 帧为破晓、第 49 帧为三更。同一时段联看时两工程取相反帧号。晨光自东南斜向西北。进入殿门时门光偏左，回看门时光在右侧。','',
        '### 静态净空与使用范围','',
        '按身高 1.78 米、肩宽 0.46 米的静态包络测量。净距为沿行走格及格边采样的最小剩余间隙。站位与原地转身另测。','']
    rows=[]
    for k in TITLES:
        root=stage(k)
        w=load(root/(SITES[k]+'_walk.json'))[k]
        c=load(root/'clearance'/(k+'.json'))
        assert not c['issues']and not c['limit']
        rows.append([TITLES[k],w['standing'],w['neighbours'],w['blocked'],f"{w['extrema']['minimum'][0]*1000:.2f} 毫米",len(c['stations']),'、'.join(c['access'])])
    out+=table(['地点','格','相邻边','阻挡边','最小净距','站位','触及物'],rows)
    if (stage('temple')/'fixture.json').exists():
        proof=load(stage('temple')/'clearance/shrine_hall.json')
        assert len(proof['westWood'])==4
        out+=['### 西墙补件复测','',
              '矮方木件由两块木板、四只脚和横撑组成，外形约 35 × 39 × 22.5 厘米。四脚按各自砖高落地。补件后在相邻四处单独检查原地站立和转身。','']
        out+=table(['实机格','最小静态余量','足底周边采样','原地转身'],[[str(tuple(e['uv'])),f"{100*e['station']['clearance'][0]:.1f} 厘米",str(len(e['station']['support']))+' 点','通过'if e['station']['turn']else '待查']for e in proof['westWood']])
    out+=['连续攀爬、取物过程、多人走位、打斗和 Unity 动作由下游验证。本批不涉及人物、分镜、逐镜适配或视频。','',
       '## 开档命令','', '每条命令在本机 PowerShell 内可单独执行，打开资产库登记的母工程并选中正向相机。末尾可改为 '+ '、'.join(code(d)for d in ('reverse','side','wide','plan'))+'。俯视机位用于查布局。','']
    for k in TITLES:
        out+=['**'+TITLES[k]+'**','',run_cmd(k),'']
    out+=['## 工程、机位与资产清单','',
        '工程均为 Blender 5.2.3 LTS。下列相对路径从 '+code(FOLD)+' 起算，定装图另位于本剧 '+code('2_世界观人设/background/_internal/hill_temple')+'。工程与布局在本页开头的两个实例中下载。','']
    for site in BOTH:
        folder=stage(site);r=reg['buildings'][site]
        proof=load(folder/(site+'_verified.json'));levels=load(levels_for(site))['levels']
        assert proof['project']==sha(master(site))==r['blender']['sha256']
        assert proof['layout']==sha(layout(site))==r['layout']['sha256']
        assert not proof['unpacked'] and not proof['problems']
        out+=['### '+NAMES[site]+' · '+code(site),'',
            f"全精度原始网格含接景共 {proof['total']:,} 三角面，打包贴图 {len(load(folder/(site+'_included.json')))} 张。简化级供对位、分景和远景布置，精确碰撞以母工程为准。",'']
        files=[('完整工程',master(site),r['blender']),('机位与布局',layout(site),r['layout'])]
        for n in ('LOD1','LOD2','LOD3'):
            f=folder/'levels'/site/(n+'.glb')
            rec=byPath[relative(f)]
            assert sha(f)==rec['sha256']==levels[n]['sha256']
            files.append((n,f,rec))
        out+=table(['文件','登记号','相对路径','SHA-256 前 16 位'],[[n,code(obj['id']),code(rel(f)),code(obj['sha256'][:16])]for n,f,obj in files])
    for k in TITLES:
        root=stage(k);home=reg['environments'][k]
        d=load(layout(k))[k];v=d['views']
        rows=[]
        for key,desc in ANG.items():
            q=v[key];f=home_file(k,key)
            receipt=load(HERE/'photo'/k/VIEWS[k][key]/'receipt.json')
            zoom=f"{q['span']:.2f} 米"if q['span']else f"{q['lens']:.2f} mm"
            rows.append([desc,code(home['views'][desc]['id']),f"{receipt['width']}×{receipt['height']}",code(q['camera']),zoom,code(sha(f)[:12])])
        out+=['### '+TITLES[k]+' · '+code(k),'']
        out+=table(['视图','原图登记号','尺寸','摄影机','焦距或画宽','图像摘要'],rows)
        out+=['**固定物与坐标**　'+code(rel(layout(k)))+'，节点 '+code(k)+'。','']
        out+=table(['定位点','工程对象','位置 X, Y, Z（米）'],[[n,info[0],', '.join(f'{v:.3f}'for v in info[1:])]for n,info in d['anchors'].items()])
        out+=['同版核查文件　'+'、'.join(code(rel(p))for p in [root/'说明'/(k+'.md'),root/'clearance'/(k+'.json'),root/'color'/(k+'.json'),root/'panorama'/(k+'.png'),root/'alternate'/(k+'.png')])+'。','']
    out+=['工程内部分材质和植被采用 Poly Haven 的 CC0 素材，按米制布景调整。','']
    return out
def reviews(rows,closed,history):
    out=['## 独立审查与复测','',
         '按本剧环境分项验收 v2 计分。审查人以其独立工单号标识，原件位于 '+code('reviews/工单号/report.md')+'。实机记录、开档测量、页面取证和签收分别见同目录下的 '+code('runNN')+'、'+code('probeNN')+'、'+code('page')+'、'+code('frozen.txt')+'。','']
    out+=table(['编号','判据','权重','检查内容'],[[i,title,str(WEIGHTS[i-1])+'%',why]for i,(title,why,deps) in enumerate(CRITERIA,1)])
    for key,items in rows.items():
        score=sum(WEIGHTS[n-1]for n,v in items.items()if v[0]=='通过')
        out+=['### '+SCENE[key]+f' · {score}%　'+('终审通过' if key in closed else '待终审'),'',
             '交付 '+code(REV)+'　母工程 '+code(version(SCOPES[key]))+'　'+code(sha(master(SCOPES[key]))[:16]),'']
        out+=table(['分项','状态','审查人和证据','结论与复测'],[[f'{n} {CRITERIA[n-1][0]}',state,
            (code(actor)+'　'+safe(path)if actor else '等待独立记录'),safe(why)+' '+safe(test)]for n,(state,path,why,test,actor)in items.items()])
    out+=['### 历次审查和处理','']
    corrections=load(ROOT/'落实记录.json')if (ROOT/'落实记录.json').is_file()else{}
    for agent,ver,k,phase,verdict,summary in history:
        raw=(HERE/'reviews'/agent/'report.md').read_text('utf-8-sig')
        records=entries(raw);passed=sum(v[0]=='通过'for v in records.values())
        note=corrections.get(agent,'按本轮实际检查范围归档。')
        out+=['- '+code(agent)+'　'+ver+' '+phase+'　'+TITLES[k]+f'　{verdict}，{passed}/{len(records)} 项通过。'+safe(note)]
        for (mark,num),v in records.items():
            if v[0]!='通过':out+=['  - '+SCENE[mark]+' · '+CRITERIA[num-1][0]+'　'+safe(v[2])]
    out+=['','修订范围、逐项保留依据及工程差分记录在 '+code(REV+'/修订依据.md')+'、'+code(REV+'/复核沿用.md')+'、'+code(REV+'/两版依赖实测.json')+'。旧版原件和未采用的图片均保留实际记录。','']
    return out
def baseline(reg):
    assert REV=='m08'
    out=['## 空间与状态交接','',
         '这一页对应当前登记的 m08 待验收版本。山径沿用 m07 母工程，外坪和正殿在同一个 m08 母工程内。下面的命令只打开当前登记的文件。修订中的工程与候选照片在完成校验前不替换这里的版本。','',
         '### 固定物与方向','',
         '以米为单位，游戏画面右下为 +X，右上为 +Y，竖直向上为 +Z。山径从镇口上行，经过两处药草和路牌到庙坪。庙西有井，外坪和正殿之间为常开的正门。进门见铜炉，北墙有供桌，西墙旁散落匾和残灯。实机没有标明米制尺寸，拍摄前请按同版工程复测。','',
         '本版仍在逐项核验。静态站位与通道核对仅供布景使用，未测试人物动作或多人调度。','',
         '## 开档命令','',
         '在本机 PowerShell 中分别执行。默认使用正向相机，末尾的 front 可换为 reverse、side、wide 或 plan。','']
    for k in TITLES:
        out+=['### '+TITLES[k], '',run_cmd(k),'']
    return out
def make(write):
    assert REV in ('m08','m11')
    reg=load(REG)
    for k in TITLES:
        locked(k)
        assert reg['environments'][k]['title']==card_title(k)
        assert reg['environments'][k]['blender']['sha256']==sha(master(k))
    data=paths() if REV=='m11' else {}
    rows,closed,history,marked=evaluated()
    lines=overview(None,reg,rows,closed,history)
    for k in TITLES:lines+=gallery(k,reg)
    if REV=='m08':lines+=baseline(reg)+reviews(rows,closed,history)[:-2]
    else:lines+=setup(reg)+reviews(rows,closed,history)
    source='\n'.join(lines)
    refs=re.findall(r'(?<!!)\[[^\]\n]*\]\(([^)]+)\)',source)
    assert sorted(refs)==sorted(PAGES[k][1]for k in SCOPE)
    assert len(re.findall(r'!\[',source))>=39
    assert len({home_file(k,d)for k in TITLES for d in ANG})==15
    out=HERE/'evidence'/'resume743'/'ui';out.mkdir(parents=True,exist_ok=True)
    content=source.encode('utf8')
    suffix=hashlib.sha256(content).hexdigest()
    copy=out/(suffix+'.txt')
    if not copy.is_file():copy.write_bytes(content)
    assert copy.read_bytes()==content
    if write:
        if DRAFT.exists():
            previous=out/(sha(DRAFT)+'.txt')
            assert previous.is_file()and previous.read_bytes()==DRAFT.read_bytes(),'对照页有其他修改，请先核对'
        if not DRAFT.exists()or sha(DRAFT)!=suffix:
            tmp=out/('write-'+suffix+'.new')
            with tmp.open('xb')as f:f.write(content)
            tmp.replace(DRAFT)
        assert sha(DRAFT)==suffix
    print('已写入'if write else '已校对',len(content),'字节',len(refs),'个左栏目标',source.count('!['),'张图',suffix,flush=True)
    print(ORIGIN+DOCUMENT,*data.values(),sep='\n')
if __name__=='__main__':make(sys.argv[1:]==['write'])
