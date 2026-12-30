"""从正式登记、独立回执、实测报告生成唯一交接页。图片作为页内证据，全部跳转限定为左栏中的资产项。"""
import sys,re,json,hashlib,os
from pathlib import Path
from urllib.parse import urlencode
from collections import OrderedDict
from datetime import datetime
import ledger as l
import walk_nav as nav
from bundles import scope
root=l.root
out=root.parent.parent/'仙灵岛及水月宫_资产验收与交接.md'
signature='<!-- island-pal98-inventory-v2 -->'
data=l.loadfile
slug={'island':'林岸','lotus':'莲池与长桥','maze':'荷叶迷宫','mercy':'水中观音莲台','shuiyue':'水月宫','tomb':'灵月墓'}
route=['island','island_robe','maze','maze_six','maze_open','mercy','lotus','shuiyue','shuiyue_cut','shuiyue_wedding','shuiyue_after','tomb','tomb_after']
state_notes={
'island':'滩头、林道、林中空地与池畔共用坐标。渡船外海留给相邻区域。','island_robe':'仅用于岸上衣物出现时的池畔，镜头外林道承接常态。','maze':'从入口上石道。六像尚在，水桩未升。','maze_six':'核对毁像后露出的残基，机关踏砖仍保持原状。','maze_open':'核对踏砖、桩顶和出阵方向。荷叶动作在后续排演。','mercy':'水阵西侧的独立莲台。雕像、台心、八边石沿共用一个原点。','lotus':'池岸、桃林、长桥与石像组共用一座场地。北端接宫门前场。','shuiyue':'常态主工程。包含宫门、甬道、主供殿、丹房、清泉室和榻前侧室。','shuiyue_after':'遇袭后、安葬前。替身用于静态排演，可在单独集合中显隐。','shuiyue_cut':'借药场面临时陈设。池侧药架单独登记，常态清泉室不放药架。','shuiyue_wedding':'喜房的幔帐与寝具只在本状态下使用。','tomb':'首访旧墓在东。由宫外两侧绕到后方。','tomb_after':'旧碑留在原位，七座新冢在其西侧。'}
def trim(v,n):
    v=' '.join(str(v).split())
    return v[:n]+'…' if len(v)>n else v
def code(s):return chr(96)+str(s).replace(chr(96),'’')+chr(96)
def link(label,url):
    return '['+label.replace('[','【').replace(']','】')+']('+url+')'
def picture(label,p):
    p=Path(p).resolve()
    assert p.is_file() and p.is_relative_to(Path.cwd())
    key=p.relative_to(Path.cwd()).as_posix()
    return '!['+label+'](/api/media?'+urlencode(dict(path=key,v=l.digest(p)))+')'
def image_set(inst,cam,entry,step):
    a=l.reg['buildings'][inst];folder=root/l.versions()[inst]
    image=l.file(l.key_of(inst,cam),'front')
    model=folder/('renders_'+inst+'_1152')/(a['cameras'][cam].removesuffix('_front')+'_front.jpg')
    assert data(model.with_suffix('.json'))['project']==a['blender']['sha256']
    items=sorted((root/'returns'/entry).glob('1*/*.png'))
    assert len(items)>step
    return [picture('原作实机 · '+entry,items[step]),picture('当前工程 · '+cam,model),picture('当前定装 · '+cam,image)]
def markup():
    from reader_notes import published
    ledger=data(root/'review/tally_v2.json');t=ledger['counts'];rows=ledger['rows'];m=len(rows)
    reg=l.reg;files=data(l.drama/l.ar.SPACES)['nodes']
    versions=l.versions();targets=nav.catalog()
    stamps=data(root/'review/history_v2.json')
    details=(root/'进度.md').read_text('utf8')
    assert m==28 and not ledger['warnings'],ledger['warnings']
    groups=OrderedDict()
    for inst,space,title,cams in l.sites():
        area=reg['environments'][cams[0]]['area']
        groups[inst,space]=dict(title=title,cams=cams,area=area)
    def target(i,cam,title):return link(title,targets[i+'@'+cam]['url'])
    def instance(i):return target(i,'instance',reg['buildings'][i]['state'])
    def card(i,c):return target(i,c,reg['environments'][c]['title'])
    eligible={space for _,space in groups};finished=[s for s in eligible if all(rows[i+'/'+s]['final']for i,b in groups if b==s)]
    live=t.get('live',0);full=t.get('full',0);end=t.get('final',0)
    date=datetime.now().strftime('%Y-%m-%d %H:%M')
    unique=len(route);values=len(targets)-unique
    assert len(eligible)==18 and values==42 and unique==13
    def rat(k,total=m):return l.ratio(t.get(k,0),total)
    head=['# 仙灵岛及水月宫',signature,'',f'《仙剑奇侠传》真人重拍  /  环境资产 02  /  {date}  /  分项验收 v2','',
        f'**最终验收 {len(finished)} / {len(eligible)} 个空间**　·　独立终审 {end} / {m} 张表　·　正式发布 {live} / {m} 张表','',
        '从左栏进入 **AI Videos → 仙剑奇侠传 → 1_资产库 → 场景背景 → 仙剑世界 → 仙灵岛**。选择地点和实例可下载 Blender 工程，再展开房间与机位查看五向高清图。在「仙灵岛」下选择 **资产验收与交接** 即可回到本页。','',
        '先按故事状态选工程，避免把首访、借药、喜房、遇袭、安葬后的布景混用。各机位的现场图与本页版本号配套。未签收的材料仅供勘景。','',
        '## 六处场地，十三个实例','']
    body=[]
    for i in route:
        b=reg['buildings'][i];g=l.official(i);ver=versions[i]
        floor=root/ver/(i+'_scout.json')
        assert data(floor)['project']==b['blender']['sha256']
        body.append([slug[g],instance(i),code(i),ver+' · '+code(b['blender']['sha256'][:10]),len(b['cameras']),state_notes[i]])
    head[5:5]=['[勘景对照 · 点击查看五向原图、实渲与试位](http://127.0.0.1:8766/xianjian-island-98/index.html)\u3000与「资产验收与交接」「分项进度」同在「仙灵岛」下。','']
    head+=l.table(['地点','打开实例','实例 ID','版本与摘要','机位','使用范围'],body)
    head+=['','## 验收进度','',f'每个空间与状态组合填一张表。八项按权重相加，未审得零分。当前累计 **{t.get("score",0)} / {100*m}**，折合 {t.get("score",0)/m:.2f}%。每个空间的全部适用状态都通过独立终审，才计入最终验收。','']
    head+=l.table(['口径','结果'],[
        ['建模并重开实测',rat('built')],['高清图齐备',rat('ready',t['need'])],['机位登记',rat('card',values)],['本组候选结构核验',rat('schema')],
        ['独立审查覆盖',rat('review')],['已审表的八项通过率',l.ratio(full,t.get('review',0))],['独立终审通过',rat('final')],['正式发布',rat('live')],['最终空间通过',l.ratio(len(finished),len(eligible))]])
    head+=['']+l.table(['分项','权重','有效通过','判断依据'],[[f'{k+1}　{d}',str(l.weights[k])+'%',l.ratio(ledger['passed'][k],m),l.criteria[k]]for k,d in enumerate(l.dims)])
    head+=['',*published(versions),'## 空间与机位','',
        '表中每个机位名直接打开独立机位页。八格依次对应上表的八项。**通** 为通过，**待** 为待审，**缺** 为证据不足，**退** 为未通过。通过的分项仅在本轮依赖未失效时继承。','']
    summary=[];scope_lines=[];handoff=[];states={'通过':'通','未通过':'退','证据不足':'缺','待审':'待'}
    for i in route:
        for (ins,s),a in groups.items():
            if ins!=i:continue
            key=i+'/'+s;r=rows[key];n=files[s];cams=a['cams'];dir=versions[i]
            cover=reg['buildings'][i]
            labels='　/　'.join(card(i,c)for c in cams)
            summary.append([a['title']+' · '+code(i),labels,' '.join(states[b]for b in r['status']),str(r['score'])+'%',len(r['review']),'通过'if r['final']else '待审'])
            g,ch,cp,_,_=scope(i,a['area']);ss=data(root/'traversal'/g/'survey.json')
            scope_lines.append([a['title']+' · '+code(i),str(ch)+' / '+str(cp),str(ss['map']),f'{len(ss["seen"])} / {len(ss["blocked"])}',code(g),n.get('observed','')])
            layout=data(root/dir/(i+'_map.json'))[cams[0]]
            marks=list(layout['anchors'].items())[:3]
            marks='　'.join(label+' '+code(' '.join(format(v,'.3f')for v in values[1:4]))for label,values in marks)
            handoff.append([a['title']+' · '+code(i),code(s),marks,n.get('built','')])
    head+=l.table(['空间与状态','打开机位','分项 1–8','得分','审次','终审'],summary)
    head+=['','## 实机、工程与定装','',
        '左列是原作实机回走的画面，中列为实体工程实渲，右列为对应的高清定装。对照着看入口、地标和走位。三维镜头可改变观察方向。远景、日照与遮蔽处为实景设计推断。','']
    compare=[('island','landing','coast22',0),('maze','mazestart','moat',0),('mercy','mercy','lotus225',0),('lotus','courtyard','court268',0),('shuiyue','stonegate','stonegate',0),('tomb','tomb','west275',0)]
    head+=l.table(['地点','实机','Blender 实渲','高清定装'],[[slug[i],*image_set(i,c,g,f)]for i,c,g,f in compare])
    head+=['','## 交接参数','',
        '以水月宫正门门槛为世界坐标原点。单位为米，+X 向东，+Y 向北，+Z 向上。宫内地坪为 ±0.00 米。表中列出工程内的物件原点，顺序为 X、Y、Z。旋转中心可能位于实体边界外，取景和落脚以实际表面为准。','',
        '由海岸登岛，经林路和池畔进入迷宫。莲台处于水阵支路。出阵后由桃林莲池、长桥接宫门。宫门向北穿过红毯甬道，西侧为供台，西北去丹房，东北进清泉室，再由池侧入榻前。灵月墓须沿宫墙外侧绕行。','',
        '实测范围包括静态站位与转身、门洞、踏步、通路、遮挡和道具可达性。替身、伏卧及坐卧集合只用于排演。水面渡运、连续攀爬、抓握和打斗留给动作环节。本包不改历史镜头或视频。','']
    head+=l.table(['状态','空间 ID','定位点（米）','搭建说明'],handoff)
    import library_files as physical
    base=physical.shelf
    dirs={}
    for i in route:
        fp=physical.project(i,reg['buildings'][i]['site'],versions[i])
        if fp.is_file() and physical.sha(fp)==reg['buildings'][i]['blender']['sha256']:
            dirs[i]=fp
    head+=['','## 打开工程','',
        f'当前共有 {len(dirs)} / {len(route)} 个工程已在场景目录中逐一核对。' + ('其余实例的打开命令暂时指向剧内工程资料目录，复测完成后再更新。' if len(dirs)<len(route) else '') + '场景资产目录按地点、实例和版本分层。完整工程是第 0 级，一级至三级简模在同级的 '+code('lod')+' 文件夹。展开 '+code('views')+' 后，按机位查看五向原图。审查记录和测量文件留在工程资料目录。','',
        chr(96)*3+'text',str(base),chr(96)*3,'',
        '以下命令按实例表顺序排列。在 Windows PowerShell 中运行目标实例的那一行。'+('' if len(dirs)==len(route) else '这一轮已有 '+str(len(dirs))+' 个实例放入场景目录，其余实例的命令暂时打开已经登记的版本。'),'',chr(96)*3+'powershell']
    for i in route:
        fp=dirs.get(i,(root/versions[i]/(i+'.blend')).resolve())
        assert fp.is_file()
        head+=["& 'C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe' '"+str(fp)+"'"]
    head+=[chr(96)*3,'','## 原作取证与复测','',
        '实机以《仙剑奇侠传》98 柔情篇为准。章与存档编号指向独立复核的入口。可行与受阻数按对应地图的整条勘测路线计，同一条路线经过多间房时不重复累计。','',
        '以下文件名相对于工程资料目录。每一个场地都有实机原帧、走向记录与边界。版本目录保存同名工程及其布局、技术检查、相机坐标和视图摘要。','',chr(96)*3+'text',str(root),chr(96)*3,'',
        '实机轨迹 '+code('traversal/<路线>/survey.json')+'，两轮回走 '+code('returns/<路线>/')+'，工程量测 '+code('<版本>/<实例>_technical.json')+'，机位与锚点 '+code('<版本>/<实例>_map.json')+'。每张验收表对应的清单保留原图与实际机位的路径及 SHA256。','']
    head+=l.table(['空间与状态','章 / 存档','地图','可行 / 受阻','路线','实机观察'],scope_lines)
    head+=['','## 分项证据与修复记录','',
        '未通过、待审及缺证的分项在下方逐一列出。审查编号对应原始签署及回执。旧版工具的连续轮次和历史关联条件单独核对，不代替本表的独立终审。','']
    section=details.partition('## 验收明细')[2]
    assert section and section.count('## ')>=28
    result='\n'.join(head)+section
    urls=set(re.findall(r'(?<!!)\[[^\]\n]*\]\(([^)\n]+)\)',result))
    expected={t['url']for t in targets.values()}|{'http://127.0.0.1:8766/xianjian-island-98/index.html'}
    assert urls==expected,(urls-expected,expected-urls)
    l.verify_targets(result)
    return result.rstrip()+'\n'
def create():
    assert not out.exists()or signature in out.read_text('utf8')
    before=l.digest(out)if out.is_file()else None
    l.update()
    content=markup()
    proof=root/'reconciliation/navigation';proof.mkdir(exist_ok=True)
    receipt=proof/'handout_digest.json'
    if before and receipt.is_file():assert data(receipt)['sha256']==before,'交接页有并行变更'
    temp=out.with_suffix('.md.tmp')
    temp.write_text(content,'utf8')
    assert (l.digest(out)if out.is_file()else None)==before
    os.replace(temp,out)
    l.dump(receipt,dict(path=out.relative_to(Path.cwd()).as_posix() if not out.is_absolute() else out.relative_to(Path.cwd().resolve()).as_posix(),sha256=l.digest(out),size=out.stat().st_size,targets=len(nav.catalog())+1))
    print(out,receipt,flush=True)
if __name__=='__main__':create()
