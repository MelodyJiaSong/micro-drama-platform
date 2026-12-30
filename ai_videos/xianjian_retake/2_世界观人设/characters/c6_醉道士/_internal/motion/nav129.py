"""从本组现行正文和历史版本的真实链接生成一份左栏验收清单。"""
from state import *
from urllib.parse import quote,unquote,urlsplit,parse_qs
from collections import defaultdict,Counter
import urllib.request,time,subprocess,sys,tempfile
PREVIOUS_NAV=M/'checks/observed/navigation129'
NAV=M/'checks/observed/navigation132'
NAV.mkdir(exist_ok=True,parents=True)
END='/api/navigation/transient'
CHECK=ROOT/'projects/ai_video_management/apps/ui/scripts/check-navigation.mjs'
LAND={C/'交付核对.md':'交付核对',C/'c6_醉道士.md':'人物主页',C/'skills/README.md':'逐招目录',C/'behavior.md':'表演总览',C/'实机索引.md':'实机复玩索引',C/'C6Motion/README.md':'Unity 操作说明'}
LAND.update({C/'skills/制作进度.md':'技能进度',C/'actions/README.md':'十四段表演'})
covers={head(s):s for s in NAMES}
for n in ('v005','v006','v007','v008','v009','v010'):
    f=C/'motion'/n/'README.md'
    if f.is_file():
        LAND[f]='Unity 工程 '+n
        LAND[C/load(M/'takes'/n/'source.json')['artifact']]='Unity 压缩包 '+n
def relative(p):return p.relative_to(ROOT).as_posix()
def uri(s):
    a=urlsplit(s)
    assert a.scheme=='http' and a.netloc=='127.0.0.1:8766',s
    return quote(a.path,safe='/!$&()*+,-.:;=@_~%')+('?' + quote(a.query,safe='!$&()*+,-./:;=?@_~%') if a.query else '')+('#'+quote(a.fragment)if a.fragment else '')
def read(p):return p.read_text(encoding='utf-8-sig')
def urls(f):
    text=read(f)
    for m in re.finditer(r'(?<!!)\[(?:!\[([^\]]*)\]\([^)\n]+\)|([^\]\n]*))\]\(([^)\s]+)\)',text):
        yield m[1]or m[2]or'',m[3]
def nam(k):
    return k+' '+NAMES[k]
def title(p,lab):
    if p in LAND:return LAND[p]
    if p in covers:return nam(covers[p])
    if not p.is_relative_to(C):
        return {'card.jpg':'造型整卡','expressions.png':'三种表情'}[p.name]
    pt=p.relative_to(C);pieces=pt.parts;st=p.stem
    a=pt.as_posix()
    nameset=[x for x in lab if x and len(x)<38]
    ref=min(nameset,key=lambda v:(len(v),v)) if nameset else st
    if a.startswith('_internal/motion/reviews/'):
        who='/'.join(pieces[3:-1])
        about={'base129':'J43 造型与声样','r01':'御剑术初审','r01b':'御剑术复审','r02b':'日常与交接','r03':'日常与情绪','r04':'法坛、林中与飞行','r05':'雪地传艺'}.get(pieces[3],pieces[3])
        detail={'retake':'复测','captions':'图注核对','fix':'第二次复测'}.get(pieces[-2],'')
        return '审查 · '+about+' '+detail+' '+who
    if a.startswith('_internal/motion/history/'):
        mark=pieces[3]+' '+nam(pieces[4])
        return '旧稿 · '+mark+(' '+pieces[5] if len(pieces)>6 else '')
    if a.startswith('_internal/motion/replay/'):
        run,key=pieces[3:5]
        how={'baseline':'基线','repeat':'复现','control':'改条件','decline':'改答复','r129_samekeys':'同按键重走','r129_land':'落剑复玩','r129_gifts':'传法复玩','r129_sword':'剑演复玩','r129_turn':'转身复玩','r129_balance':'换步复玩','check005':'旧版复查','alignment006':'旧版校时','adjust007':'调步复玩','r01extra':'审查补录 01','r03extra':'审查补录 03','r04extra':'审查补录 04'}.get(run,run)
        return '实机 · '+names.get(key,key)+' · '+how
    if a.startswith('_internal/motion/work/'):return '诊断 · '+ref
    if a.startswith('_internal/J')or a.startswith('views/'):
        return '造型 · '+{'J43.png':'J43 定案大版','identity.png':'自然正脸','J43_views.png':'正侧背','J39-A.mp3':'声线 A 对照','c6_醉道士_audio.mp3':'登记声样','c6_醉道士_turntable.mp4':'前版七秒试镜'}.get(p.name,ref)
    cue=next((q[:5]if q.startswith('k')else q[:4]for q in pieces if re.match('^(k600[1-7]|a6[12][0-9])(_|$)',q)),None)
    if not cue:return '资料 · '+ref+' '+st
    group=nam(cue)
    v=next((q for q in pieces if re.fullmatch(r'v\d+',q)),'')
    if 'unity' in pieces or 'takes' in pieces:
        what={'Master':'主机位','Front':'正面','Side':'侧面','Back':'背面','ThreeQuarter':'前侧','Top':'俯视','Detail':'局部','Contact':'作用点','bare':'裸动作','core':'核心层','white':'白模定帧','analysis':'运动分析'}.get(st,ref)
        if p.suffix=='.mp4':what='白模原速' if st=='white' else '彩色原速'
        elif re.fullmatch('f[0-9]+',st):what='分解 U'+st[1:]
        return group+' · '+('过程 'if 'takes'in pieces else '')+v+' '+what
    if 'film' in pieces:return group+' · 美术 '+v+' '+ref
    if '_peak' in st: return group+' · 主视觉 '+st.split('_peak_')[-1]
    return group+' · '+(v+' 'if v else '')+ref+' '+st
def navlabel(p,labels,active):
    old=' '.join(title(p,labels).split())
    def group(*names):
        assert all(x.strip() and ' › ' not in x for x in names)
        return ' › '.join(['酒剑仙',*names])
    def track(cue):
        return ['技能' if cue in SKILLS else '日常表演',nam(cue)]
    if p in LAND:
        if 'Unity 压缩包 ' in old:return group('Unity 工程',old.split(' ')[-1]+' ZIP 原件')
        if 'Unity 工程 ' in old:return group('Unity 工程',old.split(' ')[-1]+' 下载与版本')
        if old=='Unity 操作说明':return group('Unity 工程','操作说明')
        return group(old)
    if p in covers:
        cue=covers[p]
        return group(*track(cue),'招式档案' if cue in SKILLS else '动作档案')
    if not p.is_relative_to(C):return group('造型与声音',old)
    parts=p.relative_to(C).parts
    if 'reviews' in parts:return group('独立复审',old.removeprefix('审查 · '))
    if p.name=='版本记录.md':
        return group(*track(p.parent.name.split('_')[0]),'版本记录')
    if 'Unity' in parts or 'cinema' in parts:
        code=parts[1].split('_')[0]
        if 'Unity'in parts:
            view,tag=parts[-2],p.stem
            view='原入口 '+view
            tags={'Wide_Composite':'全景彩色','Wide_White':'全景白模','Wide_Body':'全景裸动作','Wide_Core':'全景核心层',
                 'Face_Composite':'正面','Side_Composite':'侧面','Back_Composite':'背面','ThreeQuarter_Composite':'前侧',
                 'Top_Composite':'俯视','Hand_Composite':'局部','Contact_Composite':'接触点'}
            if p.suffix=='.mp4':tag='彩色原速' if tag.endswith('Composite')else '白模原速'
            elif p.suffix=='.zip':tag='工程原包'
            else:
                ab,n=tag.rsplit('_',1)
                tag=tags.get(ab,ab)+' U'+n
        else:view='旧电影图组 '+parts[-2];tag='全景 U'+p.stem.rsplit('_',1)[-1]
        return group(*track(code),'上一版入口' if 'v008' in parts else '首次上架',view,tag)
    if 'history' in parts:
        cue=parts[4]
        suffix=' · '+parts[5] if len(parts)>6 else ''
        return group(*track(cue),'历史文稿',parts[3]+suffix)
    if 'replay' in parts:
        run,key=parts[3:5]
        return group('实机复玩',names.get(key,key),old.split(' · ')[-1])
    if 'work' in parts:return group('核对图',old.removeprefix('诊断 · '))
    if old.startswith('造型 · '):return group('造型与声音',old.split(' · ',1)[1])
    cue=next((key for key in NAMES if old.startswith(nam(key)+' · ')),None)
    if not cue:return group('其他对照',old)
    path=track(cue)
    suffix=old.split(' · ',1)[1]
    v=next((e for e in parts if re.fullmatch(r'v\d+',e)),'')
    if 'unity' in parts or 'takes' in parts:
        ver='过程 ' if 'takes' in parts else ('当前 ' if active[cue]==v else '旧版 ')
        name=suffix.split(v+' ',1)[-1]
        path.append(ver+v)
        if name.startswith('分解 U'):
            path.append('逐帧分解')
            name=name.split(' ',1)[-1]
        elif p.suffix!='.mp4':path.append('角度与分层')
        return group(*path,name)
    if 'film' in parts:return group(*path,'电影分解',v,suffix.split(v+' ',1)[-1])
    if '_peak' in p.stem:return group(*path,'主视觉',suffix.removeprefix('主视觉 '))
    if p.stem.startswith('G'):
        name=p.stem.split('_')[0]
        desc=suffix.removeprefix(v+' ').removesuffix(' '+p.stem)
        if desc and desc!=NAMES[cue]:name+=' '+desc
        return group(*path,'实机图组',v or '初版',name)
    return group(*path,'其他对照',suffix)
def retained_sources():
    catalog=load(NAV/'version-sources.json')
    assert catalog['original']==load(NAV/'before-all.json')['nextRole']
    sources={ROOT/s for s in catalog['files']}
    assert len(sources)==163
    for p in sources:
        assert p.is_relative_to(C/'skills') and p.suffix in ('.png','.jpg') and p.is_file()
        assert p.is_relative_to(p.parents[3]/'ref') and p.parents[3].name in {head(k).parent.name for k in SKILLS}
    return sources

def role_publication(base,rows):
    role=C.parents[2]
    files={role/k/v for k,values in base['folders'].items() for v in values}
    external=C.parents[1]/'_internal/asset_library/c6'
    for row in rows:
        p=ROOT/row['file']
        assert p.is_relative_to(C) or (p.is_relative_to(external) and p.suffix in ('.jpg','.png')),p
        assert p.is_file() and p.stat().st_size,p
        files.add(p)
    files.update(retained_sources())
    folders=defaultdict(list)
    for f in sorted(files,key=relative):
        rel=f.relative_to(role)
        folders[rel.parent.as_posix()].append(rel.name)
    return dict(base,folders=dict(folders))

def build():
    todo=list(LAND)+list(covers)
    todo+=sorted((M/'history').glob('v*/**/*.md'))
    todo+=sorted(C.glob('skills/k600*/版本记录.md'))
    initial=PREVIOUS_NAV/'official-role/initial-versions.json'
    if initial.is_file():
        # Compare exports to the current player, never to the growing list of
        # permanent files. A historical URL must remain a first-class entry.
        present=set(load(PREVIOUS_NAV/'official-role/links.json')['files'])
        oldfiles={item['file'] for item in load(initial)['entries']}
        prev=PREVIOUS_NAV/'official-role/edition8-versions.json'
        if prev.exists():oldfiles.update(item['file']for item in load(prev)['entries'])
        for rel in sorted(oldfiles-present):
            p=C.parents[2]/rel
            assert p.is_relative_to(C) and ('Unity' in p.parts or 'cinema' in p.parts)
            todo.append(p)
    todo+=sorted((M/'reviews').glob('**/report.md'))
    seen=set();data={};sources=defaultdict(set);labels=defaultdict(set);raw=defaultdict(set);thumbs=set()
    allowed=C.parents[1]/'_internal/asset_library/c6'
    def add_file(p,doc=None,lab='',h=None):
        p=p.absolute()
        if not (p.is_relative_to(C)or p.is_relative_to(allowed)):raise ValueError(str(p))
        assert p.is_file()and p.stat().st_size>0,p
        address=uri(h if h else HOST+'/file/'+relative(p))
        if address not in data:data[address]=p
        if doc:sources[address].add(relative(doc))
        if lab:labels[address].add(lab)
        if p.suffix=='.md' and p not in seen:todo.append(p)
    for q in todo.copy():add_file(q)
    while todo:
        f=todo.pop(0)
        if f.suffix!='.md' or f in seen:continue
        seen.add(f)
        for label,orig in urls(f):
            if orig.startswith('#'):continue
            if not orig.startswith('http'):
                raise ValueError('旧相对链接须复核 '+str(f)+' '+orig)
            addr=uri(orig);u=urlsplit(addr)
            if u.path.startswith('/file/'):
                destfile=ROOT/unquote(u.path[6:])
                add_file(destfile,f,label,orig)
            elif u.path=='/api/media':
                ft=ROOT/parse_qs(u.query)['path'][0]
                assert ft.is_relative_to(C) and ft.is_file()
                assert ft.suffix in ('.mp4','.zip','.jpg','.png'),ft
                raw[relative(ft)].add(relative(f))
                if ft.suffix=='.mp4':add_file(ft,f,label)
            elif u.path in ('/asset-library','/drama'):
                raw[addr].add(relative(f))
            else:raise ValueError(orig)
        for h in re.findall(r'!\[[^\]]*\]\((http[^)]+)\)',read(f)):
            u=urlsplit(h);assert u.path=='/api/media',h
            thumb=ROOT/parse_qs(u.query)['path'][0]
            assert thumb.is_file()and thumb.is_relative_to(C)
            thumbs.add(thumb)
    rows=[]
    active={k:status_rev(k) for k in NAMES}
    for addr,p in data.items():
        if 'Unity' in p.parts or 'cinema'in p.parts:group=9
        elif p in LAND:group=0
        elif p in covers:group=1 if covers[p]in SKILLS else 2
        elif p.suffix=='.md':group=4 if 'history'in p.parts else 3
        elif p.suffix in ('.mp4','.mp3'):group=5 if 'unity'in p.parts else 6
        elif 'film'in p.parts or '_peak'in p.name or 'J43_selected'in p.parts:group=7
        else:group=8
        label=navlabel(p,labels[addr],active)
        rows.append(dict(title=label,href=addr,group=group,file=relative(p),parents=sorted(sources[addr])))
    count=Counter(x['title']for x in rows)
    for r in rows:
        if count[r['title']]>1:r['title']+=' · '+Path(r['file']).stem
    cnt=Counter(r['title']for r in rows)
    for r in rows:
        if cnt[r['title']]>1:
            version='/'.join(Path(r['file']).parts[-4:-1])
            r['title']+=' '+version
        assert len(r['title'])<120 and len(r['href'])<4096
    ctr=Counter(x['title']for x in rows)
    assert max(ctr.values())==1,[t for t,v in ctr.items()if v>1][:10]
    rows.sort(key=lambda r:(r['group'],r['title']))
    params=dict(pages=len(seen),references=sum(len(s)for s in sources.values()),imagesEmbedded=len(thumbs),downloads={k:sorted(v)for k,v in raw.items()},entries=rows)
    textfile(NAV/'targets.json',json.dumps(params,ensure_ascii=False,indent=2))
    print('左栏目标',len(rows),'文稿',len(seen),'分项',dict(Counter(r['group']for r in rows)),'外层',len(raw),'缩略图',len(thumbs),flush=True)
    return rows
def registry():
    with urllib.request.urlopen(HOST+END,timeout=120)as f:rows=json.load(f)
    return {k['href']:k['title']for k in rows}
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def marker(row):return hashlib.sha256(row['href'].encode()).hexdigest()[:20]
def proof(row,tag):return NAV/tag/(marker(row)+'.json')
def checked(row,tag):
    f=proof(row,tag)
    if not f.exists():return False
    j=load(f)
    return bool(j.get('ok'))and j['title']==row['title']and j['href']==row['href']and j['digest']==digest(ROOT/row['file'])
if __name__=='__main__':
    build()
