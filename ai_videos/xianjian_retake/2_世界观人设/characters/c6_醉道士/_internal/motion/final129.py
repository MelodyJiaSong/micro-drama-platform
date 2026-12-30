"""c6 交付核对。仅使用本次发布清单、正式左栏实际回执和已签原件，不更改人物审批。"""
from formal129 import *
from settle132 import saved_rows,plan,received,read_live_folders
from home132 import verify_record
from collections import Counter
import verify_all129 as fileset
from urllib.parse import urlsplit
from checks import refhash
from publish_role129 import moments
from reader129 import ledgers
from versions132 import verify as verify_sources
from pathlib import Path
from functools import lru_cache
auditdir=NAV/'receipts'
auditdir.mkdir(parents=True,exist_ok=True)
def emit(p,value):
    textfile(p,json.dumps(value,ensure_ascii=False,indent=2))
def blame(issue,obj):
    raise ValueError((issue,obj))
def check_content(p,j):
    if p.suffix=='.md':
        assert j['len']>35 and not j['broken'] and not j['lost'],(p,j)
        return
    if p.suffix=='.zip':
        assert digest(p)==j['download'] and p.stat().st_size==j['bytes'],p
    elif p.suffix in ('.jpg','.jpeg','.png','.webp'):
        assert j['width']>0 and j['height']>0
    else:
        assert j['duration']>0 and not j['error']
        if p.suffix=='.mp4':
            assert 0<j['seek']<j['duration'] and j['width'] and j['height'],p
def rec(p):return received(p)
def perm(p,entry,strict,binding):
    f=rec(p)
    if not f.is_file():return '未点击'
    value=load(f)
    if not value.get('ok'):return '待复测'
    assert value.get('opened')and value.get('restored')and value.get('entry')and value.get('trail'),p
    assert value['selection']=='permanent' and value['role']==binding and value['trail'][0].startswith('醉道士 · c6')
    row=value['file']
    if row['path']!=relative(p):return '入口变化'
    if (strict or p.suffix=='.md') and row['sha']!=digest(p):return '已换内容'
    card=entry['cards'].get(p.parent.name) if p in {head(k)for k in SKILLS} else {}
    if row['card']!=card:return '已换技能卡'
    if strict:check_content(p,value['content'])
    if card:
        k=card['id']
        assert k in SKILLS and card['version']=='v009' and card['lead'] in card['signed']
        assert card['motion']==card['art']==card['technical']=='通过'
        q=value['panel']
        if not q.get('beats'):return '待验关键帧'
        assert q['cue']==k and q['version']=='v009' and q['played'] and q['raw']>0 and q['pair']>0
        assert q['project']==load(M/'checks/v009/reopen.json')['archive']
        v=status_rev(k)
        pack=load(M/'checks'/v/k/'pack.json')
        assert round(q['pair']*30)==pack['frames']
        assert q['first'].startswith('U1 ')and q['seek'].startswith('U'+str(pack['frames']-2)+' ')
        assert set(q['signed'])=={relative(p.parent/s) for s in card['signed']} and len(card['signed'])>=4
        assert q['versions']=={'v007':11,'v008':11,'v009':11}
        assert q['photos']==sum(q['versions'].values())+len(q['signed'])+len(q['previousFilm'])
        assert len(q['previousFilm'])==int(k=='k6005')
        assert {n:e['label']for n,e in q['beats'].items()}==card['moments']==moments(k,pack)
        assert all(e['actual']==[int(n)]*2 for n,e in q['beats'].items())
        assert NAMES[k] in q['heading'] and '工程与导出 通过' in q['heading'] and '电影图组 通过'in q['heading']
    return '通过'
def linked_pictures(pages,aliases):
    sources={}
    occurrences=0
    for page in pages:
        body=read(page)
        for tile in re.finditer(r'!\[[^\]]*\]\((http[^)]+)\)',body):
            media=urlsplit(tile[1])
            assert media.path=='/api/media',tile[1]
            pic=ROOT/parse_qs(media.query)['path'][0]
            assert pic.is_file() and pic.is_relative_to(C) and '_transient' not in pic.parts
            target=re.match(r'\]\((http[^)]+)\)',body[tile.end():])
            assert target and tile.start()>0 and body[tile.start()-1]=='[',(page,pic)
            original=unquote(urlsplit(target[1]).path)
            assert original.startswith('/file/') and original[6:] in aliases,(page,original)
            source=ROOT/original[6:]
            assert pic==source or (pic.is_relative_to(M/'web') and source.name in pic.name),(pic,source)
            assert sources.setdefault(pic,source)==source,(pic,source)
            occurrences+=1
    return dict(inlinePictures=len(sources),pictureDestinations=len(set(sources.values())),pictureOccurrences=occurrences)
def full_manifest(r,entry,active):
    pages={ROOT/x['file'] for x in r['entries']if x['file'].endswith('.md')}
    assert len(pages)==r['pages']
    tiles={x['file']for x in r['entries']}
    aliases={relative(p)for p in active}
    baseline=PREVIOUS_NAV/'official-role'
    orig=load(baseline/'links.json')
    assert tiles<=aliases==plan(entry,active,r['entries'])
    references=verify_sources()
    assert set(references)<aliases and set(references).isdisjoint(tiles)
    assert role_binding(entry)==load(NAV/'before-sources.json')['nextRole']
    groupSet=aliases
    assert {relative(BASE/s)for s in orig['files']}<=aliases
    clips={relative(f) for f in HOME_R.glob('*/*/play.mp4') if (f.parent/'receipt.json').exists()}
    assert len(clips)==67 and clips<=tiles,(len(clips),clips-tiles)
    originals=load(M/'checks/observed/replays129.json')
    assert originals['index']==digest(C/'实机索引.md') and not originals['errors']
    assert originals['files']==len(clips) and originals['changes']==99699
    assert {relative(HOME_R/id/'play.mp4')for id in originals['records']}==clips
    for id,status in originals['records'].items():
        unit=HOME_R/id
        assert [digest(unit/file) for file in ['receipt.json','scan.json','video.json']]==[status[j]for j in ['receipt','scan','video']]
        hit=rec(unit/'play.mp4')
        assert status['hash']['play.mp4']==load(hit)['file']['sha']
    assert all(relative(C/'实机索引.md')in e['parents']for e in r['entries'] if e['file']in clips)
    assert all(relative(f) in tiles for f in C.rglob('*.md') if not {'_internal','Library','Temp','Packages','obj','Logs','.git'}.intersection(f.relative_to(C).parts))
    film=load(M/'checks/observed/selected_film129.json')['requests']
    assert set(film)=={x['file']for x in orig['entries'] if '/cinema/'in x['file']}
    for destpath,obj in film.items():
        assert obj['id'] and obj['provider']=='codex_imagegen'
        assert obj['sha256']==digest(BASE/destpath)==digest(BASE/obj['original'])
    assert len({v['sha256'] for v in film.values()})==59
    for f in ['initial-versions.json','edition8-versions.json','links.json']:
        docket=load(baseline/f)
        assert all(relative(BASE/s)in groupSet for s in docket['files']),f
        for line in docket['entries']:
            path=BASE/line['file'];real=BASE/line['source']
            assert path.is_file()and real.is_file()and path.stat().st_size==line['bytes'],line
            assert os.path.samefile(path,real)or digest(path)==digest(real),path
    assert len(tiles)==len(r['entries'])==len({row['href'] for row in r['entries']})==len({row['title']for row in r['entries']})
    for p in [C/'c6_醉道士.md',C/'actions/README.md',C/'skills/README.md',C/'交付核对.md',C/'实机索引.md',C/'C6Motion/README.md',C/'behavior.md',C/'skills/制作进度.md']:
        assert relative(p) in aliases&tiles,p
    for f in set(C.glob('motion/v*/README.md'))|set(M.glob('history/v*/**/*.md'))|set(M.glob('reviews/**/report.md'))|set(C.glob('skills/k*/版本记录.md')):
        assert f in pages,f
    for cue in NAMES:assert relative(head(cue))in aliases&tiles,cue
    internal={'/asset-library?drama=xianjian_retake&category='+quote('角色')+'&subject=c6'+e for e in ('','&pack=c6_base-01')}
    assert set(r['downloads'])-groupSet==internal
    summary=load(store/'registry-links.json')
    assert summary['ok'] and len(summary['originals'])==5 and len(summary['routes'])==2
    assert {e['address']for e in summary['routes'] if e['restored']}==internal
    assert {e['node']for e in summary['routes']}=={pref,pref+'/c6_base-01'}
    for e in summary['routes']:
        assert set(e['links'])<=aliases
        assert all(w in e['summary']for w in ['替身动作通过 7 项','电影图组通过 7 项'])
    mapping={x['href']:x for x in r['entries']}
    found=set();raw=set();links=0
    for page in pages:
        for text,href in urls(page):
            if href.startswith('#'):continue
            addr=uri(href)
            if addr in internal:
                assert relative(page) in r['downloads'][addr]
            elif addr.startswith('/api/media?'):
                path=parse_qs(urlsplit(addr).query)['path'][0]
                assert path in groupSet and relative(page)in r['downloads'][path],(page,path)
                raw.add(path)
            else:
                assert addr in mapping and mapping[addr]['file'] in aliases and relative(page)in mapping[addr]['parents'],(page,href)
                found.add((addr,relative(page)))
            links+=1
    pictures=linked_pictures(pages,aliases)
    assert pictures['inlinePictures']==r['imagesEmbedded']
    assert raw|internal==set(r['downloads'])
    return dict(permanentFiles=len(aliases),retainedSources=len(references),permanentRoutes=len(internal),grouped=0,overlap=0,visibleDestinations=len(groupSet)+len(internal),documents=len(pages),**pictures,urlOccurrences=links,rawMedia=len(raw),replays=len(clips),changes=originals['changes'],jpgs=sum(Path(x).suffix=='.jpg'for x in groupSet))
def pending_temporary(rows,active):
    locations={relative(p)for p in active}
    current=registry()
    stray={}
    for addr,label in current.items():
        target=unquote(urlsplit(addr).path)
        if (label.startswith('酒剑仙 › ') or
                (target.startswith('/file/') and (target[6:] in locations or target[6:].startswith(relative(C)+'/')))):
            stray[addr]=label
    assert not stray,('仍有重复临时入口',len(stray),list(stray.values())[:4])
    moves=[json.loads(line)for line in read(NAV/'transfer.jsonl').splitlines() if line]
    completed=[x['id'] for x in moves if x['action']=='transferred']
    assert len(completed)==len(set(completed)) and set(completed)=={marker(row) for row in rows}
    return len(stray)
def inspect_all(strict=False):
    r=load(NAV/'targets.json')
    assert saved_rows()==r['entries']
    entry,active=known()
    binding=role_binding(entry)
    permanent=[(p,perm(p,entry,strict,binding)) for p in active]
    core=[row for row in r['entries']if row['group']<3]
    cli=[row for row in core if not verify_record(row)]
    count=Counter(t for _,t in permanent)
    left=[s for s,t in permanent if t!='通过']
    print('人物常驻文件',len(permanent),dict(count),flush=True)
    if left:print('待核实项',[s.name for s in left[:3]],flush=True)
    print('首页逐层打开',len(core)-len(cli),'/',len(core),flush=True)
    if not strict:return
    assert not left,'有入口须实测'
    stats=full_manifest(r,entry,active)
    print('覆盖',stats,flush=True)
    assert not cli,[r['title']for r in cli[:4]]
    stats['grouped']=pending_temporary(r['entries'],active)
    treehash,_=read_live_folders({relative(f)for f in active},binding)
    tree=load(auditdir/'live-tree.json')
    actualTree=load(auditdir/'published-tree.json')
    assert actualTree['role']==binding and actualTree['nodes']==tree['nodes']
    assert actualTree['folders']==tree['folders'] and actualTree['scripts']
    for p in active:
        hit=load(rec(p))
        actual=tree['nodes'][relative(p)]
        assert hit['trail']==actual['trail'] and hit['entry']==actual['label'],p
    for transfer in map(json.loads,read(NAV/'transfer.jsonl').splitlines()):
        if transfer.get('kind')=='permanent-tree':
            assert transfer['proof']==treehash
    stats['groups']=tree['folders']
    site=load(auditdir/'on-site/result.json')
    assert site['site']==local and site['onOfficialSite'] and site['role']==binding
    assert site['script']==digest(CHECK) and set(site['pages'])=={row['file']for row in core}
    for name,current in site['pages'].items():
        original=load(rec(ROOT/name))
        assert current['permanent'] and current['restored'] and current['selected']==name
        assert current['sha']==original['file']['sha'] and current['url']==local+encoded(ROOT/name)
        assert current['path'][-1]==original['entry']
        check_content(ROOT/name,current['content'])
    assert stats['visibleDestinations']==1877 and stats['documents']==99 and stats['retainedSources']==163
    assert stats['urlOccurrences']==sum(load(rec(p))['content']['linked']for p in active if p.suffix=='.md')
    assert stats['pictureOccurrences']==sum(load(rec(p))['content']['pictures']for p in active if p.suffix=='.md')
    return r,entry,active,stats
def packet(k,r,entry,active,archive):
    q=archive['records'][k];v=q['revision']
    pk=dest(k)
    cover=relative(head(k))
    parts=[p for p in active if p.is_relative_to(pk)or p==head(k)]
    assert head(k) in parts
    watched={relative(p):digest(rec(p))for p in parts}
    rows=[row for row in r['entries'] if cover in row['parents'] or row['file']==cover or row['file']==relative(M/q['report']) or row['title'].startswith('酒剑仙 › '+('技能'if k in SKILLS else '日常表演')+' › '+k+' ')]
    paths={row['file']for row in rows}
    assert cover in paths and relative(M/q['report'])in paths and len(rows)>5,k
    for ver in (v,'v009'):
        zipfile=C/load(M/'takes'/ver/'source.json')['artifact']
        for z in (zipfile,zipfile.parent/'README.md'):
            if relative(z)not in paths:
                rows.append(next(n for n in r['entries']if n['file']==relative(z)))
                paths.add(relative(z))
    for movie in q['clips']:assert relative(outpath(v,k)/movie) in paths
    watched.update({row['file']:digest(rec(ROOT/row['file']))for row in rows})
    assert all(relative(outpath(v,k)/name) in watched for name in q['clips'])
    assert relative(M/q['report']) in watched
    base=rec(head(k));clicked=load(base)
    assert clicked['file']['sha']==q['page'] and clicked['opened'] and clicked['restored']
    page=(next(row for row in r['entries']if row['file']==cover))
    card=entry['cards'][pk.name]if k in SKILLS else {}
    if card:
        assert clicked['file']['card']==card
        assert set(card['signed'])<={p.relative_to(pk).as_posix()for p in parts if 'cinema' in p.parts}
        for revision in ('v009','v008','v007'):
            assert len([p for p in parts if p.parent==pk/'Unity'/revision])==14
        assert pk/card['reference'] in parts and (pk/card['reference']).suffix=='.mp4'
    basefields={z:q[z]for z in ('cue','revision','archive','sourceFingerprint','page','signature','report')}
    work=archive['desktop']
    web=dict(**basefields,state='通过',scope='当前作品页与左栏，实际点击刷新、播放定位、图片和下载。',permanent=watched,transient={},role=role_binding(entry),officialCheck=digest(proof(page,'official')),project=work['work'],panel=clicked.get('panel',{}),card=card)
    final=dict(**basefields,state='通过',scope='酒剑仙单人替身动作和证据。未代签人物库审批、多人联演或正式影片。',technical=q,editable=work,baseline=archive['baseline'],recordings=digest(M/'checks/observed/replays129.json'),web=refhash(web))
    return web,final
def persist(path,info,save):
    if path.is_file():
        prev=load(path)
        if prev.get('reference')==refhash(info):
            exact={k:v for k,v in prev.items()if k not in ('reference','recorded','checker')}
            assert exact==info
            return
        if save:
            backup=path.parent/'history'/(path.stem+'_'+digest(path)[:16]+'.json')
            if not backup.is_file():textfile(backup,read(path))
    assert save,'核对回执内容或摘要有变化 '+str(path)
    emit(path,dict(**info,reference=refhash(info),recorded=now(),checker=digest(Path(__file__))))
def actor_scope(active,entry):
    """核对所挂目标与人物包、版本原件及剧级登记的权属，不改变登记。"""
    published={relative(p):load(rec(p))['file']['sha'] for p in active}
    principal=C.name.split('_',1)[0]
    assert principal=='c6' and all(x['character']=='醉道士 · 酒剑仙' and x['id']in SKILLS for x in entry['cards'].values())
    shared=C.parents[1]/'_internal/asset_library/c6/base-01'
    exterior={p for p in active if not p.is_relative_to(C)}
    assert exterior=={shared/'card.jpg',shared/'expressions.png'}
    for p in active:
        assert p.resolve(strict=True).is_relative_to(shared if p in exterior else C)
        if p.is_relative_to(C/'skills')and p.parent!=C/'skills':
            assert p.relative_to(C/'skills').parts[0] in entry['cards']
        if p.is_relative_to(C/'actions')and p.parent!=C/'actions':
            assert p.relative_to(C/'actions').parts[0] in set(NAMES)-set(SKILLS)
    actors=load(rolefile)
    assert actors[C.name]==entry
    other=set()
    for actor,row in actors.items():
        if actor==C.name:continue
        if isinstance(row,list):
            other.update(relative(BASE/(z[0]if isinstance(z,list)else z))for z in row)
            continue
        for folder,children in row.get('folders',{}).items():
            other.update(relative(BASE/folder/(leaf[0]if isinstance(leaf,list)else leaf))for leaf in children)
    assert not other.intersection(published),'与其他人物导航重合'
    db=load(BASE/'_internal/asset_registry.json')
    assert db['drama']==BASE.name
    selected=next(c for c in db['packages']if c['id']=='c6_base-01')
    assert selected['characterId']==principal and selected['character']=='醉道士'
    hits={}
    contents=set(published.values())
    for asset in db['assets']:
        path=asset.get('path')
        if path not in published and asset.get('sha256')not in contents:continue
        assert asset['subject']==principal and asset['category']=='角色' and asset['character']=='醉道士',asset['id']
        if path in published:
            assert asset['sha256']==published[path]
            hits[asset['id']]=path
    for slot in ('card','portrait','views','expressions','voice'):
        ref=selected[slot]
        assert published[hits[ref['id']]]==ref['sha256']
    originals=set()
    for group in ('initial-versions','edition8-versions','links'):
        for link in load(PREVIOUS_NAV/'official-role'/(group+'.json'))['entries']:
            p=BASE/link['source']
            assert p.resolve(strict=True).is_relative_to(C)
            originals.add(relative(p))
    return dict(character=principal,package=selected['id'],filesUnderRole=len(active)-len(exterior),
                registeredImages=sorted(map(relative,exterior)),matched=hits,verifiedOriginals=len(originals),
                otherCharacters=0,environmentAssets=0)
def close(save):
    r,entry,active,stats=inspect_all(True)
    ownership=actor_scope(active,entry)
    print('独立归属',ownership['character'],ownership['filesUnderRole'],len(ownership['registeredImages']),'其他人物',ownership['otherCharacters'],'环境',ownership['environmentAssets'],flush=True)
    bookmarks=load(auditdir/'deeplinks.json')
    assert bookmarks['role']==role_binding(entry) and bookmarks['aliases']==len(r['entries'])
    assert bookmarks['noTemporarySelection'] and bookmarks['inTransient']==0
    assert bookmarks['inRole']+bookmarks['inRegistry']==len(active)
    assert bookmarks['checked']==len(bookmarks['tests'])==len({a['href']for a in bookmarks['tests']})==10
    assert all(a['opened'] and a['restored'] and a['lifetime']=='permanent' and a['digest']==digest(ROOT/a['path'])for a in bookmarks['tests'])
    cert=fileset.test()
    assert cert==load(fileset.OBS/'archive129.json')
    assert cert['desktop']['work'] in read(M/'reviews/r04/fix/report.md')
    pending=[]
    for k in NAMES:
        v=cert['records'][k]['revision']
        for filename,obj in zip(('web','final'),packet(k,r,entry,active,cert)):
            pending.append((M/'checks'/v/k/(filename+'.json'),obj))
    for path,obj in pending:persist(path,obj,save)
    result={'coverage':stats,'ownership':ownership,'when':now(),'proof':{relative(f):digest(f) for f,v in pending},'report':digest(fileset.OBS/'archive129.json'),'contents':digest(NAV/'targets.json'),'cards':refhash(entry),'permanent':{relative(p):digest(rec(p)) for p in active},'transient':{},'fromHome':{e['file']:digest(proof(e,'official')) for e in r['entries'] if e['group']<3},'transfers':digest(NAV/'transfer.jsonl'),'bookmarks':digest(auditdir/'deeplinks.json'),'tree':digest(auditdir/'live-tree.json'),'publishedTree':digest(auditdir/'published-tree.json'),'placement':digest(auditdir/'placement.json'),'latestHome':digest(auditdir/'on-site/result.json'),'registry':digest(store/'registry-links.json'),'sourceIndex':digest(NAV/'version-sources.json'),'imageReceipts':digest(M/'checks/observed/selected_film129.json'),'film':sum(len(c['signed'])for c in entry['cards'].values()),'beats':sum(len(c['moments'])for c in entry['cards'].values()),'approvals':entry.get('approved',[])}
    assert all(score(k,status_rev(k))[key]=='通过'for k in NAMES for key in ('web','final','pack','review','source','original'))
    emit(auditdir/('checks.json'if save else 'published.json'),result)
    print('通过',stats,'图组张数',result['film'],'快捷帧',result['beats'],'本人确认',result['approvals'],flush=True)
if __name__=='__main__':
    if '--save' in sys.argv:close(True)
    elif '--final' in sys.argv:close(False)
    elif '--manifest' in sys.argv:
        entry,active=known()
        print(full_manifest(load(NAV/'targets.json'),entry,active))
    else:inspect_all('--all'in sys.argv)
