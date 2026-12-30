"""Publish only the selected catalog, never source footage or research stills."""
from __future__ import annotations

from hashlib import file_digest
import json
from pathlib import Path
from io import BytesIO
from subprocess import PIPE, run
import re
import shutil
import sys
from typing import Any
from PIL import Image
from bundle import archive,library
from edition import candidate
from plan import drawing,preview as plan_preview
from book import verified_dependencies
from reviews import assess
from registration import register

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
WEB = ROOT.parent / 'ai_videos' / '_shared' / '_internal' / 'public_assets'
STUDY = BASE / 'research' / 'lotr'
CAMERAS = {'front':'正向','reverse':'反向','side':'侧向','wide':'广角','overhead':'俯视'}
READ_ONLY = '--check' in sys.argv


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path: Path) -> str:
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def write(path: Path, data: object, *, compact: bool=False) -> None:
    body = json.dumps(data, ensure_ascii=False, indent=None if compact else 2)+'\n'
    write_bytes(path,body.encode('utf-8'))


def write_bytes(path: Path, content: bytes) -> None:
    if path.is_file() and path.read_bytes()==content:
        return
    if READ_ONLY:
        raise ValueError(f'Stale index: {path}')
    path.parent.mkdir(parents=True,exist_ok=True)
    temp = path.with_suffix(path.suffix+'.tmp')
    temp.write_bytes(content)
    temp.replace(path)


def viewer_path(web: Path, key: str, digest: str) -> Path:
    # Large GLBs can stay open during live scouting. A new revision must not truncate an active stream.
    normal=web/(key+'.glb')
    revision=web/(key+'_'+digest[:16]+'.glb')
    if revision.exists() or (normal.is_file() and sha(normal)!=digest):
        return revision
    return normal


def deliver(src: Path, dest: Path) -> str:
    digest = sha(src)
    if dest.is_file() and sha(dest)==digest:
        return digest
    if READ_ONLY:
        raise ValueError(f'Missing or changed file: {dest}')
    dest.parent.mkdir(parents=True, exist_ok=True)
    temp = dest.with_suffix(dest.suffix+'.tmp')
    shutil.copyfile(src,temp)
    if sha(temp)!=digest:
        raise ValueError(f'Copy failed: {src}')
    temp.replace(dest)
    return digest


def renders(folder, site, audit, lighting, web):
    """Keep measured Cycles stills distinctly labeled and bound to the .blend in the package."""
    from scout.plates import recipe
    sub = folder / '_internal'
    plates = read(sub / 'plates' / 'check.json')
    recipe_for_site = recipe(site)
    if (plates['blend'] != audit['blend_sha256'] or plates['layout'] != audit['layout_sha256']
            or plates['cameras'] != recipe_for_site or
            [v['key'] for v in plates['views']] != list(recipe_for_site)):
        raise ValueError(f'{site}: out-of-date architectural views')
    selected = []
    for kind, items in [('plates', plates['views']), ('lighting', lighting['views'])]:
        for v in items:
            angle = v['key'] if kind == 'plates' else v['id']
            if not re.fullmatch(r'[a-z0-9_]+', angle) or v['file'] != angle+'.jpg':
                raise ValueError(f'{site}: invalid rendering name')
            src = sub / kind / v['file']
            if sha(src) != v['sha256'] or v['levels'][2]-v['levels'][0] < .095:
                raise ValueError(f'{site}: mismatched or blank study render')
            with Image.open(src) as picture:
                size = picture.size
                camera_resolution = (1920,1080)
                if picture.format != 'JPEG' or size != ((1800,1200) if kind=='plates' else camera_resolution):
                    raise ValueError(f'{site}: unexpected image type or resolution {size}')
                picture.verify()
            name = f'{site}_{kind}_{angle}.jpg'
            dest = folder/'renders'/name
            deliver(src, dest)
            selected.append(dict(key=angle, kind=kind, title=recipe_for_site[angle][0] if kind=='plates' else '',
                                 file=name, sha256=deliver(dest,web/name)))
    return selected


def receipts() -> dict[str,dict]:
    body = (WEB.parent/'request_log.md').read_text(encoding='utf-8')
    events = {}
    outputs = {}
    for raw in re.findall(r'\x60{3}json\n(.*?)\n\x60{3}',body,re.S):
        if 'public_assets' not in raw:
            continue
        event = json.loads(raw)
        if event.get('provider')!='codex_imagegen' or Path(event['target']).parent != WEB:
            continue
        identity = event['request_id']
        if event['event']=='request':
            events[identity] = event
        if event['event']=='result' and event['response'].get('localArtifact'):
            req = events[identity]
            if req['request_fingerprint']!=event['request_fingerprint']:
                raise ValueError(f'Receipt conflict: {identity}')
            artifact=event['response']['localArtifact']
            if Path(artifact['path']) != Path(req['target']):
                raise ValueError(f'Target conflict: {identity}')
            outputs[Path(artifact['path']).name] = dict(
                requestId=identity,sha256=artifact['sha256'],expected=req['request']['prompt'],
                references=req['request']['references'])
    return outputs


def keep_site_sources(folder:Path,jobs:dict,web:Path):
    """Store the received originals and their exact instructions with their owning place."""
    key=folder.name
    chosen=read(folder/'_internal'/'selection.json')['views']
    filenames={f'{key}_{key_view}_v{row[0]}.png' for key_view,row in chosen.items()}
    rows=[]
    for name,receipt in sorted(jobs.items()):
        if not name.startswith(key+'_'):continue
        if not re.fullmatch(r'ENV[0-9]+_[a-z0-9]+_v[1-9][0-9]*\.png',name):raise ValueError(name)
        sub=folder/'views' if name in filenames else folder/'_internal'/'alternates'
        original=sub/name
        server=web/name
        if not server.is_file() and original.is_file() and sha(original)==receipt['sha256']:
            deliver(original,server)
        if sha(server)!=receipt['sha256'] or (original.exists() and sha(original)!=receipt['sha256']):
            raise ValueError(f'Conflicting original for {name}')
        stem=Path(name).with_suffix('.txt')
        prompt=folder/'_internal'/'prompts'/stem
        request=BASE/'prompts'/stem
        if not request.is_file():request=prompt
        if (request.read_text(encoding='utf8').strip()!=receipt['expected'].strip()
                or (prompt.exists() and sha(prompt)!=sha(request))):
            raise ValueError(f'Conflicting prompt for {name}')
        digest=deliver(server,original)
        prompt_sha=deliver(request,prompt)
        rows.append(dict(file=original.relative_to(folder).as_posix(),sha256=digest,
                         request=receipt['requestId'],prompt=prompt.relative_to(folder).as_posix(),
                         prompt_sha256=prompt_sha,selected=name in filenames))
    if sum(row['selected'] for row in rows)!=len(filenames):
        raise ValueError(f'Missing selected reference for {key}')
    write(folder/'_internal'/'image_sources.json',rows)


def project(folder: Path, receipts_by_name: dict[str,dict], discs: dict[str,dict], sources:dict, web:Path|None=None) -> dict:
    web=web or WEB
    design = read(folder/'_internal'/'design.json')
    key=design['id']
    if not re.fullmatch(r'ENV\d{3,}',key) or key!=folder.name:
        raise ValueError(key)
    item={**design,'views':[],'refs':[]}
    for disc,t,note in design['refs']:
        d=discs[disc]
        proof=STUDY/'stills'/disc/f'{round(t*1000):08d}.json'
        if not proof.is_file():
            raise ValueError(f'{key} missing source: {proof}')
        rec=read(proof)
        if (rec['source_sha256']!=d['sha256'] or rec['target_s']!=t or rec['source']!=disc or
                sha(STUDY/rec['path'])!=rec['sha256'] or abs(rec['pts_ms']/1000-t)>.16):
            raise ValueError(f'Invalid evidence {proof}')
        item['refs'].append(dict(disc=disc,ms=rec['pts_ms'],note=note))
    keep_site_sources(folder,receipts_by_name,web)
    selection = read(folder/'_internal'/'selection.json')
    item['version']=selection['version']
    item['limits']=selection['limits']
    layout_path=folder/'_internal'/'layout.json'
    layout=read(layout_path) if layout_path.exists() else None
    names={**CAMERAS}
    if layout:
        names.update({c['id']:c['label'] for c in layout['cameras']})
    if set(selection['views'])-names.keys():
        raise ValueError(f'{key} selected an unregistered camera')
    for k,title in names.items():
        if k not in selection['views']:
            continue
        version,note=selection['views'][k]
        name=f'{key}_{k}_v{version}.png'
        receipt=receipts_by_name[name]
        prompt=(folder/'_internal'/'prompts'/Path(name).with_suffix('.txt')).read_text(encoding='utf-8')
        refs=[r['sha256'] for r in receipt['references']]
        chosen={v['sha256']:v['file'] for v in item['views']}
        if (receipt['expected'].strip()!=prompt.strip() or not note.strip() or
                (bool(refs) if k=='front' else not refs or refs[0]!=item['views'][0]['sha256']) or
                (k in CAMERAS and len(refs)>1) or set(refs)-chosen.keys()):
            raise ValueError(f'Input drift: {name}')
        stored = folder/'views'/name
        hosted = web/name
        if not hosted.exists() and stored.exists() and sha(stored)==receipt['sha256']:
            deliver(stored,hosted)
        if sha(hosted)!=receipt['sha256'] or (stored.exists() and sha(stored)!=receipt['sha256']):
            raise ValueError(f'Original changed: {name}')
        with Image.open(hosted) as im:
            w,h=im.size
            if im.format!='PNG' or w<1280 or h<720 or abs(w/h-16/9)>.035:
                raise ValueError(f'Image dimensions: {name} {w}x{h}')
            im.verify()
        digest=deliver(hosted,stored)
        item['views'].append(dict(key=k,title=title,file=name,width=w,height=h,
                                  sha256=digest,request=receipt['requestId'],note=note,
                                  inputs=[chosen[r] for r in refs]))
        if k=='front':
            item['prompt']=prompt.strip()
    if not item['views']:
        raise ValueError(f'No selected views: {key}')
    item['stage']='study'
    checked=None
    if layout is not None:
        audit = read(folder/'_internal'/'geometry_check.json')
        model = folder/f"{key}.blend"
        preview = folder/f"{key}.glb"
        if (audit['layout_sha256']!=sha(layout_path) or audit['blend_sha256']!=sha(model)
                or audit['design_sha256']!=sha(folder/'_internal'/'design.json')
                or audit['preview']['sha256']!=sha(preview) or audit['errors']
                or [c['id'] for c in layout['cameras']][:5]!=list(CAMERAS)
                or [c['id'] for c in audit['cameras']]!=list(names)
                or layout['id']!=key or not layout['ports'] or not layout['anchors']):
            raise ValueError(f'{key}: stale layout checks')
        item['layout']=layout
        # Preserve Blender's serialized bytes, including float precision, CRLF and final newline.
        coordinates=web/(key+'_layout.json')
        item['coordinates']=dict(file=coordinates.name,bytes=layout_path.stat().st_size,
                                 sha256=deliver(layout_path,coordinates))
        item['blender']=dict(file=model.name,sha256=deliver(model,web/model.name),objects=audit['objects'],
            preview=dict(file=preview.name,sha256=deliver(preview,viewer_path(web,key,audit['preview']['sha256'])),
                         bytes=preview.stat().st_size),
            access=audit['path'],visibility=audit['visibility'],cameras=audit['cameras'])
        if spec:=layout.get('structure'):
            tests=audit['structure']
            lamps=folder/'_internal'/'lighting'/'check.json'
            checked=sha(lamps)
            lighting=read(lamps)
            if (tests['connected']!=len(spec['rooms']) or tests['connected']<2 or not tests['openings']
                    or not tests['turns'] or not audit['preview'].get('cut_materials')
                    or not layout['mask'] or set(selection['views'])!=set(names)
                    or len(set(names))!=len(layout['cameras']) or len(names)<5
                    or not all(len([v for r in spec['rooms'] if r['kind']==kind for v in r['views']])>=2
                               for kind in ('indoor','outdoor'))):
                raise ValueError(f'{key}: incomplete spatial model or missing angle')
            if (lighting['blend_sha256']!=audit['blend_sha256'] or
                    sorted(c['id'] for c in lighting['views'])!=sorted(names) or any(
                        c['file']!=c['id']+'.jpg' or sha(lamps.parent/c['file'])!=c['sha256']
                        or c['levels'][2]-c['levels'][0]<.095 for c in lighting['views'])):
                raise ValueError(f'{key}: stale or blank camera proofs')
            item['renders']=renders(folder,key,audit,lighting,web)
            item['stage']='building'
            item['blender']['checks']=tests
            item['blender']['materials']=audit['materials']
            plan=folder/(key+'.svg')
            write_bytes(plan,drawing(item))
            # The reader serves text only. No SVG is evaluated as inline HTML.
            vector=web/(key+'_drawing.txt')
            item['plan']=dict(file=plan.name,sha256=sha(plan),preview=plan_preview(plan,web,sha,READ_ONLY),
                              vector=dict(file=vector.name,bytes=plan.stat().st_size,sha256=deliver(plan,vector)))
            register(folder,item,audit,web,deliver)
            item['evidence']=verified_dependencies(item,audit,sha(folder/'_internal'/'selection.json'),checked)
            if status:=assess(item):
                item['assessment']=status
                item['reviewLabel']=status['label']
            item['archive']=archive(folder,item,folder,sha,READ_ONLY,sources,write_bytes)
            for src in (item['archive'],item['archive']['manifest']):
                if deliver(folder/src['file'],web/src['file'])!=src['sha256']:
                    raise ValueError('Package integrity failure: '+src['file'])
    write(folder/'_internal'/'package.json',dict(
        id=key,version=item['version'],design=sha(folder/'_internal'/'design.json'),
        selection=sha(folder/'_internal'/'selection.json'),views=item['views'],
        blender=item.get('blender'),layout=sha(layout_path) if layout_path.exists() else None,
        stage=item['stage'],plan=item.get('plan'),evidence=item.get('evidence'),scope='cross_drama',archive=item.get('archive'),
        assembly=item.get('assembly'),spaceIndex=item.get('spaceIndex'),stateImages=item.get('stateImages'),
        lighting=checked,renders=item.get('renders'),assessment=item.get('assessment'),review='not_released'))
    return item


def thumbnail(source:Path,web:Path|None=None) -> dict:
    """Reuse only exact, checked results of this thumbnail recipe for an identical input."""
    web=web or WEB
    path=web/(source.stem+'_thumb.jpg')
    key=sha(source)
    cache=ROOT.parent/'.cache/public_assets/thumbnails/ffmpeg-672-lanczos-q3'
    picture=cache/(key+'.jpg')
    receipt=cache/(key+'.json')
    if picture.is_file() and receipt.is_file() and read(receipt)==dict(source=key,image=sha(picture)):
        encoded=picture.read_bytes()
    else:
        encoded=run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','1',
        '-i',str(source),'-map_metadata','-1','-filter_threads','1','-vf','scale=672:-2:flags=lanczos',
        '-frames:v','1','-threads','1','-pix_fmt','yuvj420p','-q:v','3','-c:v','mjpeg',
        '-f','image2pipe','pipe:1'],stdout=PIPE,timeout=90,check=True).stdout
    with Image.open(BytesIO(encoded)) as frame:
        if frame.format!='JPEG' or frame.width!=672 or abs(frame.width/frame.height-16/9)>.035:
            raise ValueError(f'Invalid thumbnail: {source}')
        frame.verify()
    write_bytes(path,encoded)
    if not READ_ONLY:
        write_bytes(picture,encoded)
        write(receipt,dict(source=key,image=sha(picture)))
    return dict(file=path.name,bytes=len(encoded),sha256=sha(path))


def compile_edition(web:Path) -> None:
    data=read(BASE/'registry.json')
    discs={d['id']:d for d in read(STUDY/'sources.json')}
    sources=read(BASE/'sources.json')
    jobs=receipts()
    items=[]
    for p in sorted((ROOT/'background').glob('ENV*/_internal/selection.json')):
        items.append(project(p.parent.parent,jobs,discs,sources,web))
        print('site',p.parent.parent.name,'checked' if READ_ONLY else 'ready',flush=True)
    images=[v['sha256'] for a in items for v in a['views']]
    if len(set(images))!=len(images) or not items:
        raise ValueError('Missing designs or duplicate image')
    selected={k:sources[k] for k in sorted({s for a in items for s in a['sources']})}
    sets=[a for a in items if a['stage']=='building']
    sets.sort(key=lambda a:(a['category']!='旗舰建筑群',a['id']))
    studies=[a for a in items if a['stage']=='study']
    if '--complete' in sys.argv:
        ids={p.parent.parent.name for p in (ROOT/'background').glob('ENV*/_internal/design.json')}
        if (not sets or not {a['id'] for a in items}==ids or
                {r['disc'] for a in items for r in a['refs']}!=set(discs)):
            raise ValueError('Missing completed buildings, records or film disc coverage')
    print("book",len(sets),"sites",flush=True)
    guide=library(ROOT,sets,web,sha,READ_ONLY,selected,write_bytes)
    for site in items:
        print('thumbnails',site['id'],flush=True)
        # The per-instance registries are served as individually hashed JSON files.
        site.pop('spaces',None)
        # The archive and its relative links use the stable local filename. Only the live URL is versioned.
        if 'blender' in site:
            preview=site['blender']['preview']
            preview['file']=viewer_path(web,site['id'],preview['sha256']).name
        for view in site['views']:
            folder=ROOT/'background'/site['id']
            local=folder/'_internal'/'thumbnails'
            thumb=thumbnail(folder/'views'/view['file'],local)
            if deliver(local/thumb['file'],web/thumb['file'])!=thumb['sha256']:
                raise ValueError('Displayed thumbnail changed '+thumb['file'])
            view['thumbnail']=thumb
    catalog=dict(**data,items=sets,studies=studies,sources=selected,handbook=guide)
    if len(json.dumps(catalog,ensure_ascii=False).encode('utf8'))>=1_000_000:
        raise ValueError('Split index into volumes before publication')
    write(web/'catalog.json',catalog,compact=True)
    print('validated' if READ_ONLY else 'prepared',len(sets),'buildings,',len(studies),'studies,',len(images),'originals,',
          sum('layout' in a for a in items),'models,',sum(len(a['refs']) for a in items),'source references')


def main() -> None:
    if READ_ONLY:
        compile_edition(WEB)
    else:
        with candidate(WEB,ROOT.parent/'.cache/public_assets/editions') as web:
            compile_edition(web)


if __name__=='__main__':
    main()
