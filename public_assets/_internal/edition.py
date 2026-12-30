"""对同一卷上的本地管理站准备一份完整目录。生成、验包失败时不替换在架文件。"""
from __future__ import annotations

from contextlib import contextmanager
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp
import json
import os
import re
import time
from shutil import copyfile


def generated(name):
    return bool(name in {'catalog.json','README.md','public-assets.zip','public-assets_SHA256SUMS.txt'} or
                re.fullmatch(r'ENV\d{3,}(?:_[A-Za-z0-9_]+)?\.(?:glb|blend|zip|jpg|png|json|txt)',name))


def fingerprint(path):
    if not path.is_file():return None
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def stamp(path):
    if path.is_symlink():
        raise ValueError(f'Unexpected link in publication folder: {path}')
    if not path.exists():return None
    info=path.stat()
    return (info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns)


def install(source,destination,previous):
    """Adopt a checked file atomically. Windows scanners can briefly deny rename or replacement."""
    for attempt in range(12):
        if stamp(destination)!=previous:
            raise ValueError(f'Concurrent edit: {destination.name}')
        try:
            source.replace(destination)
            return
        except PermissionError as exc:
            if getattr(exc,'winerror',None) not in (5,32,33) or attempt==11:
                raise
            if attempt in (0,5):
                print('waiting for file lock',destination.name,attempt+1,flush=True)
            time.sleep(min(2,0.1*2**attempt))


def finalise(staging,web,before,cache):
    catalog=staging/'catalog.json'
    contents=json.loads(catalog.read_bytes())
    if not contents.get('items') or not contents.get('handbook'):
        raise ValueError('Incomplete public edition')
    # Commit the catalog last. The old book and media remain available throughout rendering and packaging.
    changed=[]
    for candidate in staging.iterdir():
        name=candidate.name
        if not generated(name) or candidate.is_symlink() or not candidate.is_file():
            raise ValueError('Unexpected publication entry: '+name)
        dest=web/name
        if before.get(name)!=stamp(dest):
            raise ValueError(f'Publication changed while preparing {dest}')
        if not dest.exists() or fingerprint(candidate)!=fingerprint(dest):
            if dest.exists() and re.fullmatch(r'ENV\d+_[a-z]+_v\d+\.png',name):
                raise ValueError(f'Never replace an original: {name}')
            changed.append(name)
    if any(stamp(web/name)!=version for name,version in before.items()):
        raise ValueError('Publication changed while comparing files')
    if not changed:return 0
    changed.sort(key=lambda n:(n=='catalog.json',n=='README.md',n))
    # Keep only previous bytes of changed files. A failed or interrupted swap is recoverable locally.
    old=fingerprint(web/'catalog.json')
    new=fingerprint(catalog)
    prior=cache/('before-'+(old or 'empty'))
    prior.mkdir(exist_ok=True)
    if prior.resolve().parent!=cache:raise ValueError('Unexpected backup directory')
    for name in changed:
        dest=web/name
        if not dest.exists():continue
        backup=prior/(name+'.previous')
        if backup.is_symlink():raise ValueError(backup)
        if not backup.exists():os.link(dest,backup)
        # A prior interrupted commit can leave a mixture of old and new outputs.
        # Always preserve the very first saved copy of the old edition.
    ledger=prior/'change.json'
    tmp=prior/'change.tmp'
    tmp.write_text(json.dumps(dict(previous=old,candidate=new,files=changed),indent=2)+'\n',encoding='utf8')
    tmp.replace(ledger)
    done=[]
    try:
        for name in changed:
            # Leave the verified source intact until even the final catalog replacement succeeds.
            pending=staging/(name+'.next')
            os.link(staging/name,pending)
            install(pending,web/name,before.get(name))
            done.append((name,stamp(staging/name)))
    except BaseException:
        # Keep checked outputs outside the live directory for diagnostics or a supervised retry.
        saved=Path(mkdtemp(dir=cache,prefix='retry-'))
        print('interrupted edition',saved,flush=True)
        try:
            for file in staging.iterdir():
                if generated(file.name):os.link(file,saved/file.name)
        finally:
            for name,installed in reversed(done):
                backup=prior/(name+'.previous')
                if not backup.is_file():continue
                revert=staging/(name+'.revert')
                os.link(backup,revert)
                install(revert,web/name,installed)
        raise
    return len(changed)


@contextmanager
def candidate(web,cache):
    """Use a separate copy even for unchanged files. The served versions remain read-only until commit."""
    web=web.resolve()
    web.mkdir(parents=True,exist_ok=True)
    cache.mkdir(parents=True,exist_ok=True)
    cache=cache.resolve()
    if web.stat().st_dev!=cache.stat().st_dev or web==cache or web in cache.parents:
        raise ValueError('Publishing needs a private work directory on the same volume')
    with TemporaryDirectory(dir=cache,prefix='stage-') as work:
        staging=Path(work).resolve()
        if staging.parent!=cache:raise ValueError('Invalid stage')
        before={}
        for src in web.iterdir():
            if not generated(src.name):continue
            before[src.name]=stamp(src)
            if not src.is_file():raise ValueError(src)
            copyfile(src,staging/src.name)
        yield staging
        count=finalise(staging,web,before,cache)
        print('published',count,'updated files, catalog last',flush=True)
