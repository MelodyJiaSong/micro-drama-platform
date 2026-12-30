"""Write a small evidence snapshot for hand-off. This never runs generation or marks QC complete."""
from __future__ import annotations

from datetime import datetime
from hashlib import file_digest, sha256
from PIL import Image
import json
from scout.plates import PLATES, recipe
from scout.shelter import ALGORITHM, read_proof
from pathlib import Path

BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
WEB=ROOT.parent/'ai_videos/_shared/_internal/public_assets'
CACHE=ROOT.parent/'.cache/public_assets'
RESEARCH=BASE/'research/lotr'


def read(f, default=None):
    if not f.exists():return default
    return json.loads(f.read_text('utf8'))


def signature(f):
    if not f.is_file():return None
    with f.open('rb') as raw:
        return file_digest(raw,'sha256').hexdigest()


def navigation(catalog):
    """Only reuse evidence when the tested code and all routes still refer to this catalog."""
    evidence=read(BASE/'navigation_report_5174.json',{})
    result=dict(complete=False,tested=[],total=0)
    try:
        from verify_navigation import navigation_scopes,stamp
        scopes=navigation_scopes({'items':catalog.get('items',[]),'studies':catalog.get('studies',[])})
        result['total']=len(scopes)
        before=stamp()
    except (ImportError,OSError) as err:
        result['error']=str(err)
        return result
    ident=sha256(json.dumps(before,sort_keys=True).encode()).hexdigest()
    directory=CACHE/'navigation'/'5174'/ident[:16]
    for f in sorted(directory.glob('*.json')):
        r=read(f)
        if f.stem in scopes and r.get('binding')==ident and r.get('group')==f.stem:
            result['tested'].append(f.stem)
    if (all(evidence.get(k)==v for k,v in before.items()) and
        evidence.get('server')=='http://127.0.0.1:5174' and
        evidence.get('summary',{}).get('unmapped')==0):
        result.update(complete=True,when=evidence['when'],summary=evidence['summary'])
    return result


def nav_report(result,rows):
    visit=result['navigation']
    rows.extend(['','## 左栏逐项核验','','常设入口在 AI Videos → 公共资产库。续做记录和工程快照均在「制作记录」下。',''])
    if visit['complete']:
        summary=visit['summary']
        rows.extend([
            '核验时间　'+visit['when'],'',
            f"通过 5174 管理站左栏实际打开 {summary['routes']} 条常设路径、{summary['records']} 项制作记录。其中 {summary['guidelines']} 个通用指南与模板入口已核对选中项及正文。",
            f"在网页三维模型上复核 {summary['modelViews']} 个机位的目标点、轨道和视场角，检查切换机位时模型是否复用。核对 {summary.get('thumbnails',0)} 张选景小图与对应机位。",
            f"核对 {summary['localSha']} 个本地文件的下载地址与内容指纹、{summary['blobs']} 份浏览器生成的下载和 {summary['externalTargets']} 个外部出处目标。其中 {summary.get('zipMatches',0)} 份下载还与压缩包中的原文件逐字节比对。检查出处链接时未访问外部网站。",'',
            f"图册共 {summary['handbookLinks']} 个链接。全部页面共采集 {summary['uniqueLinks']} 种链接目标与下载名组合，未对应至左栏 {summary['unmapped']} 个。"
        ])
    else:
        rows.append(f"当前目录与界面版本已核验 {len(visit['tested'])} / {visit['total']} 组，尚未完成所有链接与左栏的交叉核对。")
        if visit['tested']:
            rows.extend(['','已有逐组记录　'+'、'.join(visit['tested'])])
        if visit.get('error'):
            rows.append('本次未能读取浏览器测试依赖，请在本地制作环境重新生成快照。')


def at_site(key):
    folder=ROOT/'background'/key
    inner=folder/'_internal'
    mesh=signature(folder/(key+'.blend'))
    geometry=read(inner/'geometry_check.json',{})
    layout=read(inner/'layout.json',{})
    draft=read(inner/'design.json',{})
    lighting=read(inner/'lighting/check.json',{})
    plates=read(inner/'plates/check.json',{})
    record=read(inner/'package.json',{})
    def matches(stamp,folder):
        return bool(stamp and all(v.get('file') and v.get('sha256') and
                     signature(inner/folder/v['file'])==v['sha256'] for v in stamp))
    cams=[v['id'] for v in layout.get('cameras',[])]
    result={'id':key,'name':draft.get('name'),'spaces':len(layout.get('structure',{}).get('rooms',[])),'draftVersion':read(inner/'selection.json',{}).get('version'),
            'model':mesh,'modelMatchesAudit':bool(mesh and mesh==geometry.get('blend_sha256') and not geometry.get('errors') and geometry.get('layout_sha256')==signature(inner/'layout.json') and signature(inner/'design.json')==geometry.get('design_sha256') and signature(folder/(key+'.glb'))==geometry.get('preview',{}).get('sha256')),
            'geometryAudit':signature(inner/'geometry_check.json'),
            'source':signature(BASE/'scout'/(key.lower()+'.py')),
            'lightingMatches':bool(mesh and mesh==lighting.get('blend_sha256') and
                 sorted(v['id'] for v in lighting.get('views',[]))==sorted(cams) and matches(lighting.get('views'),'lighting')),
            'sectionsMatch':bool(mesh and mesh==plates.get('blend') and key in PLATES and
                 plates.get('cameras')==recipe(key) and plates.get('layout')==signature(inner/'layout.json') and
                 [v['key'] for v in plates.get('views',[])]==list(PLATES[key]) and matches(plates.get('views'),'plates')),
            'evidence':record.get('evidence'),'assessment':(record.get('assessment') or {}).get('label')}
    preview=geometry.get('preview',{})
    tone=preview.get('shelter',{})
    result['previewColor']=None
    if (result['modelMatchesAudit'] and tone.get('version')==ALGORITHM
            and tone.get('triangles')==preview.get('triangles') and tone.get('geometry')
            and read_proof(folder/(key+'.glb'))==tone):
        result['previewColor']=tone
    result['pathCheck']=geometry.get('path',{}) if result['modelMatchesAudit'] else {}
    result['cameraCount']=len(cams)
    result['renderedCameraCount']=0
    result['fullHdCount']=0
    ready=set()
    if result['lightingMatches']:
        lights=lighting['views']
    else:
        progress=read(inner/'lighting/in_progress.json',{})
        if not mesh or (progress.get('blend'),progress.get('width'),progress.get('worker'))!=(
                mesh,1920,signature(BASE/'scout/inspect_lighting.py')):
            progress={}
        lights=[v for k,v in progress.get('completed',{}).items()
                if k in cams and v['id']==k and v['file']==k+'.jpg' and
                signature(inner/'lighting'/v['file'])==v['sha256']]
    for v in lights:
        with Image.open(inner/'lighting'/v['file']) as pic:
            result['renderedCameraCount']+=1
            if pic.size==(1920,1080):ready.add(v['id'])
    result['fullHdCount']=len(ready)
    result['missingViews']=[cam for cam in cams if cam not in ready]
    result['lightingMatches']=result['lightingMatches'] and not result['missingViews']
    result['plateCount']=len(PLATES.get(key,{}))
    result['finishedPlates']=0
    available=set()
    if result['plateCount'] and mesh:
        for report in [plates,read(inner/'plates/in_progress.json',{})]:
            if report.get('blend')!=mesh or report.get('layout')!=signature(inner/'layout.json'):continue
            for view in report.get('views',[]):
                code=view['key']
                if (code in PLATES[key] and view.get('file')==code+'.jpg' and
                        report.get('cameras',{}).get(code)==recipe(key)[code] and matches([view],'plates')):
                    available.add(code)
        result['finishedPlates']=len(available)
    result['missingPlates']=[k for k in PLATES.get(key,{}) if k not in available]
    result['matchesSelection']=bool(result['draftVersion'] and record.get('selection')==signature(inner/'selection.json'))
    result['pendingSelection']=(inner/'selection.pending.json').is_file()
    result['inputs']=[p.stem for p in sorted(WEB.glob(key+'_*_v*.png'))]
    result['reservedWithoutFile']=[]
    for p in (CACHE/'requests').glob(key+'_*.json'):
        if not (WEB/(p.stem+'.png')).exists():result['reservedWithoutFile'].append(p.stem)
    return result


def detail_status(folder,graph,online):
    from scout.detail_views import digest
    ident=graph['instance']
    instance=folder/'instances'/ident
    source=instance/'_internal'
    children={v['parent'] for v in graph['nodes'].values()}
    leaves={k:n for k,n in graph['nodes'].items() if k not in children}
    plan=read(source/'detail_plan.json',{})
    rows=plan.get('shots',{})
    proof=read(source/'detail_check.json',{})
    stamp=proof.get('binding',{})
    reviewed=read(source/'detail_inspection.json',{}).get('checked',{})
    eligible=bool(plan.get('instance')==ident and plan.get('model')==graph['base'] and
                  stamp.get('base')==graph['base'] and stamp.get('instance')==ident and
                  stamp.get('worker')==signature(BASE/'scout/detail_views.py') and
                  stamp.get('width')==1920 and stamp.get('samples',0)>=24)
    sight=read(source/'detail_geometry.json',{})
    traced=bool(rows and sight.get('worker')==signature(BASE/'scout/check_detail_sight.py') and
                sight.get('plan')==signature(source/'detail_plan.json') and
                sight.get('base')==graph['base'] and sight.get('assembly')==graph['assembly'] and
                set(sight.get('views',{}))==set(rows))
    published={row['file']:row['sha256'] for row in online.get('detailImages',[])}
    ready=[];seen=[];live=[]
    coverage={k:len(v['cameras']) for k,v in graph['nodes'].items()}
    for key,row in rows.items():
        if not eligible:continue
        rec=proof.get('views',{}).get(key)
        name=f"{graph['site']}_detail_{key}.jpg"
        if (not rec or rec.get('camera')!=digest(row) or rec.get('file')!=name or
            signature(instance/'details'/name)!=rec.get('sha256')):continue
        ready.append(key)
        if reviewed.get(key,{}).get('photo')==rec['sha256']:seen.append(key)
        if published.get(name)==rec['sha256'] and signature(WEB/name)==rec['sha256']:
            live.append(key)
            coverage[row['space']]+=1
    missing=[key for key in leaves if coverage[key]<2]
    return dict(leaves=len(leaves),assigned=len(rows),ready=ready,seen=seen,live=live,traced=traced,
                missing=missing,uncovered=[key for key in leaves if not coverage[key]],
                remaining=sorted(set(rows)-set(ready)))


def detail_report(active,rows):
    current=[(s['name'],s['details']) for s in active if s.get('details')]
    if not current:return
    totals=lambda k:sum(len(d[k]) for _,d in current)
    count=sum(d['leaves'] for _,d in current)
    rows.extend(['','## 末级空间的补充角度','',
        f"共 {count} 个末级空间，已在架的图组中 {count-totals('missing')} 个有两个以上取景角度。",
        f"在同一版场地上安排 {sum(d['assigned'] for _,d in current)} 个补充角度。已核对 {totals('ready')} 张高清实渲的文件和相机，作者已查看 {totals('seen')} 张，已上架 {totals('live')} 张。",'',
        '按末级空间的专属机位统计，每套设计图与同机位模型对照算一个角度。补图只记录模型实渲。取景检查按画面采样视线，未代替逐张查看和独立验收。','',
        '| 场地 | 末级空间 | 补图与计划 | 视线采样 | 作者已看 | 补图在架 | 在架不足两角度 |',
        '|---|---:|---:|---|---:|---:|---:|'])
    for name,r in current:
        proof='完成' if r['traced'] else '待核' if r['assigned'] else '无需补拍'
        rows.append(f"| {name} | {r['leaves']} | {len(r['ready'])} / {r['assigned']} | {proof} | {len(r['seen'])} | {len(r['live'])} | {len(r['missing'])} |")
    if any(d['remaining'] for _,d in current):
        rows.extend(['','高清补图按机位断点续做。试图和已换机位的旧图不计入。',''])
        for name,r in current:
            if r['remaining']:rows.append(f"- {name}　剩余 {len(r['remaining'])} 个机位，先核对 {', '.join(r['remaining'][:3])}。")


def assembly_status(site,online,library):
    """Bind the assembly, UI projection and unpacked checks to the same files."""
    key=site['id']
    folder=ROOT/'background'/key
    layout=read(folder/'_internal/layout.json',{})
    ident=layout.get('structure',{}).get('instance')
    out=dict(instance=ident,valid=False,projected=False,spaces=0,objects=0,states=0,
             views=0,withoutCamera=[],site=False,library=False)
    if not ident:return out
    local={}
    try:
        from registration import register
        if not site['modelMatchesAudit']:return out
        local=dict(id=key,layout=layout)
        register(folder,local,read(folder/'_internal/geometry_check.json'),WEB,lambda src,_dest:signature(src))
    except (OSError,ValueError,KeyError,TypeError) as err:
        out['error']=str(err)
        return out
    graph=local['spaces']
    site['details']=detail_status(folder,graph,online)
    covered=set()
    for node,info in graph['nodes'].items():
        if not info['cameras']:continue
        while node:
            covered.add(node)
            node=graph['nodes'][node]['parent']
    out.update(valid=True,spaces=len(graph['nodes'])-2,objects=graph['nodes'][key]['objects'],
               states=len(graph['variants']),views=len(local['stateImages']),
               withoutCamera=[node for node in graph['nodes'] if node not in covered])
    index=local['spaceIndex']
    out['projected']=(all(local[k]==online.get(k) for k in ('assembly','spaceIndex','stateImages'))
                      and signature(WEB/index['file'])==index['sha256']
                      and all(signature(WEB/img['file'])==img['sha256'] for img in local['stateImages']))
    files={key+'.blend':site['model'],f'instances/{ident}/{ident}.blend':local['assembly']['sha256'],
           f'instances/{ident}/{ident}_spaces.json':index['sha256']}
    package=signature(folder/(key+'.zip'))
    worker=signature(BASE/'scout/assemble.py')
    for scope,hash_ in [('site',package),('library',library)]:
        proof=read(folder/f'_internal/portable_{scope}.json',{})
        out[scope]=bool(hash_ and proof.get('archive')==hash_ and proof.get('files')==files
                        and proof.get('worker')==worker and proof.get('site')==key and proof.get('scope')==scope)
    proof=read(folder/'instances'/ident/'_internal/reuse_check.json',{})
    binding=dict(files=files,archive=package,worker=signature(BASE/'scout/check_reuse.py'))
    focus=proof.get('focus')
    space=graph['nodes'].get(focus,{})
    if (package and binding['worker'] and proof.get('binding')==binding and
        proof.get('site')==key and proof.get('instance')==ident and proof.get('instances')==2 and
        proof.get('spaces')==out['spaces'] and proof.get('objects')==out['objects'] and
        space and proof.get('title')==space['title'] and proof.get('linked')==space['objects'] and
        proof.get('local_meshes')==0 and proof.get('shared_mesh_objects',0)>0 and
        len(proof.get('states',[]))==2 and proof['states'][0]=='normal' and
        all(state in space['states'] for state in proof['states'])):
        out['reuse']=dict(title=space['title'],states=[space['states'][k]['title'] for k in proof['states']],
                          shared=proof['shared_mesh_objects'],extra=proof['delta_mesh_objects'],
                          local=proof['local_meshes'],when=proof['when'])
    out['archive']=package
    out['publishedPackage']=bool(package and online.get('archive',{}).get('sha256')==package)
    return out


def assembly_report(active,rows):
    audited=[s['assembly'] for s in active if s.get('assembly',{}).get('valid')]
    rows.extend(['','## 空间总装与迁移检查','',
        f"按当前实例核对 {len(audited)} 份分层总装，涉及 {sum(r['spaces'] for r in audited)} 个子空间、{sum(r['objects'] for r in audited):,} 个基础物件。各层采用相对链接共用基础工程。",
        f"已核对 {sum(r['states'] for r in audited)} 个变化状态、{sum(r['views'] for r in audited)} 张状态实渲。无机位统计指本层连同下级均没有专属设计机位。",'',
        '重开测试将压缩包中的基础模型、总装和空间登记单独放到新位置，使用 Blender 检查相对链接、集合归属和场景。单场包和整库包分别记录。','',
        '| 实例 | 子空间 | 无机位 | 物件 | 新增状态 | 与在架登记一致 | 单场重开 | 整库重开 |',
        '|---|---:|---:|---:|---:|---|---|---|'])
    for s in active:
        item=s.get('assembly',{})
        if not item.get('valid'):
            rows.append(f"| {s['id']} | 待核 | — | — | — | 待核 | 待核 | 待核 |")
            continue
        flags=['是' if item[k] else '待核' for k in ('projected','site','library')]
        rows.append(f"| {item['instance']} {s['name']} | {item['spaces']} | {len(item['withoutCamera'])} | {item['objects']:,} | {item['states']} | "+' | '.join(flags)+' |')
    tested=[s for s in active if s.get('assembly',{}).get('reuse')]
    rows.extend(['','## 跨工程复用','',
        f'已在 {len(tested)} / {len(active)} 个场地完成复用实测。先从单场包链接总装，逐层核对集合、父子关系和物件归属，再从每处选一个子空间放进空白工程。',
        '同一子空间放置两次，第二处平移并绕竖轴转动 90°。更换目录重开工程后，核对引用、实际位置及网格。数值按两处共用的网格物件、第二处独有的增量网格物件、本地新增网格分别统计。','',
        '| 场地 | 复用空间 | 第一次放置 | 第二次放置 | 共用 | 增量 | 本地新增 |',
        '|---|---|---|---|---:|---:|---:|'])
    for s in active:
        sample=s.get('assembly',{}).get('reuse')
        if not sample:
            rows.append(f"| {s['name']} | 待核 | — | — | — | — | — |")
            continue
        first,second=sample['states']
        rows.append(f"| {s['name']} | {sample['title']} | {first} | {second} | {sample['shared']:,} | {sample['extra']:,} | {sample['local']} |")
    if any(s['id']=='ENV026' and s['assembly']['reuse']['title']=='临庭静养舍' and
           s['assembly']['reuse']['states']==['正常','改造后起火'] for s in tested):
        rows.extend(['','临庭静养舍第二处沿用诊所改造，再叠加起火的静态美术变化。只链接静养舍和下属静室的增量，药草庭东廊的晾草架留在原处。'])


def checkpoint():
    catalog=read(WEB/'catalog.json',{})
    published={v['id']:dict(name=v['name'],version=v['version'],evidence=v.get('evidence'),
                        views=len(v['views']),rooms=len(v['layout']['structure']['rooms']))
               for v in catalog['items']}
    keys=set(p.parent.parent.name for p in (ROOT/'background').glob('ENV*/_internal/selection.json'))
    keys.update(f'ENV{n:03d}' for n in range(21,27))
    sites=[at_site(k) for k in sorted(keys)]
    entries={s['id']:s for s in catalog['items']}
    bundle=catalog.get('handbook',{}).get('bundle',{})
    digest=signature(WEB/'public-assets.zip') if bundle else None
    library=digest if digest and bundle['sha256']==digest else None
    for site in sites:
        if not site['plateCount']:continue
        current=entries.get(site['id'],{})
        item=current.get('blender',{})
        assembly=site['assembly']=assembly_status(site,current,library)
        site['publishedMatches']=bool(current and current.get('evidence') and site['matchesSelection']
              and site['evidence']==current.get('evidence') and site['model']==item.get('sha256')
              and site['draftVersion']==current.get('version')
              and assembly['projected'] and assembly.get('publishedPackage')
              and site['modelMatchesAudit'] and site['previewColor'] and site['lightingMatches'] and site['sectionsMatch']
              and item.get('preview',{}).get('sha256')==signature(ROOT/'background'/site['id']/(site['id']+'.glb')))
    screens={}
    review=read(RESEARCH/'review.json',{})
    reviewed=review.get('pages',{})
    sources={d['id']:d['sha256'] for d in read(RESEARCH/'sources.json',[])}
    research=read(RESEARCH/'frames.json',[])
    union={r['path'] for r in research}
    original=set(union)
    absent=[]
    for p in sorted((RESEARCH/'shot_index').glob('F*D*.json')):
        a=read(p)
        screens[p.stem]={k:a[k] for k in ('frames','candidate_segments','first_ms','last_ms')}
        scope=screens[p.stem]
        checked=[]
        for idx in review.get('spotChecks',{}).get(p.stem,[]):
            if not 0<=idx<len(a['samples']):
                raise ValueError(f'Unknown sample {p.stem} {idx}')
            ms=a['samples'][idx][1]
            ref=RESEARCH/'stills'/p.stem/f'{ms:08d}.png'
            r=read(ref.with_suffix('.json'),{})
            if (r.get('source_sha256')!=sources[p.stem] or not ref.is_file() or
                    r.get('path')!=ref.relative_to(RESEARCH).as_posix() or r.get('sha256')!=signature(ref)):
                absent.append(dict(disc=p.stem,sample=idx,ms=ms))
                continue
            checked.append([idx,ms,r['pts_ms']])
            union.add(r['path'])
        scope['supplementary_samples']=checked
        scope['samples']=len(a['samples'])
        scope['sheet_count']=(scope['samples']+79)//80
        seen={i for start,end in reviewed.get(p.stem,[]) for i in range(start,end+1)}
        if not seen<=set(range(scope['sheet_count'])):raise ValueError(f'Unknown sheet in {p.stem}')
        scope['reviewed_sheets']=sorted(seen)
        scope['remaining_sheets']=sorted(set(range(scope['sheet_count']))-seen)
    steps={}
    for p in sorted((BASE/'batches').glob('*.json')):
        keys=[f"{s['id']}_{s['angle']}_v{s['version']}" for s in read(p)]
        steps[p.stem]=[k for k in keys if not (WEB/(k+'.png')).exists()]
    result=dict(when=datetime.now().astimezone().isoformat(timespec='seconds'),published=published,
                readme=signature(ROOT/'README.md'),catalog=signature(WEB/'catalog.json'),
                navigation=navigation(catalog),researchFrames=len(research),extraResearchFrames=len(union-original),
                uniqueResearchFrames=len(union),missingSupplement=absent,shotIndex=screens,
                sites=sites,remainingBatchOutputs=steps,neverResubmit=['ENV007_overwest_v1','ENV017_door_v1'])
    dest=BASE/'checkpoint.json'
    temp=dest.with_suffix('.json.tmp')
    temp.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    temp.replace(dest)
    # The reader's file api is rooted at ai_videos. Present only the two hand-off files.
    for src in (dest,BASE/'CHECKPOINT.md'):
        projected=WEB/src.name
        tmp=projected.with_suffix(projected.suffix+'.tmp')
        tmp.write_bytes(src.read_bytes())
        tmp.replace(projected)
    # A permanent production record. Do not expose a second library manual.
    rows=['# 公共资产库 · 工程快照','',
        '本机时间　'+result['when'],'',
        f"在架共 {len(published)} 处，其中旗舰建筑群 {sum(k>='ENV021' for k in published)} 处。独立审查状态见图册。",'',
        '在架以图册的当前目录为准。工程、几何、机位实渲与揭顶图按本机文件指纹核对，独立验收另计。','',
        '| 实例 | 在架版本 | 在架图 | 到件含备选 | 空间数 | 建模 | 几何匹配 | 实渲匹配 | 1080p / 机位 | 剖视匹配 |',
        '|---|---|---|---|---|---|---|---|---|---|']
    names={f'ENV{n:03d}':name for n,name in enumerate(
       ['双瀑栖谷','金叶栖庭','悬渊石城','金穗丘城','涧门角堡','七环白城'],21)}
    for site in sites:
        k=site['id']
        current=published.get(k,{})
        if not current and k not in names and k!='ENV017':continue
        name=current.get('name') or site['name'] or names.get(k,'杉影药庭')
        flags=['是' if site[a] else '待核' for a in ('model','modelMatchesAudit','lightingMatches','sectionsMatch')]
        flags.insert(3,f"{site['fullHdCount']} / {site['cameraCount']}")
        rows.append('| '+' | '.join([k+' '+name,str(current.get('version','制作中')),str(current.get('views','—')),
                   str(len(site['inputs'])),str(current.get('rooms') or site['spaces'] or '—'),*flags])+' |')
    active=[site for site in sites if site['id'] in published or site['id'] in names]
    colored=sum(bool(s['previewColor']) for s in active)
    rows.extend(['','## 模型复验','',
        f"本机已按当前模型核对 {sum(s['fullHdCount'] for s in active)} / {sum(s['cameraCount'] for s in active)} 个高清机位、{sum(s['finishedPlates'] for s in active)} / {sum(s['plateCount'] for s in active)} 张揭顶及室内附图。未完工的场地以当前模型机位数计。",'',
        f"网页模型中有 {colored} / {len(active)} 处通过静态遮蔽数据和模型指纹核对。网页勘景用明暗区分檐下、室内和台阶。镜头照明请看同机位 Blender 实渲。",'',
        '下表只列出场地工程、布局与勘景模型均匹配的实测记录。主路采样只覆盖已标出的走位线。','',
        '| 场地 | 主路长度 | 采样点 | 测试宽 × 高 | 网页面数（三角面） | 遮蔽数据 |',
        '|---|---:|---:|---|---:|---|'])
    for s in active:
        path=s['pathCheck']
        if not path:continue
        tone=s['previewColor']
        faces=f"{tone['triangles']:,}" if tone else '—'
        rows.