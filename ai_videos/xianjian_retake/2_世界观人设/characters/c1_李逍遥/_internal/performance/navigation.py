"""Publish only documents reachable from the character sheet, including proof readers.

The role, costume and all other asset data still come from the drama registry.
This is a table of contents, never a second registry or a source of approvals.
"""
from pathlib import Path
from urllib.parse import unquote
from collections import Counter,defaultdict
import hashlib,json,re,os

home=Path(__file__).resolve().parent
role=home.parents[1]
drama=role.parents[2]
index=role.parent/'_internal/人物文档导航.json'
mirror=home/'_internal/阅读'
root=role/'c1_李逍遥.md'
cache=home/'_cache/navigation.json'
text_types={'.md','.txt','.json','.toml','.yaml','.yml','.jsonl'}
media={'.zip','.png','.mp4','.mp3','.jpg','.jpeg','.webp','.wav','.webm'}
surrogate={'.dat','.log','.py','.tsv','.diff',''}
def pack(ob):
    return json.dumps(ob,ensure_ascii=False,separators=(',',':')).encode('utf8')
def publish(dst,buf):
    if dst.is_file() and dst.read_bytes()==buf:return
    dst.parent.mkdir(parents=True,exist_ok=True)
    path=dst.with_name('.'+dst.name+f'.{os.getpid()}.tmp')
    path.write_bytes(buf)
    import time
    try:
        for step in range(12):
            try:
                os.replace(path,dst)
                break
            except PermissionError:
                if step==11:raise
                time.sleep(min(.07*2**step,1.5))
    finally:
        path.unlink(missing_ok=True)
def contents():
    files=set()
    todo=[root,role/'behavior.md']
    # Reviewed originals and their sealed copies each have a stable nav target.
    # Exclude drafts which have not yet been bound to a recorded signature.
    reviews=home/'reviews'
    for signed in reviews.glob('*/_internal/记录/*/output.md'):
        todo.append(signed)
        for original in signed.parents[3].glob('*.md'):
            if hashlib.sha256(original.read_bytes()).hexdigest()==signed.parent.name:
                todo.append(original)
    # A correction, independent replay, or pre-revision copy may be a page in
    # its own right. Give it an address without treating it as a new signature.
    # Top-level reports still require a sealed, byte-identical counterpart.
    for dossier in reviews.glob('*/k[12][0-9][0-9][0-9]_*'):
        for appendix in dossier.rglob('*.md'):
            if '_cache' not in appendix.parts:
                todo.append(appendix)
    # Earlier versions remain reachable even when superseded on a card. Only the
    # registered c1 work package and its existing two publication shelves are in scope.
    # Keep the current and the previous signed report adjacent in their version folders.
    for section in ('skills','actions'):
        shelf=role/section
        todo.extend(shelf.glob('*.md'))
        for unit in shelf.glob('k[12][0-9][0-9][0-9]_*'):
            if not unit.is_dir():continue
            todo.extend(unit.rglob('*.md'))
            # Include sealed media before the prose card is refreshed, and keep
            # previous paired cuts and their projects independently navigable.
            for digest in (unit/'Unity').glob('*/SHA256SUMS'):
                version=digest.parent
                files.add(digest)
                for ext in ('*.mp4','*.zip','*.tsv','*.txt'):
                    files.update(version.glob(ext))
            # A completed photographic receipt can precede the next prose edition.
            for photo in (unit/'cinema').glob('g*/*.png'):
                log=home/'stills'/unit.name.split('_',1)[0]/photo.parent.name/(photo.stem+'.log')
                if not log.exists():continue
                receipt=log.read_text('utf8',errors='replace')
                if 'rc=0' not in receipt:continue
                assert hashlib.sha256(photo.read_bytes()).hexdigest() in receipt
                files.update([photo,log,log.with_suffix('.txt')])
    docs=set()
    urls=defaultdict(set)
    counts=Counter()
    missing=[]
    while todo:
        a=todo.pop()
        if a in docs:continue
        docs.add(a)
        files.add(a)
        text=a.read_text('utf-8-sig')
        for url in re.findall(r'\]\(([^)]+)\)',text):
            counts['links']+=1
            if url.startswith('#'):continue
            if url.startswith(('http:','https:','/')):
                urls[url].add(a.relative_to(role).as_posix())
                continue
            sub=unquote(url.split('#')[0].split('?')[0].strip('<>'))
            # Frozen copies retain their signed bytes and the original relative base.
            archived=re.search(r'/(?:ref/_internal/冻结实录|_internal/检查/\w+/历史/(?:工程|导出)检查)_[a-f0-9]{10,64}\.md$',a.as_posix())
            target=Path(os.path.normpath((a.parent.parent if archived else a.parent)/sub))
            # A signed review may cite the reviewer's earlier signed report by
            # basename. Both versions can contain a different table at the same
            # relative path, so never flatten their evidence into one folder.
            if (not target.exists() and a.name=='output.md' and
                    a.parent.parent.name=='记录' and
                    a.parents[3].parent==home/'reviews' and
                    re.fullmatch(r'[a-zA-Z0-9_-]+\.md',sub)):
                earlier=a.parents[3]/sub
                if earlier.is_file():
                    older=a.parent.parent/hashlib.sha256(earlier.read_bytes()).hexdigest()/'output.md'
                    if older.is_file() and older.read_bytes()==earlier.read_bytes():
                        target=earlier
            if not target.is_relative_to(drama) or not target.is_file():
                missing.append((a,sub))
                continue
            files.add(target)
            if target.suffix=='.md' and target.is_relative_to(role):
                todo.append(target)
    if missing:raise ValueError(('Broken document links',len(missing),missing[:3]))
    return sorted(files),{k:sorted(v) for k,v in sorted(urls.items())},len(docs),counts['links']

def source(a,memo):
    stat=a.stat()
    key=a.relative_to(drama).as_posix()
    stamp=[stat.st_size,stat.st_mtime_ns]
    last=memo.get(key)
    if last and last[:2]==stamp:
        digest=last[-1]
    else:
        with a.open('rb') as stream:
            digest=hashlib.file_digest(stream,'sha256').hexdigest()
        memo[key]=stamp+[digest]
    note=f'{key}\n{stat.st_size:,} 字节 · SHA-256  {digest}\n\n'
    if a.suffix=='.dat':
        assert a.name=='frames.dat' and a.parent.parent==home/'takes'
        metadata=json.loads((a.parent/'capture.json').read_text('utf-8-sig'))
        return note+'实机采集原始帧流 · 二进制原件留在工程内。\n本页展示文件指纹与同一采集目录的参数。可从该段实机的对照页逐帧查看画面。\n\n'+json.dumps(metadata,ensure_ascii=False,indent=2)
    if a.suffix=='' and a.name!='SHA256SUMS':raise ValueError(key)
    body=a.read_text('utf-8-sig')
    if re.search(r'(?i)(authorization:\s*bearer\s+\S+|(?:api[-_]?key|access_token|password)\s*[=:]\s*["\x27]?[A-Za-z0-9_./+\-]{10,})',body):
        raise ValueError(('Private fields must not be published',key))
    return note+body

def catalog(paths):
    """Use explicit, current links and signed results. Never promote a candidate."""
    import progress
    selected=set(paths)
    cards={}
    for file in paths:
        if file.suffix!='.md' or file.stem!=file.parent.name or not re.match(r'k\d+_',file.stem):continue
        if file.parent.parent not in (role/'actions',role/'skills'):continue
        contents=file.read_text('utf-8-sig')
        unit=file.parent
        key,name=file.stem.split('_',1)
        n=int(key[1:])
        current=re.search(r'\]\(Unity/(\w+)/'+key+r'_Wide_Composite\.mp4\)',contents)
        raw=re.search(r'\]\((ref/[^)\n]+\.mp4)\)',contents)
        if n<2000:
            from recap import current as resolved
            newest=resolved(n)
            rev=newest.name if newest else None
        else:
            from stage_pages import lookup
            rev=lookup(n)
        if not rev:continue
        out=unit/'Unity'/rev
        if out/'SHA256SUMS' not in selected:
            if not current:continue
            rev=current[1]
            out=unit/'Unity'/rev
        if not all(out/(key+'_Wide_'+x+'.mp4') in selected for x in ('White','Composite')):
            raise ValueError(('current candidate is missing a sidebar video',key,rev))
        moments={}
        if (out/'逐帧对照.tsv').is_file():
            for line in (out/'逐帧对照.tsv').read_text('utf-8-sig').splitlines()[1:]:
                cells=line.split('\t')
                if len(cells)>4 and cells[0].isdigit() and cells[4].strip():
                    moments[cells[0]]=cells[4].strip()
        a,b,motion=progress.mark(n,out)
        report=progress.verified(n,out)
        art=report[1] if report else '未审'
        chosen=report[4] if report and art=='通过' else []
        lead=progress.select(n) if n<2000 else None
        if lead not in selected or (chosen and lead not in chosen):
            lead=next((x for x in chosen if x in selected and x.name.startswith('Wide_')),None)
        if not lead and not chosen:
            lead=next((x for x in paths if x.parent.parent==unit/'cinema' and x.name.startswith('Wide_') and x.suffix=='.png'),None)
        if n>=2000:
            # The still on the acting card should match the measured key pose,
            # not the first frame in an older batch or the first row of a table.
            keyframe=re.search(r'Unity/'+re.escape(rev)+r'/sequence/Wide_Composite_(\d{4})\.png',contents)
            if keyframe:
                pool=chosen or (unit/'cinema').glob('g*/Wide_'+keyframe[1]+'.png')
                preferred=sorted(x for x in pool if x in selected
                    and x.name=='Wide_'+keyframe[1]+'.png'
                    and (n!=2003 or (rev=='spray03' and x.parent.name!='g01')))
                if preferred:lead=preferred[-1]
                elif n==2003 and not chosen:lead=None
        if chosen and lead not in chosen:
            raise ValueError(('主视觉未入选',file,lead))
        cards[unit.name]=dict(id=key,character=role.name.split('_',1)[1],name=name,version=rev,
            motion=motion,art=art,technical='通过' if a==b=='通过' else f'工程{a} · 导出{b}',
            signed=[t.relative_to(unit).as_posix() for t in chosen if t in selected],
            lead=lead.relative_to(unit).as_posix() if lead else '',moments=moments,
            reference=raw[1] if raw and unit/raw[1] in selected else '',rate=50)
    return cards

def build(dest=index):
    audit={}
    if dest==index:
        from audit_shelf import make
        audit=make()
    paths,urls,docs,links=contents()
    memo=json.loads(cache.read_bytes()) if cache.exists() else {}
    shards=defaultdict(dict)
    allfiles=[]
    for a in paths:
        rel=a.relative_to(drama).as_posix()
        ext=a.suffix.lower()
        if ext in text_types|media:
            if ext in text_types and a.stat().st_size>1048576:
                raise ValueError(('link the corresponding registry view instead',rel))
            allfiles.append(rel)
        elif ext in surrogate:
            body=source(a,memo)
            # Use small stable buckets so a change does not invalidate every proof.
            bucket=hashlib.sha256(rel.encode('utf8')).hexdigest()[:2]
            shards[bucket][rel]=body
            allfiles.append([rel,bucket])
        else:raise ValueError(rel)
    for bucket,rows in sorted(shards.items()):
        data=pack(rows)
        if len(data)>1048576:raise ValueError(('proof bucket too large',bucket,len(data)))
        publish(mirror/(bucket+'.json'),data)
    publish(cache,pack(memo))
    folders=defaultdict(list)
    for item in allfiles:
        name=item if isinstance(item,str) else item[0]
        folder,leaf=name.rsplit('/',1)
        folders[folder].append(leaf if isinstance(item,str) else [leaf,item[1]])
    cards=catalog(paths)
    if audit:
        if {int(v['id'][1:]) for v in cards.values()}!=set(audit):
            raise ValueError('核验分项与人物动作卡目录不同步')
        for item in cards.values():
            version,done=audit[int(item['id'][1:])]
            if version!=item['version'] or (done and
                    (not item['signed'] or any(item[k]!='通过' for k in ['motion','art','technical']))):
                raise ValueError(('重新核对动作版本和入选图',item['id']))
            item['productionPassed']=done
    # Load other subjects only after all SHA and decision lookups finish.
    previous=index.read_bytes() if index.exists() else b'{}'
    record=json.loads(previous)
    prefix=role.relative_to(drama).as_posix()+'/'
    if role.name!='c1_李逍遥' or drama.name!='xianjian_retake':
        raise ValueError(('资产归属与工作包不一致',role))
    for name in folders:
        if '_transient' in name.split('/') or not (name==prefix[:-1] or name.startswith(prefix)
                or name.startswith('2_世界观人设/characters/_internal/casting/')
                or name.startswith('2_世界观人设/_internal/asset_library/c1/')):
            raise ValueError(('请核对李逍遥文档的长期存放路径',name))
    for subject,existing in record.items():
        if subject==role.name:continue
        previous_paths=existing.get('folders',{}) if isinstance(existing,dict) else existing
        if any(((z if isinstance(z,str) else z[0])+'/').startswith(prefix) for z in previous_paths):
            raise ValueError(('李逍遥文档已出现在其他角色下',subject))
    review_bases={}
    selected=set(paths)
    for page in paths:
        if page.suffix!='.md' or page.parent.parent!=home/'reviews':continue
        data=page.read_bytes()
        digest=hashlib.sha256(data).hexdigest()
        signed=page.parent/'_internal/记录'/digest/'output.md'
        if signed in selected and signed.read_bytes()==data:
            review_bases[page.relative_to(role).as_posix()]=digest
    old=record.get(role.name)
    record[role.name]=dict(old if isinstance(old,dict) else {},folders=folders,cards=cards,reviewBases=review_bases)
    data=pack(record)
    if len(data)>1048576:raise ValueError(('index too large',len(data)))
    if dest==index and (index.read_bytes() if index.exists() else b'{}')!=previous:
        raise RuntimeError('人物导航在合并时发生变化，请重新核对本人物的版本后再发布')
    publish(dest,data)
    actual=json.loads(dest.read_bytes())
    assert actual[role.name]==record[role.name]
    assert all(actual.get(k)==v for k,v in record.items() if k!=role.name)
    print('当前动作卡',len(cards),dict(Counter(x['motion'] for x in cards.values())))
    publish(home/'_cache/站内地址.json',pack(urls))
    print('人物文档导航',docs,'篇',links,'处链接',len(allfiles),'个文件',len(urls),'个站内入口',len(data),'字节',dict(Counter(a.suffix for a in paths)))
    return allfiles
if __name__=='__main__':build()
