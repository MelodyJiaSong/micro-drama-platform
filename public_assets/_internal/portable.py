"""Extract just the packaged Blender files into an empty location, then inspect their links in Blender."""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from shutil import copyfileobj, which
from subprocess import run
import tempfile
from zipfile import ZipFile

from spaces import ROOT,paths,read,require,save,sha

BASE=ROOT/'_internal'
CACHE=ROOT.parent/'.cache/public_assets'
BLENDER=which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'


def verify(site,work,collection=None):
    folder,_,plan,_,audit=paths(site)
    ident=plan['instance']
    prefix=site+'/'
    archive=folder/(site+'.zip')
    stamp=read(folder/'_internal'/'package.json')
    if collection:
        archive=collection[0]
        prefix='public_assets/background/'+prefix
    else:
        require(sha(archive)==stamp['archive']['sha256'],site+' 压缩包与目录不符')
    names={site+'.blend':audit['blend_sha256'],
           f'instances/{ident}/{ident}.blend':stamp['assembly']['sha256'],
           f'instances/{ident}/{ident}_spaces.json':stamp['spaceIndex']['sha256']}
    with ZipFile(archive) as z:
        files=[name for name in z.namelist() if name.startswith(prefix)]
        require(len(files)==len(set(files)),site+' 包内重名')
        expected={prefix+k for k in names if k.endswith('.blend')}
        require(expected=={k for k in files if k.endswith('.blend')},site+' 工程有缺失或重复')
        for filename,digest in names.items():
            target=work/site/filename
            target.parent.mkdir(parents=True,exist_ok=True)
            with z.open(prefix+filename) as src,target.open('wb') as out:
                copyfileobj(src,out)
            require(sha(target)==digest,'工程指纹失效 '+filename)
    return {'site':site,'files':names,'archive':stamp['archive']['sha256'] if not collection else collection[1]}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('sites',nargs='*')
    parser.add_argument('--library',action='store_true')
    parser.add_argument('--batch',type=int,default=4)
    parser.add_argument('--blender',default=BLENDER)
    args=parser.parse_args()
    sites=args.sites or sorted(p.parents[3].name for p in (ROOT/'background').glob('*/instances/*/_internal/space_plan.json'))
    require(args.batch>0 and bool(sites) and len(set(sites))==len(sites),'场地清单不完整')
    collection=None
    if args.library:
        web=ROOT.parent/'ai_videos'/'_shared'/'_internal'/'public_assets'
        book=read(web/'catalog.json')['handbook']['bundle']
        archive=web/'public-assets.zip'
        version=archive.stat()
        require(book['file']==archive.name and sha(archive)==book['sha256'],'全库包与总目录不符')
        collection=(archive,book['sha256'])
    CACHE.mkdir(parents=True,exist_ok=True)
    for i in range(0,len(sites),args.batch):
        group=sites[i:i+args.batch]
        with tempfile.TemporaryDirectory(prefix='portable_',dir=CACHE) as d:
            out=Path(d).resolve()
            checks=[verify(key,out,collection) for key in group]
            if collection:
                stat=archive.stat()
                require((stat.st_ino,stat.st_size,stat.st_mtime_ns)==(version.st_ino,version.st_size,version.st_mtime_ns),
                        '全库包在校验时发生变化')
            # Use only these three files. A base accidentally referenced by absolute path is rejected
            # by assemble.inspect as well as by the expected-library path comparison below.
            result=run([args.blender,'--background','--factory-startup','--threads','2',
                        '--python-exit-code','1','--python',str(BASE/'scout'/'assemble.py'),
                        '--','--unpacked',str(out),*group],cwd=out,text=True,encoding='utf8',
                       errors='replace',capture_output=True)
            if result.returncode:raise RuntimeError((result.stdout+'\n'+result.stderr)[-2200:])
            require(all('ASSEMBLY '+site+' ' in result.stdout for site in group),result.stdout[-1200:])
            for row in checks:
                site=row['site']
                row['when']=datetime.now().astimezone().isoformat(timespec='seconds')
                row['scope']='library' if args.library else 'site'
                row['worker']=sha(BASE/'scout'/'assemble.py')
                save(ROOT/'background'/site/'_internal'/('portable_'+row['scope']+'.json'),row)
                print('REOPEN',site,row['scope'],'one geometry source and one relative assembly',flush=True)


if __name__=='__main__':
    main()
