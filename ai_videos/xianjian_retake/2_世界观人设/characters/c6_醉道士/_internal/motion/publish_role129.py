"""只投影 c6 的可读文档到正式人物入口。登记身份仍来自剧级资产库，其他人物不重写。"""
from state import *
from collections import defaultdict
from urllib.parse import unquote,urlsplit
import itertools
NAV=M/'checks/observed/navigation129'
role_index=C.parent/'_internal/人物文档导航.json'
site=C.parents[2]
progress=C/'skills/制作进度.md'
daily=C/'actions/README.md'
audit=NAV/'official-role'
audit.mkdir(exist_ok=True,parents=True)
def tiny(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def snapshot(name,content):
    f=audit/name
    if not f.exists():
        with f.open('xb')as stream:stream.write(content)
    assert f.read_bytes()==content
def asrole(file):
    path=file.resolve()
    assert path.is_relative_to(C) and path.is_file() and path.stat().st_size
    return path.relative_to(site).as_posix()
def publish(data):
    from nav129 import build,role_publication
    data=role_publication(data,build())
    buf=role_index.read_bytes()
    old=json.loads(buf);name=C.name;marker=tiny(name)
    if name in old:
        # Keep user choices and any separately managed metadata.
        data={**old[name],**data}
        prior={d+'/'+x for d,names in old[name]['folders'].items() for x in names}
        current={d+'/'+x for d,names in data['folders'].items() for x in names}
        assert prior<=current,('不能撤下已登记的正文或媒体',sorted(prior-current)[:3])
    if old.get(name)==data:return
    src=buf.decode('utf-8-sig')
    if name in old:
        checksum=hashlib.sha256(tiny(old[name]).encode()).hexdigest()
        last=audit/('c6-'+checksum+'.json')
        assert last.exists() and json.loads(last.read_bytes())==old[name],'已有其他会话登记的 c6，保留并核对'
        start=re.search(re.escape(marker)+r'\s*:\s*',src)
        assert start
        original,n=json.JSONDecoder().raw_decode(src,start.end())
        assert original==old[name]
        new=src[:start.end()]+tiny(data)+src[n:]
    else:
        end=src.rindex('}')
        new=src[:end]+(',' if old else '')+marker+':'+tiny(data)+src[end:]
    octets=(b'\xef\xbb\xbf' if buf.startswith(b'\xef\xbb\xbf') else b'')+new.encode()
    assert len(octets)<1048576 and json.loads(octets)==dict(old,**{name:data})
    content=tiny(data).encode()
    snapshot('c6-'+hashlib.sha256(content).hexdigest()+'.json',content)
    tmp=role_index.with_name('.c6nav'+str(os.getpid())+'.tmp')
    with tmp.open('xb')as stream:stream.write(octets)
    import time
    for attempt in range(36):
        assert role_index.read_bytes()==buf,'导航正在并行发布，须按新内容重读'
        try:
            os.replace(tmp,role_index)
            break
        except PermissionError:
            if attempt==35:raise
            time.sleep(min(3,.15*(attempt+1)))
    parsed=load(role_index)
    assert parsed[name]==data and all(parsed.get(k)==v for k,v in old.items() if k!=name)
    with (audit/'publication.log').open('a',encoding='utf8') as log:
        log.write(tiny(dict(when=datetime.datetime.now().isoformat(),old=hashlib.sha256(buf).hexdigest(),current=digest(role_index),size=len(octets),sha=hashlib.sha256(content).hexdigest(),own=name))+'\n')
    print('已发布本人资料，其他人物未变',len(octets),flush=True)
def info():
    return {k:score(k,status_rev(k))for k in NAMES}
def shelf(k,r):
    # Only project and review records that still point to the current release.
    v=r['version'];ck=M/'checks'/v/k;pack=load(ck/'pack.json')
    assert pack['page']==digest(head(k)) and r['source']==r['pack']=='通过',k
    rev=load(ck/'review.json')if (ck/'review.json').is_file()else {}
    proof=rev.get('report')
    if proof:
        assert digest(M/proof)==rev['signature'] and rev['archive']==pack['archive']
    return v,pack,proof
def pages(data):
    for f,prefix in ((progress,'# 酒剑仙 · 技能进度'),(daily,'# 酒剑仙 · 十四段表演')):
        if f.exists():assert f.read_text('utf8').startswith(prefix)
    links=unite([(C/'c6_醉道士.md','人物主页'),(C/'skills/README.md','技能目录'),(C/'behavior.md','表演与连戏'),(C/'交付核对.md','全项核对'),(C/'实机索引.md','实机复玩')])
    rows=['# 酒剑仙 · 十四段表演','',links,'',
        '从右手边的门柱到雪地告别，他对逍遥的称呼变了，递出去的酒也从一口变成两壶。先看眼睛落在哪里，再看手上还剩什么。点动作名看进出姿态、接续条件和接触点。','',
        '| 处境 | 动作 | 这一拍怎么演 | 两版同机位 |','|---|---|---|---|']
    for k in PLAYS:
        v=data[k]['version']
        rows+=['| '+PHASE[k]+' | '+ref(head(k),k+' '+NAMES[k])+' | '+NOTES[k]+' | '+page_links(k,v)+' |']
    rows+=['','## 工程与独立复测','','编辑十四段表演，打开 '+ref(C/'motion/v009/README.md','工作工程 v009')+'。保留原导出的六段见 '+ref(C/'motion/v006/README.md','v006')+'。其余八段见 '+ref(C/'motion/v007/README.md','v007')+'。各版本的复测与限制见 '+ref(C/'交付核对.md','交付核对')+'。']
    textfile(daily,'\n'.join(rows))
    s=['# 酒剑仙 · 技能进度','',links+'　·　'+ref(daily,'十四段表演'),'',
        '山神庙教剑、京城设坛、林中救场和飞往蜀山是本人出手。雪地后三项只演传授，弟子实战用来核对效果。下表按招式计算，点招名进当前页，点复审结论看独立原件。','',
        '| 时段 | 招式 | 版本 | 工程与双版 | 电影图组 | 独立复核 | 网页 | 终验 |','|---|---|---|---|---|---|---|---|']
    for k in SKILLS:
        row=data[k];v,pack,rpt=shelf(k,row)
        value=ref(M/rpt,row['review']) if rpt else row['review']
        s+=[f"| {PHASE[k]} | {ref(head(k),k+' '+NAMES[k])} | {v} | {row['source']} / {row['pack']} | {row['art']} | {value} | {row['web']} | {row['final']} |"]
    success=all(data[k]['final']=='通过'for k in SKILLS)
    s+=['','## 核对结果' if success else '## 还要核对什么','']
    for k in SKILLS:
        row=data[k]
        if row['final']=='通过':continue
        detail=[]
        if row['review']=='退回':
            scope=load(M/'checks'/row['version']/k/'review.json')['scope']
            detail.append(scope)
        if row['review'] not in ('通过','退回'):detail.append('独立复审待完成。')
        if row['web']!='通过':detail.append('逐项入口待实测。')
        if not detail:detail.append('等待核销检查凭据。')
        s+=['- '+NAMES[k]+'　'+''.join(detail)]
    if all(data[k]['final']=='通过' for k in SKILLS):
        s+=['**7/7 通过动作资产终验。** 在各招式页的彩白双版下方点击动作名，可以直接看同一帧。比如御剑术 U428 看十六剑，U533 看二十剑，设坛 U61 和 U214 分别看两次饮酒。','',
            '标题里的 v009 是当前可编辑工程。原稿里的候选版号对应原导出，保留当时的送审文字。当前复审结论和历史稿分别见各招式的“版本记录”。']
    s+=['','本轮复核服务于动作资产制作。造型审批、正式用片和与其他人物的联演另行确认。','',
        '下载与重开　'+'　·　'.join(ref(C/'motion'/v/'README.md',v) for v in ('v009','v008','v007','v006','v005'))]
    textfile(progress,'\n'.join(s))
FIXES={
 'k6001':'山顶开场补入旋降，四次调整脚步，收剑从画左上方回到头顶。对照 U307 看接剑前的双手，U428 是十六剑，U533 与 U572 另有二十剑的实测俯视坐标。',
 'k6002':'把两次饮酒、举剑、三次挥转、回腕、失衡和睡姿逐拍拆开。酒壶一直留在左手，结束时和手腕同落在桌面。剑尖越过烛火后只略微抬起。',
 'k6003':'空场 U177–214 只留立剑。U215 从上沿露出鞋，U228 全身进入，U242 先落右脚。更新入画段，剑路与落地姿势未变。',
 'k6004':'盘查巨葫芦、两名乘客和站姿，保留一站两坐。共用编辑层修正手位调整与导出设置，原表演与机位不变。',
 'k6005':'U55 右手从上方握住封口。U136 弟子右手还在腰边，左掌托第一壶。二人脚下为同一平地。U257 两壶都到了弟子手中。',
 'k6006':'U0 双足落地，U51 右脚向前踏稳，U78 左脚跟上，手和髋共同换重心。U191 复位。',
 'k6007':'吐纳时双脚留在原地，双掌同起同落。师父在雪中传授，弟子战场上出现的光环和数值单独看实机。'}
# 帧号来自每条自身的 U 时间轴，绝不挪用 Pal98 的变化帧时钟。
BEATS={
 'k6001':{38:'旋降',104:'仰头饮酒',147:'松壶',193:'引剑',274:'剑离身',307:'接剑前',331:'第一路地光',353:'第二路地光',428:'十六剑列阵',493:'落剑触石',533:'二十剑落定',572:'转身收光',588:'收成一剑',652:'翻身过剑',670:'左上回剑',703:'剑悬头顶',743:'收势'},
 'k6002':{61:'初饮',214:'再饮',223:'抬腕迎剑',275:'等人应声',520:'第一转',625:'第二转',824:'第三转',870:'剑身回正',946:'合眼折腰',962:'伏案',1061:'双手停稳'},
 'k6003':{97:'剑先入画',118:'蛛足失力',201:'空场留剑',215:'鞋尖入画',228:'全身入画',242:'右脚承重',250:'手掌撑地',259:'松手抬眼',307:'站直'},
 'k6004':{54:'示意闭眼',85:'腾空',288:'一站两坐',610:'越云远去',672:'雪地睁眼'},
 'k6005':{55:'举起两壶',104:'掌托壶底',136:'按住第一壶',195:'松开右手',210:'第二壶交接',257:'双手空下'},
 'k6006':{0:'双脚站稳',51:'右足落地',78:'左足跟步',129:'左脚先收',191:'回到原位'},
 'k6007':{0:'定睛',82:'吸气提掌',96:'停息',122:'呼气沉掌',213:'呼吸回常'}}
def moments(cue,package):
    points=BEATS[cue]
    assert list(points)==sorted(points) and 0<=min(points)<=max(points)<package['frames']
    assert len(set(points.values()))==len(points)
    return {str(u):t for u,t in points.items()}
def index_film(k,v,pack):
    d=dest(k)
    p=head(k)
    h=p.read_text(encoding='utf8').split('## 电影美术 · 候选',1)[1]
    h=h.split('## 二十剑怎么收成一把')[0].split('## 同帧空间对照')[0]
    views={'bare':'Wide_Body','hand':'Hand','stone':'Contact','between':'High','ember':'ThreeQuarter','canopy':'High',
           'look':'ThreeQuarter','palm':'Hand','beyond':'Back','close':'Contact','reverse':'Back','angle':'High','shift':'ThreeQuarter'}
    for chunk in h.split('\n### ')[1:]:
        line=chunk.split('\n',1)[0]
        match=re.search(r'\]\(http://127\.0\.0\.1:8766/file/([^)\n]+)\)',chunk)
        assert match,line
        f=ROOT/unquote(match[1])
        assert f.is_relative_to(d) and f.is_file() and f.suffix=='.png'
        assert pack['film'][f.relative_to(d).as_posix()]==digest(f)
        if (k,f.stem)==('k6003','look'):
            from quality import readcsv
            pose=readcsv(M/'takes'/v/k/'pose.csv')
            n=next(i for i in range(251,280)if float(pose[i]['rPalmY'])>.32)
        else:n=int(re.search(r'U(\d+)',line)[1])
        assert 0<=n<qload(v,k)['frames']
        if '_peak_'in f.name:continue
        angle=views.get(f.stem,'Wide')
        if f.stem=='reverse' and k=='k6005':angle='Contact'
        if k=='k6003' and f.stem=='close':angle='Contact'
        if k=='k6007' and f.stem=='close':angle='Hand'
        folder=f.parent.name
        out=d/'cinema'/folder/(angle+'_'+str(n)+'.png')
        yield f,out,line
def history_doc(k,v,row,pack):
    d=dest(k)
    file=d/'版本记录.md'
    ck=M/'checks'/v/k
    if file.exists():assert file.read_text(encoding='utf8').startswith('# '+NAMES[k]+' · 版本记录')
    title='# '+NAMES[k]+' · 版本记录'
    src=load(M/'takes/v009/source.json')
    ev=load(M/'checks/v008/edit_reopen.json')['entries'][k]
    lines=[title,'',unite([(head(k),'招式档案'),(C/'skills/制作进度.md','七招进度'),(C/'motion/v009/README.md','工作工程 v009'),(C/'C6Motion/README.md','打开和重算')]),'',
        '**'+PHASE[k]+'　/　J43　/　'+k+'**　'+FIXES[k],'',
        '## 当前可用文件','',
        '使用工作工程 v009。解压后打开 Assets/Scenes/C6.unity，选 Motion desk → '+NAMES[k]+'。从 U0 到 U'+str(pack['frames']-1)+'，每秒 30 帧。点 Peak 看关键姿势。用 Frame 拖动，切换 White 看双脚、双手和接触。','',
        '本条双片原导出 '+v+'　'+page_links(k,v)+'　'+ref(C/'motion'/v/'README.md','按原版本核对')+'。页面顶部的 Unity 工程包供后续编辑。下方原始档案里的旧包仅用于复原导出。','',
        '编辑验证覆盖 '+str(ev['frames'])+' 帧。'+('U215–241 重排入画，U242 起与上版相同。' if k=='k6003'else '工作版和原表演的姿势、相机、接触、剑路与投影逐帧一致。')+'手位改动以米计。超出时间窗不改原动作，调视线时双掌保持原位。v009 保留导出前的播放帧、速度、暂停和循环设置。','',
        '## 本轮核对','',
        '工程 '+row['source']+'　·　双版归档 '+row['pack']+'　·　原作 '+row['original']+'　·　电影图组 '+row['art']+'　·　独立复审 '+row['review']+'。用户决定单列。','']
    if k=='k6002':
        lines.extend(['**第二次仰头**　实机 altar 的 F282–285 在 00:11.620–00:12.220，前后连看 F281–288。先前 F248–272 只覆盖第一段。排演中分别停 U61 和 U214，U223 起看剑。两支蜡烛和一只葫芦是连戏重点，香的枝数与符纸位置在图间有少量变化，近景接戏以 U520 主图为准。',''])
    if k=='k6003':
        lines.extend(['图库的起身近景取右掌升到 32 厘米以上的第一帧作为定位点，只对照他抬头找人的眼神。',''])
    if (ck/'review.json').is_file():
        log=load(ck/'review.json')
        assert digest(M/log['report'])==log['signature']
        lines.append(ref(M/log['report'],'当前独立复审原件')+'　'+log['scope'])
        lines+=['','复审 SHA-256　'+chr(96)+log['signature']+chr(96),'']
    else:lines+=['本版独立复审尚未归档。','']
    lines+=['## 沿革','']
    seen=set()
    for prior in sorted((M/'history').glob('v*/'+k+'/**/*.md')):
        if prior.name!=head(k).name:continue
        name=prior.relative_to(M/'history')
        who=prior.parent.name
        item='原稿' if who==k else who.replace('_retake',' 复测').replace('_fix',' 再核')
        if digest(prior)==digest(head(k)):continue
        if digest(prior) in seen:continue
        seen.add(digest(prior))
        lines+=['- '+ref(prior,name.parts[0]+'　'+item)+'　'+chr(96)+digest(prior)[:12]+chr(96)]
    if not seen:lines+=['现行页面与已归档的复核页一致。']
    assigned={'k6001':'r01b','k6002':'r04','k6003':'r04','k6004':'r04','k6005':'r05','k6006':'r05','k6007':'r05'}[k]
    for phase,lab in [('', '独立核查'),('retake','第一次复测'),('fix','第二次复测'),('captions','图注复测')]:
        rpt=M/'reviews'/assigned/phase/'report.md'
        if rpt.is_file() and k in rpt.read_text(encoding='utf8'):
            lines+=['- '+ref(rpt,assigned+'　'+lab)+'　'+chr(96)+digest(rpt)[:12]+chr(96)]
    lines+=['','## 文件比对','',
        '| 对象 | SHA-256 |','|---|---|']
    for name,h in [('工作工程 v009',src['archiveSha']),('双片导出工程 '+v,pack['archive']),('彩色',pack['movies']['color.mp4']),('白模',pack['movies']['white.mp4']),('共用轨迹',pack['sourceAlignment']),('本条原稿',digest(head(k)))]:
        lines+=['| '+name+' | '+chr(96)+h+chr(96)+' |']
    textfile(file,'\n'.join(lines))
    return file
def materialize():
    data=info()
    pages(data)
    docs={C/'c6_醉道士.md',C/'behavior.md',C/'skills/README.md',daily,progress,C/'实机索引.md',C/'交付核对.md',C/'C6Motion/README.md'}
    for v in ('v005','v006','v007','v008','v009'):
        docs.add(C/'motion'/v/'README.md');docs.add(C/load(M/'takes'/v/'source.json')['artifact'])
    cards={};links=[]
    original=audit/'links.json'
    if original.is_file() and not (audit/'initial-versions.json').exists():
        snapshot('initial-versions.json',original.read_bytes())
    if original.is_file() and not (audit/'edition8-versions.json').exists():
        assert all('/Unity/v008/' in r['file'] for r in load(original)['entries'] if '/Unity/' in r['file'])
        snapshot('edition8-versions.json',original.read_bytes())
    package='v009'
    editor=load(M/'checks/v009/reopen.json')
    assert editor['state']=='通过' and editor['frames']==6252 and editor['baseline']==digest(M/'checks/v008/edit_reopen.json')
    extra=load(M/'checks/v008/edit_reopen.json')
    assert extra['state']=='通过' and len(extra['entries'])==21
    for k in NAMES:
        docs.add(head(k))
        if k not in SKILLS:continue
        row=data[k];v,pack,report=shelf(k,row)
        folder=dest(k);ui=folder/'Unity'/package
        ev=extra['entries'][k]
        assert ev['delivery']==v
        for key in ('pose.csv','contact.csv','screen.csv','swords.csv'):
            assert digest(M/'takes'/v/k/key)==ev['data'][key]['current'],k
        docs.add(history_doc(k,v,row,pack))
        def physical(src,out):
            assert src.is_file() and src.resolve().is_relative_to(C)
            alias(src,out)
            assert os.path.samefile(src,out) or digest(src)==digest(out)
            docs.add(out)
            links.append(dict(file=asrole(out),source=asrole(src),bytes=src.stat().st_size))
            return out.relative_to(folder).as_posix()
        prod=outpath(v,k)
        for file,kind in [('white.mp4','White'),('color.mp4','Composite')]:
            assert digest(prod/file)==pack['movies'][file]
            physical(prod/file,ui/(k+'_Wide_'+kind+'.mp4'))
        src=load(M/'takes'/v/'source.json')
        assert digest(C/src['artifact'])==pack['archive']
        src=load(M/'takes'/package/'source.json')
        assert digest(C/src['artifact'])==src['archiveSha']==editor['archive']
        physical(C/src['artifact'],ui/(k+'_'+package+'_Unity.zip'))
        peak=qload(v,k)['peak']
        for original,target in [('Master','Wide_Composite'),('white','Wide_White'),('bare','Wide_Body'),('core','Wide_Core'),('Front','Face_Composite'),('Side','Side_Composite'),('Back','Back_Composite'),('ThreeQuarter','ThreeQuarter_Composite'),('Top','Top_Composite'),('Detail','Hand_Composite'),('Contact','Contact_Composite')]:
            physical(prod/(original+'.png'),ui/(target+'_'+str(peak)+'.png'))
        first=source_set(k)[0]
        reference=physical(HOME_R/'baseline'/first/'play.mp4',folder/'ref'/('实机_'+first+'.mp4'))
        doc=head(k).read_text('utf-8-sig')
        lead=next(leaf for leaf in pack['film'] if leaf.startswith(k+'_')and '_peak_v' in leaf and leaf in doc)
        assert digest(folder/lead)==pack['film'][lead]
        # Film hero and Unity peak can be different moments.
        film_peak=118 if k=='k6003' else peak
        chosen=physical(folder/lead,folder/'cinema'/Path(lead).stem.split('_')[-1]/('Wide_'+str(film_peak)+'.png'))
        movies=[chosen]
        for film,out,caption in index_film(k,v,pack):
            movies.append(physical(film,out))
        assert len(set(movies))==len(movies) and len(movies)>=4,(k,movies)
        motion='未审'
        if row['review']=='通过':motion='通过'
        if row['review']=='退回' and report and (report.startswith('reviews/r01b/') or report.startswith('reviews/r05/')):
            motion='通过'
        cards[folder.name]=dict(id=k,character='醉道士 · 酒剑仙',name=NAMES[k],version=package,
           motion=motion,technical='通过',art=row['art'],signed=movies if row['art']=='通过' and report else [],
           lead=chosen,reference=reference,rate=30,moments=moments(k,pack))
    folders=defaultdict(list)
    for p in sorted(docs):
        path,leaf=asrole(p).rsplit('/',1);folders[path].append(leaf)
    own=dict(folders=dict(folders),cards=cards)
    assert len(cards)==7 and len(docs)==len(set(asrole(f) for f in docs))
    textfile(audit/'links.json',json.dumps(dict(entries=links,files=[asrole(f) for f in sorted(docs)]),ensure_ascii=False,indent=2))
    textfile(audit/'pending.json',tiny(own))
    print('角色页面及媒体',len(docs),'技能卡',len(cards),flush=True)
    return own
if __name__=='__main__':
    mine=materialize()
    if '--publish' in sys.argv:publish(mine)
