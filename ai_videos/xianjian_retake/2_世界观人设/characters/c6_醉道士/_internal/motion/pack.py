"""从本角色母工程留存一次可复验的源文件快照。只收集 Unity 三目录及打开说明，不读旧缓存。"""
from pathlib import Path
import os,sys,json,zipfile,hashlib,datetime,tempfile
import argparse
M=Path(__file__).resolve().parent
C=M.parents[1]
U=C/'C6Motion'
def sha(f):
    with f.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def zipfile_name(rev):return C/'motion'/rev/('C6Motion_J43_'+rev+'.zip')
def pack(rev):
    archive=zipfile_name(rev)
    archive.parent.mkdir(exist_ok=True,parents=True)
    info={}
    for sub in ['Assets','Packages','ProjectSettings']:
        for path in sorted((U/sub).rglob('*')):
            if sub=='Assets' and path.suffix!='.meta':
                assert Path(str(path)+'.meta').is_file(),path
            if not path.is_file():continue
            key=path.relative_to(U).as_posix()
            if path.suffix=='.meta':assert path.with_suffix('').exists(),path
            if path.suffix in ['.tmp','.log','.pid','.user']:raise ValueError(key)
            info[key]=sha(path)
    if (U/'README.md').is_file():info['README.md']=sha(U/'README.md')
    assert 'Assets/Scenes/C6.unity' in info
    fp=hashlib.sha256(json.dumps(info,sort_keys=True).encode()).hexdigest()
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name in sorted(info):
            zi=zipfile.ZipInfo('C6Motion/'+name,date_time=(2026,12,29,0,0,0))
            zi.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(zi,(U/name).read_bytes())
    stamp=datetime.datetime.now().astimezone().isoformat()
    (M/'takes'/rev/'source.json').write_text(json.dumps(dict(time=stamp,artifact=archive.relative_to(C).as_posix(),archiveSha=sha(archive),sourceFingerprint=fp,hashes=info),indent=2,ensure_ascii=False),encoding='utf-8')
    return archive
def recover(rev,token,source=None):
    archive=Path(source) if source else zipfile_name(rev)
    info=json.loads((M/'takes'/rev/'source.json').read_text(encoding='utf-8'))
    assert info['archiveSha']==sha(archive)
    dest=Path(tempfile.gettempdir())/'C6_J43_125'/token
    dest.mkdir(exist_ok=False,parents=True)
    with zipfile.ZipFile(archive,'r') as z:
        for name in z.namelist():
            assert (dest/name).resolve().is_relative_to(dest.resolve()) and name.startswith('C6Motion/'),name
        assert not z.testzip()
        z.extractall(dest)
    files=info['hashes'];d=dest/'C6Motion'
    assert len([p for p in d.rglob('*') if p.is_file()])==len(files)
    for path,expected in files.items():assert sha(d/path)==expected,path
    assert not (d/'Library').exists() and not (d/'Temp').exists()
    return d
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('revision');parser.add_argument('--unpack');parser.add_argument('--from-download')
    a=parser.parse_args()
    import re
    assert re.fullmatch(r'[a-zA-Z0-9_-]+',a.revision)
    if a.unpack:
        assert re.fullmatch(r'[a-zA-Z0-9_-]+',a.unpack)
        print(recover(a.revision,a.unpack,a.from_download))
    else:
        f=pack(a.revision);print(f,sha(f))
