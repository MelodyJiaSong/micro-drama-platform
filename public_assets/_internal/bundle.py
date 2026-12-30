"""便携工程包包含所选设计图、实渲、工程、提示词和读图说明。独立验收见图册。"""
from __future__ import annotations

from hashlib import file_digest, sha256
from shutil import copyfileobj
import json
from pathlib import Path
from zipfile import BadZipFile,ZipFile,ZipInfo,ZIP_STORED


from book import chapter,handbook,verify_links


def payloads(folder,item,sources):
    key=item['id']
    yield 'README.md',chapter(item,sources,local=True).encode('utf8')
    yield key+'.svg',folder/(key+'.svg')
    yield key+'.blend',folder/(key+'.blend')
    yield key+'.glb',folder/(key+'.glb')
    instance=item['layout']['structure']['instance']
    prefix='instances/'+instance+'/'
    directory=folder/'instances'/instance
    for name in (item['assembly']['file'],instance+'_spaces.json'):
        yield prefix+name,directory/name
    for image in item['stateImages']:
        yield prefix+'states/'+image['file'],directory/'states'/image['file']
    yield key+'_layout.json',folder/'_internal'/'layout.json'
    for r in item['renders']:
        yield 'renders/'+r['file'],folder/'renders'/r['file']
    for v in item['views']:
        yield 'views/'+v['file'],folder/'views'/v['file']
        prompt=Path(v['file']).with_suffix('.txt')
        yield 'prompts/'+prompt.name,folder/'_internal'/'prompts'/prompt
    inputs={v['title']:dict(file=v['file'],sha256=v['sha256'],references=v['inputs']) for v in item['views']}
    yield 'prompts/inputs.json',(json.dumps(inputs,ensure_ascii=False,indent=2)+'\n').encode('utf8')


def archive(folder,item,web,sha,check,sources,write_bytes):
    key=item['id']
    entries=dict(payloads(folder,item,sources))
    verify_links(entries['README.md'],entries)
    meta=folder/'_internal'/'package.json'
    known=(json.loads(meta.read_text(encoding='utf8')).get('archive') or {}) if meta.is_file() else {}
    return package(web/(key+'.zip'),key+'/',entries,known,sha,check,write_bytes)


def library(root,items,web,sha,check,sources,write_bytes):
    # The unpacked relative paths match both the master Markdown and the local workspace.
    body=handbook(items,sources)
    headings=[line[3:] for line in body.decode('utf8').splitlines() if line.startswith('## ')]
    slugs={title.lower().replace(' ','-') for title in headings}
    if (len(slugs)!=len(headings) or any(not title.strip() or title!=title.strip() or
            any(c in title for c in '/\\#?"[]*\t`') for title in headings)):
        raise ValueError('请给图册的二级章节使用唯一的纯文本标题，以便逐项在左栏定位。')
    entries={'README.md':body}
    for item in items:
        key=item['id']
        folder=root/'background'/key
        for name,src in payloads(folder,item,sources):
            if name!='README.md':
                entries['background/'+key+'/'+name]=src
    verify_links(body,entries)
    write_bytes(root/'README.md',body)
    web_file=web/'README.md'
    write_bytes(web_file,body)
    meta=web/'catalog.json'
    known=(json.loads(meta.read_text(encoding='utf8')).get('handbook') or {}).get('bundle',{}) if meta.is_file() else {}
    bundle=package(web/'public-assets.zip','public_assets/',entries,known,sha,check,write_bytes)
    return dict(file=web_file.name,sha256=sha(web_file),bytes=len(body),bundle=bundle,headings=headings)


def package(output,prefix,entries,known,sha,check,write_bytes):
    digest=lambda src: sha(src) if isinstance(src,Path) else sha256(src).hexdigest()
    sums=''.join(f'{digest(src)}  {name}\n' for name,src in entries.items()).encode('utf8')
    def valid(path,full):
        if not path.is_file():return False
        try:
            with ZipFile(path) as z:
                if z.namelist()!=[prefix+n for n in [*entries,'SHA256SUMS.txt']]:return False
                if z.read(prefix+'SHA256SUMS.txt')!=sums:return False
                if full:
                    for name,src in entries.items():
                        with z.open(prefix+name) as entry:
                            if file_digest(entry,'sha256').hexdigest()!=digest(src):return False
            return True
        except (BadZipFile,ValueError,OSError,KeyError,RuntimeError,EOFError):
            return False
    existing=output.exists() and known.get('sha256')==sha(output)
    if not existing or not valid(output,check):
        if check:raise ValueError(f'Missing or stale archive {output}')
        tmp=output.with_suffix('.zip.tmp')
        with ZipFile(tmp,'w',ZIP_STORED) as z:
            for name,src in [*entries.items(),('SHA256SUMS.txt',sums)]:
                info=ZipInfo(prefix+name,(1980,1,1,0,0,0))
                info.external_attr=0o100644<<16
                if isinstance(src,Path):
                    # Large editable models share the workstation with Cycles. Bound memory per copy.
                    info.file_size=src.stat().st_size
                    with src.open('rb') as source,z.open(info,'w') as entry:
                        copyfileobj(source,entry,1024*1024)
                else:
                    z.writestr(info,src)
        if not valid(tmp,True):raise ValueError(f'Archive failed integrity check {tmp}')
        tmp.replace(output)
    manifest=output.with_name(output.stem+'_SHA256SUMS.txt')
    write_bytes(manifest,sums)
    return dict(file=output.name,bytes=output.stat().st_size,sha256=sha(output),
                manifest=dict(file=manifest.name,bytes=len(sums),sha256=sha(manifest)))
