"""Powered by Poly Haven. 单次核对 CC0 文件、原站许可与文件校验和，不运行下载脚本。"""
from picture import *
import urllib.request,urllib.parse,os
place=ART/'_build/botanical'
provider='Poly Haven CC0'
def request(path,url,check=None):
    assert urllib.parse.urlparse(url).hostname in ['api.polyhaven.com','dl.polyhaven.org']
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists()and (not check or hashlib.md5(path.read_bytes()).hexdigest()==check):return path
    raw,headers,status=RequestLog(path).http(provider,urllib.request.Request(url,headers={'User-Agent':'HillTempleSet/1.0 (offline location scouting, Powered by Poly Haven)'}),timeout=120)
    assert status==200 and (not check or hashlib.md5(raw).hexdigest()==check)
    path.write_bytes(raw)
    return path
def sources(asset):
    f=place/asset/'catalog.json'
    return read(request(f,'https://api.polyhaven.com/files/'+asset))
def listfiles(asset):
    d=sources(asset)
    print(asset, list(d)[:25])
    for k in ['blend','gltf','fbx']:
        if k in d:
            data=d[k].get('1k',{})
            for typ,v in data.items():
                print(typ,v.get('size','?'),v.get('url',''),len(v.get('include',{})),flush=True)
def acquire(asset,form='blend',res='1k'):
    d=sources(asset)
    special={'pine_tree_01':'twig','tree_small_02':'leaves'}
    if asset in special:
        prefix=special[asset]+'_'
        files=[(k+'.jpg',d[k]['2k']['jpg'])for k in [prefix+c for c in ['diff','nor_gl','alpha','arm']]]
    else:
        v=next(iter(d[form][res].values()))
        files=[(asset+'.'+form,v),*list(v.get('include',{}).items())]
        if 'Alpha' in d:files.append(('alpha.jpg',d['Alpha'][res]['jpg']))
    folder=place/asset
    rows=[]
    for local,rec in files:
        if local.startswith('/'):local=local.lstrip('/')
        path=(folder/local).resolve()
        assert path.is_relative_to(folder)
        if not path.is_file() or hashlib.md5(path.read_bytes()).hexdigest()!=rec['md5']:
            assert urllib.parse.urlparse(rec['url']).hostname=='dl.polyhaven.org'
            RequestLog(path).download(provider,rec['url'],path,timeout=120)
        if hashlib.md5(path.read_bytes()).hexdigest()!=rec['md5']:raise ValueError('校验失败：'+local)
        rows.append(dict(file=path.relative_to(folder).as_posix(),sha256=sha(path),url=rec['url'],bytes=path.stat().st_size))
        print(asset,local,rows[-1]['bytes'],flush=True)
    write(folder/'provenance.json',dict(source='https://polyhaven.com/a/'+asset,license='https://polyhaven.com/license',catalog=sha(folder/'catalog.json'),files=rows))
if __name__=='__main__':
    for asset in sys.argv[2:]:
        try:
            if sys.argv[1]=='list':listfiles(asset)
            else:acquire(asset,sys.argv[1])
        except Exception as ex:print(asset,repr(ex),flush=True)
