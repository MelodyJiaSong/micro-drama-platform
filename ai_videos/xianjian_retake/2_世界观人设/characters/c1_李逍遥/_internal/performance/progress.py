"""Local c1 projection into the existing skill cards. No review decisions inferred from file counts."""
from release import *
import urllib.request,urllib.parse
from functools import lru_cache
from collections import Counter
idx=c/'skills'
peaks={1001:103,1002:120,1003:147,1004:86,1006:86,1008:78,1009:78,1010:80,1012:86,1013:78,1015:78,1016:144}
staged={1006:'ward01',1008:'ward01',1012:'ward01',1013:'ward01',1015:'ward01'}
def projectRoot(p):return p.relative_to(c.parents[4]).as_posix()
def web(p):return 'http://127.0.0.1:8766/file/'+urllib.parse.quote(projectRoot(p))
def media(p):return 'http://127.0.0.1:8766/api/media?path='+urllib.parse.quote(projectRoot(p))
def checkWeb(p):
    text=p.suffix.lower() in ('.md','.txt','.tsv')
    url=media(p)
    with urllib.request.urlopen(url.replace('/api/media?','/api/file?')if text else url,timeout=95) as r:
        data=json.load(r)['content'].encode('utf-8') if text else r.read()
        assert r.status==200 and hashlib.sha256(data).hexdigest()==sha(p),p
    return sha(p)
def present(n):
    for p in sorted((stage(n)/'cinema').glob('g*/*.png')):
        proof=home/'stills'/f'k{n}'/p.parent.name/(p.stem+'.log')
        if proof.exists() and 'rc=0' in proof.read_text('utf8',errors='replace'):yield p
def select(n):
    if n not in peaks:return None
    candidates=[p for p in present(n) if p.name==f'Wide_{peaks[n]:04}.png']
    return candidates[-1]if candidates else None
def movie_search(n):
    n0=staged.get(n)
    if n0=='ward01' and (home/f'renders/ward02/k{n}/source.zip').exists():n0='ward02'
    if n0 and (home/'renders'/n0/f'k{n}/source.zip').exists():return n0
    return None
def rendered(n):
    rev=next((k for k,ns in batches.items() if n in ns),'')
    if not rev:return None
    p=home/f'renders/{rev}/k{n}'
    return p if all((p/k).is_file()and (p/k).stat().st_size>0 for k in [f'k{n}_Wide_Composite.mp4',f'k{n}_Wide_White.mp4','source.zip','White.tsv','Composite.tsv']) else None
batches={'ward03':[1006,1008,1012,1013,1015],'jug06':[1014]}
peaks[1014]=117
batches.update({'hand05':[1005],'trail04':[1011],'mark04':[1007,1017]})
peaks.update({1005:68,1007:97,1011:117,1017:73})
def review(n,out):
    # A verdict is entered only after independent audit and SHA binding.
    if out:
        signed=verified(n,out)
        if signed:return signed[0]
        if any((home/'reviews').glob(f'*/k{n}_{out.name}/冻结.md')):return '已看原片，待签'
    return '未审'
def signed_pics(n,folder,raw):
    listing=folder/f'k{n}_cinema.tsv'
    if not listing.is_file() or sha(listing) not in raw:return []
    chosen=[]
    for ln in listing.read_text('utf-8-sig').splitlines()[1:]:
        if not ln.startswith('入选通过\t'):continue
        decision,rel,code=ln.split('\t')
        if not re.fullmatch(r'g[0-9]+/[A-Za-z_]+_[0-9]{4}\.png',rel):return []
        p=stage(n)/'cinema'/rel
        receipt=home/f'stills/k{n}'/p.parent.name/(p.stem+'.log')
        if not p.exists() or sha(p)!=code or not receipt.is_file():return []
        proof=receipt.read_text('utf8',errors='replace')
        if 'rc=0' not in proof or code not in proof:return []
        chosen.append(p)
    stems={p.stem for p in chosen}
    views=['FieldFront','FieldBack','FieldSide','FieldTop','FieldThree']
    # Neither the theft nor the paired exit has a separate spell core in the observed sequence.
    if n<2000 and n not in (1005,1017):views+=['Wide_Body']
    if len(stems)!=len(chosen) or sum(bool(re.fullmatch(r'Wide_\d+',t))for t in stems)<3:return []
    if not all(any(v.startswith(k+'_')for v in stems)for k in views):return []
    return chosen
def revision_review(n,out):
    result=verified(n,out)
    if not result:return '未审'
    return '分项意见' if result[3]=='partial' else '整批结论'
def verified(n,out):
    if not out:return None
    manifest=out/'SHA256SUMS'
    page=stage(n)/'独立复审.md'
    if not page.exists() or not manifest.is_file():return None
    actual=sha(manifest)
    for line in page.read_text('utf8').splitlines():
        if not line.startswith('复核凭据 '):continue
        _,worker,revision,root,report,locked=line.split()
        if revision!=out.name or root!=actual:continue
        base=home/'reviews'/worker
        store=base/'_internal/记录'/report
        evidence=store/'output.md'
        frozen=base/f'k{n}_{revision}'/'冻结.md'
        if not evidence.exists() or not frozen.exists() or sha(evidence)!=report or sha(frozen)!=locked:continue
        text=evidence.read_text('utf-8-sig')
        result=re.search(rf'结论 k{n} {re.escape(revision)} 动作=(通过|退回|未审) 美术=(通过|退回|未审)',text)
        status=re.search(r'(?m)^status: *([^\s]+)',text)
        if not status or status[1] not in ('complete','partial'):continue
        if not result or not all(t in text for t in (actual,locked,sha(out/f'k{n}_{revision}_Unity.zip'))):continue
        art=result[2]
        chosen=signed_pics(n,store,text) if art=='通过' else []
        if art=='通过' and not chosen:art='未审'
        return result[1],art,worker,status[1],chosen
    return None
def checkfiles(n,out):
    if not out:return '未检','未检'
    prefix=stage(n)/'_internal'/'检查'/out.name
    f=prefix/'工程检查.md';g=prefix/'导出检查.md'
    def readout(p):
        if not p.is_file():return '未检'
        t=p.read_text('utf8')
        if sha(out/'SHA256SUMS') not in t:return '版本变更待检'
        if '**通过**'in t:return '通过'
        return '待复核' if '**待复核**'in t else '阻塞'
    return readout(f),readout(g)
def mark(n,out):
    a,b=checkfiles(n,out)
    status=review(n,out)
    return a,b,status
def web_evidence(n,out):
    """A measured sidebar visit, reload and transport test for the exact publication."""
    if not out:return None
    import json
    index=c.parent/'_internal/人物文档导航.json'
    if not index.exists():return None
    here=stage(n)
    signature=sha(out/'SHA256SUMS')
    data=json.loads(index.read_bytes()).get(c.name,{})
    if not isinstance(data,dict):return None
    current=data.get('cards',{}).get(here.name,{})
    if current.get('version')!=out.name:return None
    page=projectRoot(here/(here.name+'.md'))
    for path in sorted((home/'web').glob(f'nav*/k{n}.json'),key=lambda p:p.stat().st_mtime_ns,reverse=True):
        try:rec=json.loads(path.read_bytes())
        except (OSError,ValueError):continue
        if (rec.get('manifest')==signature and rec.get('path')==page and rec.get('version')==out.name
            and rec.get('passed') and rec.get('frame')==1 and rec.get('speed')==.5
            and len(rec.get('pair',[]))==2 and rec.get('images',0)>0 and rec.get('filter',0)>0
            and all((r[2:]==[1920,1080] and r[0]>0) for r in rec['pair'])):return path
    return None
def digest(n,out):
    d=card(n)
    content=['## 本版检查','']
    a,b,status=mark(n,out)
    if not out:
        r=movie_search(n)
        if r and not rendered(n):
            p=home/'renders'/r/f'k{n}';content+=[f'{r} 造型与动作试算已产出。'+link(d,p/'source.zip','试算工程')+'　'+link(d,p/f'sequence/Wide_Composite_{peaks[n]:04}.png','峰值校准')+'。尚无可发布的双版成片。','']
    else:
        folder=d/'_internal/检查'/out.name
        prior=out/'SHA256SUMS'
        links=[]
        for key,label in [('工程检查','自动一 · 工程依赖'),('导出检查','自动二 · 导出归档')]:
            p=folder/(key+'.md')
            if p.exists():links.append(link(d,p,label))
        if links:content+=['　'.join(links),'']
        content+=['当前 '+out.name+' · 双版已制作，未批准。核对指纹 '+sha(prior)+'。','']
    if (d/'ref/冻结实录.md').is_file():content+=[link(d,d/'ref/冻结实录.md','基线凭据与适用范围'),'']
    report=web_evidence(n,out)
    stageweb=link(d,report,'左栏与播放器实测')if report else '本版正式入口待复测'
    v=verified(n,out)
    art=v[1] if v else '未审'
    content+=['工程与依赖 **'+a+'**　导出与归档 **'+b+'**　独立动作 **'+status+'**　电影图 **'+art+'**　'+stageweb,'',
      '用户尚未确认。本环节没有外部视频生成。原片与时间码冻结后，仅动作、时序、轨迹、接触、范围、响应、条件或证据实质改变时重采。旧版记录不转签。','']
    return content
def total(stats):
    from audit_shelf import verified as checked_for_release
    overall=Counter()
    body=['# 李逍遥 · 人物资产进度','','[人物技能总览](README.md)　[习得时间线](习得时间线.md)　[造型核查](造型依据.md)　[合击占位](合击待协作.md)　[菜单更正](_internal/菜单帧更正.md)','',
        '[验收分项](../actions/验收分项.md)　[表演与反例](../actions/表演与反例.md)','',
    'c1_X48B-01 · 98 柔情版。按个人技能计数，关键变体跟随所属技能。全部候选保留替身标识。左栏从人物资产进入李逍遥，再打开个人技能。Web 栏只统计本版入口、刷新、同步播放、逐帧和图组筛选实测，电影图和动作另行审查。','',
    '|技能|有效进程|逐拍|双版本|电影静帧|工程依赖|导出归档|独立动作|Web|制作验收|','|---|---:|---|---|---|---|---|---|---|---|']
    for n,(count,beat,out,pics) in stats.items():
        d=card(n);name=facts[n-1001][2]
        a,b,reviewed=mark(n,out);arts=list(present(n))
        for key,yes in [('实机施放复现',count>=2),('逐帧观察',beat),('双版已导出',bool(out or rendered(n))),('工程已重开并成包',bool(out)),('双版时标与动作指纹一致',bool(out)and sha(out/'Composite.tsv')==sha(out/'White.tsv')),('电影图已起稿',bool(arts)),('工程检查通过',a=='通过'),('导出检查通过',b=='通过'),('独立已复审',reviewed in ('通过','退回')),('本版独立通过',reviewed=='通过')]:overall[key]+=int(yes)
        verdict=verified(n,out)
        overall['电影美术通过']+=int(bool(verdict) and verdict[1]=='通过')
        art=link(idx,pics,str(len(arts))+' 张记录')if arts and pics else '待制作'
        if verdict:art+=' · '+verdict[1]
        trial=movie_search(n)
        production=link(idx,out/'说明.md',out.name+' 替身')if out else '已导出待核'if rendered(n)else trial+' 试算' if trial else '待双版'
        rec=web_evidence(n,out)
        overall['Web 归档通过']+=int(bool(rec))
        webtest=link(idx,rec,'实测通过')if rec else '本版待测'
        ready=checked_for_release(n)['passed']
        overall['制作验收通过']+=int(ready)
        remaining='通过' if ready else '待网页复验' if not rec else '待图组复核' if not verdict or verdict[1]!='通过' else '待核对'
        if verdict and verdict[3]=='partial':reviewed+='（分项）'
        body+=['|'+link(idx,d/(d.name+'.md'),f'k{n} {name}')+f'|{count}|'+('已记录'if beat else '待拆')+f'|{production}|{art}|{a}|{b}|{reviewed}|{webtest}|{remaining}|']
    totals=['|检查分项|已达|剩余|当前进度|','|---|---:|---:|---:|']
    for key in ['电影美术通过','Web 归档通过','用户正式批准']:overall[key]+=0
    for k,v in overall.items():totals+=[f'|{k}|{v}/17|{17-v}|{100*v/17:.1f}%|']
    body[6:6]=totals+['','## 按技能追踪','']
    body+=['','制作验收逐招核对实机原片、关键变体、工程与导出、独立动作复审、电影图组和网页实测。任一项未通过时，该招仍列为待核。用户正式批准单独登记。','',
    '表中已重开成包指已出两条原速 MP4、有工程包、有重开实测的版本。自动二核实双版、已有图和归档的有效性，缺少的电影阶段和视角另列，不算美术通过。电影图数只统计带成功回执的历史和当前候选，含退回图。缺项不得理解为不适用。','',
    '本表覆盖 17 招个人技能。另有 29 项日常、武打、受方与剧情表演，见[人物动作总览](../actions/README.md)。合击延后，不关联下游镜头或影片。']
    doc(idx/'制作进度.md','\n'.join(body))
    print('skills',dict(overall),flush=True)
