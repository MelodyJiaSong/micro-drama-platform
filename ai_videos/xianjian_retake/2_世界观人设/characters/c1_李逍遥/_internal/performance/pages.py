from release import *
def img(dst,p,title):return '!'+link(dst,p,title)
def dual_guide(n,rev,s):
    o=bundle(n,rev);i=s['peak'];code=f'k{n}';name=s['name'];h=f'{i:04}'
    def direct(f,label):return link(o,o/f,label)
    def angle(view,text,level='Composite',folder='angles'):return link(o,o/folder/f'{view}_{level}_{h}.png',text)
    packet=o/f'{code}_{rev}_Unity.zip'
    record=next(csv.DictReader((o/'双版复验.tsv').open(encoding='utf8'),delimiter='\t'))
    entry=stage(n)
    status=' · '.join([direct('双版复验.tsv','逐帧双版复验'),direct('播放检查.tsv','完整解码检查'),direct('一致性.tsv','重绘差异'),direct('重开实测.txt','干净进程'),direct('SHA256SUMS','版本指纹')])
    parts=[f'# {name} · {rev} 动作库候选','',f'李逍遥　c1_X48B-01　Unity 6000.7.1f1　**替身预演，未批准**　{record["分辨率"]}　50 fps　U0–{s["end"]}　{(s["end"]+1)/50:.2f} 秒','',
      '　'.join([direct(f'{code}_Wide_Composite.mp4','彩色完整版 · 导演审看'),direct(f'{code}_Wide_White.mp4','白模版 · Seedance 动作参考'),link(o,packet,'独立工程 ZIP')]),'',status,'',
      f'两条片来自同一 Scene 与可编辑动作曲线，在固定 Wide 相机以 20 ms 间隔单次采样两种材质状态。各 {record["帧数"]} 帧，均无音轨。白模保留关节和实体轨迹，关闭复杂材质、镜面反射、泛光、辅助线和装饰。播放时可降速，原帧不插值。','',
      f'每帧比较人物和指节、衣摆顶点、兵器与起点、核心几何、受方、相机视图与投影、作用点和时间戳。'+direct('Composite.tsv','彩色采样')+'、'+direct('White.tsv','白模采样')+' 的 SHA-256 均为 '+record['每帧轨迹和机位 SHA-256']+'。色度检查另对两条成片解码。动作相同不能替代肉眼检查和独立复审。','',
      '## 操作与复用','',
      f'从仓库根目录运行。工程 SHA-256 为 {sha(packet)}。','',
      '§§§powershell',f'$zip = (Resolve-Path -LiteralPath "{rel(repo,packet)}").Path',
      f'$dest = Join-Path $env:LOCALAPPDATA ("c1_{code}_{rev}_" + [Guid]::NewGuid().ToString("N").Substring(0,8))',
      'Expand-Archive -LiteralPath $zip -DestinationPath $dest','$motion = Join-Path $dest "C1Motion"','unity open $motion','§§§','',
      f'用 C1 → Choose a skill 选 {code}，或打开 Assets/C1/LibraryC1/{code}/{code}.unity 后选 C1 → Select performance。点 Game。Inspector 可选机位、逐帧、慢放、单层或双版，默认停在 U{i}。点击「导出彩色与白模」会在本地新建子目录，从同一窗口各出一条原速 MP4。需要 PATH 中的 FFmpeg。','',
      f'- 同目录 {code}.anim 为身体与效果共用的驱动曲线，{code}.asset 存放原作时钟、标记、尺度和目标。变体复用主曲线，仅时序确实不同的中止等分支有单独曲线。打开原生动作曲线或编辑参数后点重采样。出入点取 Join 的 Cut In / Cut Out，0 结束值表示原末帧。Tempo 改播放长度。保留作用点及回位需要覆盖完整响应段。','',
      '- Join 的 Incoming / Outgoing 可连接 Run 奔跑、Sidestep 侧闪、Guard 架挡、Clinch 近身和 Original 原姿。Blend Frames 控制过渡段。切入姿态在四肢逆向运动学前混合，供连招设计。接入方式为改编，原作菜单没有跑动施术的证明。'+direct('transition.tsv','截取中段、四种衔接测试')+'。','',
      '- 米制，Y 向上。Heading 绕 Y 旋转，Shift 平移，Track Camera 控制机位是否跟随。Mark 调主作用点，Support 设其他靶位，保持脚底同高。也可调 Studio.PlaceTarget 和 SeekOutput。改目标后用俯视与固定侧面复核。空间按本组独立米制场地，连招方另核实际净空和安全距离。','',
      '- 01 为人体，02 为起点，03 为武器，04 为轨迹，05 为核心主体，06 为光影，07 为环境，08 为受方，09 为分析辅助。Inspector 按对应开关切换。代码按帧求值，不要求角色外链、物理缓存或在线服务。'+direct('motion.tsv','逐帧骨盆、指尖、脚掌、武器和接触参数')+' · '+direct('cameras.tsv','相机位置与视场')+'。没有实体武器时的空坐标不可解释成飞行。','',
      '关闭自己的这份 Unity 副本后可在同一 PowerShell 会话验证重开。将 check 改为 export 并加 -movieWidth 1920 可重算两条参考片。不要对已打开的工作工程重复启动。','',
      '§§§powershell','$rev = "test_" + [Guid]::NewGuid().ToString("N").Substring(0,8)',
      f'unity run $motion --no-tail --no-accelerator --log-file (Join-Path $dest "$rev.log") -- -job-worker-count 4 -force-d3d11 -executeMethod C1.Ed.Batch.Run -c1 check -rev $rev -ids {n} -proofWidth 1920','§§§','',
      '## 机位和姿态校准图','',
      '以下均为工程试渲。电影级静帧在本招主页另列。', '',
      '　'.join(angle(*x) for x in [('Face','正面'),('Side','侧面'),('Back','背面'),('ThreeQuarter','前侧'),('Top','俯视'),('Hero','效果机位'),('Hand','手部'),('Contact','作用处'),('High','高位')]),'',
      '　'.join(angle('Hero',lab,p) for p,lab in [('Body','关效果'),('Core','只看核心'),('Composite','完整效果')]),'',
      '|全场 U'+str(i)+'|彩色|灰白|','|---|---|---|']
    for key,title in [('Front','近正面'),('Side','侧面'),('Back','近背面'),('Three','前侧四分之三'),('Top','俯视')]:
        parts.append('|'+title+'|'+'|'.join(angle('Field'+key,key,p,'space') for p in ('Composite','White'))+'|')
    if n>=2000:
        parts+=['','## 接触与受力','',direct('contacts.tsv','双手、兵器、作用目标和对方关节')+'　'+link(o,entry/'ref/原作观察.md','原片动作与改编设计')+'。本条为独立表演，不施放法术。没有特效时的核心层仅用于分层控制。','']
    parts+=['','## 原作与预演逐拍','',direct('逐帧对照.tsv','完整逐帧对时')+(f' · 取 {s["take"]} 的实际原帧，原时钟 U0 = {s["originMs"]/1000:.3f} 秒。' if n<2000 else '　取 '+s['take']+'。实机按刷新帧 F 编号，工程以 U0 开始，每帧 0.02 秒。用动作节点对应两边时钟，中间对照值只用于定位。motion.tsv 的 ms 为排练起算时标。'),'',
            '|节点|实机 F|实机秒|Unity U|彩色|白模|裸动作|核心|','|---|---:|---:|---:|---|---|---|---|']
    mapped={int(r[0]):int(r[2])for r in list(csv.reader((o/'逐帧对照.tsv').read_text('utf-8-sig').splitlines(),delimiter='\t'))[1:]}if n>=2000 else {}
    with Frames(take(s['take']))as v:
        for t,cap in zip(s['beats'],s['captions']):
            k=mapped[t] if mapped else v.at(s['originMs']+t*20)
            parts.append(f'|{cap}|{k}|{v.ts[k]/1000:.3f}|{t}|'+
               '|'.join(direct('sequence/Wide_'+p+f'_{t:04}.png',txt) for p,txt in (('Composite','彩色'),('White','白模'),('Body','关效果'),('Core','核心')))+'|')
    for fp,label in [('caster','显现前的身体'),('geometry','空间辅助'),('angles','补充角度')]:
        files=sorted(p for p in (o/fp).glob('*.png') if fp!='angles' or not p.stem.endswith(h))
        if files:parts+=['','### '+label,'','　'.join(link(o,p,p.stem) for p in files)]
    for case in sorted((o/'variants').glob('*')):
        if not case.is_dir():continue
        parts+=['','### 同工程条件 · '+case.name,'',link(o,case/'pair.tsv','逐帧双版轨迹')+' / '+link(o,case/'reopen.txt','变体检查')+' / '+link(o,case/'motion.tsv','关节与作用点'),'',
            '　'.join(link(o,p,p.stem) for p in sorted((case/'space').glob('*.png')))]
    parts+=['',f'交付清单 SHA-256 {sha(o/"SHA256SUMS")}。说明和审查结论单独维护。']
    doc(o/'说明.md','\n'.join(parts).replace('§',chr(96)))

def guide(n,rev,s=None):
    if (bundle(n,rev)/'双版复验.tsv').is_file():return dual_guide(n,rev,s or readonly_score(n))
    o=bundle(n,rev)
    if s is None:s=readonly_score(n)
    i=s['peak'];code=f'k{n}';name=s['name'];a=o/'angles';h=f'{i:04}'
    def direct(f,label):return link(o,o/f,label)
    def angle(view,text,level='Composite'):return link(o,a/f'{view}_{level}_{h}.png',text)
    def mp4(t):return '　'.join(direct(f'{code}_{fn}.mp4',txt) for fn,txt in t if s.get('variant')!='dry' or fn not in ('Wide_Core','Wide_Composite'))
    packet=o/f'{code}_{rev}_Unity.zip'
    parts=['# '+name+' · '+rev+' 替身预演','',f'李逍遥 · c1 · X48B-01 · Unity 6000.7.1f1 · {s["fps"]} fps · F0–{s["end"]} · {(s["end"]+1)/50:.2f} 秒 · 未批准','',
       '　'.join([link(o,packet,'独立工程 ZIP'),direct('逐帧对照.tsv','原作对时'),direct('重开实测.txt','重开实测'),direct('一致性.tsv','重绘比对'),direct('SHA256SUMS','逐文件指纹')]),'',
       '## 原速与慢放','',
       mp4([('Wide_Body','裸动作'),('Wide_Core','核心效果'),('Wide_Composite','完整效果'),('Sync_1x','原作与预演同速'),('Sync_4x','同屏四分之一速')]),'',
       f'固定全景 1440 × 810。对照片 1600 × 540，左侧取本组 {s["take"]} 连续原帧，右侧取同版完整预演。F0 为游戏时钟 {s["originMs"]*0.001:.3f} 秒。画面停留按录制时钟取样，慢放每帧保持四次。所有文件无声音轨。[逐片解码](播放检查.tsv)。','',
       '## 主视觉与等时图组','',f'同一场景、同一曝光、F{i}。静帧 1920 × 1080。正侧背供读姿态，空间关系请看高位和俯视。','',
       img(o,a/f'Hero_Composite_{h}.png',name+'候选主视觉'),'',
       '　'.join([angle('Hero','裸动作','Body'),angle('Hero','核心效果','Core'),angle('Hero','完整效果')]),'',
       '　'.join(angle(*x) for x in [('Face','正面'),('Side','侧面'),('Back','背面'),('ThreeQuarter','前侧四分之三'),('Top','俯视'),('Hand','手部'),('Contact','作用点'),('High','高位')]),'',
       '## 固定机位分解','', '|拍点|原片 F|原片秒|预演 F|关效果|核心层|完整|','|---|---:|---:|---:|---|---|---|']
    with Frames(take(s['take'])) as v:
        for t,caption in zip(s['beats'],s['captions']):
            ms=s['originMs']+t*20;g=v.at(ms)
            parts.append(f'|{caption}|{g}|{v.ts[g]/1000:.3f}|{t}|'+
               '|'.join(direct('sequence/Wide_'+p+f'_{t:04}.png',txt) for p,txt in (('Body','裸动作'),('Core','核心'),('Composite','完整')))+'|')
    parts+=['','## 打开、编辑与复算','',f'工程包仅含本场、原生动画、参数资产、依赖脚本、着色器与 Unity 必要配置。SHA-256 为 {sha(packet)}。解压到空目录。下例在仓库根执行，打开自己的新副本，避免占用工作工程。','',
      '§§§powershell',f'$zip = (Resolve-Path -LiteralPath "{rel(repo,packet)}").Path',
      f'$dest = Join-Path $env:LOCALAPPDATA ("c1_{code}_{rev}_" + [Guid]::NewGuid().ToString("N").Substring(0,8))',
      'Expand-Archive -LiteralPath $zip -DestinationPath $dest',
      '$motion = Join-Path $dest "C1Motion"',
      'unity open $motion','§§§','',
      f'在 Unity 的 C1 → Choose a skill 中点 {code}，或直接打开 Assets/C1/LibraryC1/{code}/{code}.unity 并点 C1 → Select performance。切到 Game 面板，在 Inspector 选择相机、逐帧、跳拍、切裸动作／核心／完整。静态场景打开在 F{i}，从头检查前先拖回 F0。','',
      f'动作曲线在同目录 {code}.anim。轨迹、人物基点、反应幅度、时刻、机位在 {code}.asset 和场景相机。更改后点重采样，改变机位参数后点恢复十台相机。程序骨架和效果由时间函数重算，无物理缓存或外链角色贴图。运动数据使用米和左手 Y 向上坐标。查看 [十机位](cameras.tsv) 和 [逐帧关节、武器与作用点](motion.tsv)。无武器的条目不得解读占位坐标。','',
      '关闭此副本后可在同一 PowerShell 会话独立执行下列重开检查。复算全套时将 check 改为 export 并在命令尾加 -movieWidth 1440。需要同版 Unity、图形设备和 PATH 中的 FFmpeg。输出写到解压目录的 _internal/performance/renders 子目录。每次使用新的重算目录。','',
      '§§§powershell','$rev = "test_" + [Guid]::NewGuid().ToString("N").Substring(0,8)',
      f'unity run $motion --no-tail --no-accelerator --log-file (Join-Path $dest "$rev.log") -- -job-worker-count 4 -force-d3d11 -executeMethod C1.Ed.Batch.Run -c1 check -rev $rev -ids {n} -proofWidth 1920','§§§','',
      '工程与图组的 SHA256SUMS 文件指纹为 '+sha(o/'SHA256SUMS')+'。说明文字和本页链接不计入资产指纹。']
    if s.get('variant')=='dry':
        parts[0]+=' · 无酒中止'
        parts+=['','原作无酒时只有提示、停顿和回位，本组不添加外放效果。三种开关位置的定帧来自工程测试。仅交付一条无特效全景和两种与游戏同屏的对照，不重复拷贝影片。']
    more=[p for p in a.glob('*.png') if p.stem.split('_')[-1]!=h]
    for time in sorted(set(p.stem.split('_')[-1] for p in more)):
        parts+=['','## 时间点 F'+str(int(time))+' 的辅助观察','','　'.join(link(o,p,p.stem) for p in sorted(more) if p.stem.endswith(time))]
    for tag,ctrl in [('caster','本人起手等时多视角'),('geometry','分析机位与轨迹')]:
        files=sorted((o/tag).glob('*.png'))
        if files:parts+=['','## '+ctrl,'','　'.join(link(o,p,p.stem) for p in files)]
    doc(o/'说明.md','\n'.join(parts).replace('§',chr(96)))
def panel(n,rev):
    s=readonly_score(n)
    d=stage(n);a=bundle(n,rev)
    guide(n,rev,s)
    peak=a/f'angles/Hero_Composite_{s["peak"]:04}.png'
    ref=d/'ref'/s['take']
    return '\n'.join([f'**替身预演 {rev} · 候选**　{link(d,a/"说明.md","图组、工程与复算")}　{link(d,a/f"k{n}_{rev}_Unity.zip","独立 Unity 包")}','',
      img(d,peak,s['name']+'候选主视觉'),'',
      '　'.join([link(d,ref/(s['take']+'_real.mp4'),'原作原速')]+[link(d,a/f'k{n}_{tag}.mp4',cap) for tag,cap in [('Wide_Body','裸动作'),('Wide_Core','核心效果'),('Wide_Composite','完整效果'),('Sync_1x','原速对照'),('Sync_4x','慢放对照')]])])
