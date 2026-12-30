"""重读已采集的 67 条实机和证据，不移动存档，不调用游戏或服务。"""
from book import *
from collections import Counter
from functools import lru_cache
import datetime
def stamp_hash(file):
    assert file.resolve().is_relative_to(C)
    stamp=file.stat()
    with file.open('rb') as stream: h=hashlib.file_digest(stream,'sha256').hexdigest()
    assert (stamp.st_size,stamp.st_mtime_ns)==(file.stat().st_size,file.stat().st_mtime_ns)
    return h
def check_all():
    d=M/'checks/observed'
    ix=C/'实机索引.md';s=ix.read_text('utf-8-sig')
    providers={row['file']:row['title'] for row in load(d/'navigation129/targets.json')['entries']}
    results={};errors=[];count=0;movies=0;changed=0
    for manifest in sorted(HOME_R.glob('*/*/receipt.json')):
        q=manifest.parent;doc=load(manifest);key=q.relative_to(HOME_R).as_posix()
        info=load(q/'scan.json');vid=load(q/'video.json')
        expected=doc['hashes']
        assert all((q/name).resolve().is_relative_to(q) for name in expected)
        if not count:print('回执',list(expected),vid['stream'],flush=True)
        path=q/'play.mp4';href=web(path)
        assert href in s and local(path)in providers
        hashes={};bad=[]
        for name,h in expected.items():
            if not (q/name).is_file():bad.append(name+' 缺失');continue
            actual=stamp_hash(q/name);hashes[name]=actual
            if actual!=h:bad.append(name)
        if 'frames.dat'not in hashes:hashes['frames.dat']=stamp_hash(q/'frames.dat')
        if 'scan.csv'not in hashes:hashes['scan.csv']=stamp_hash(q/'scan.csv')
        hashes['play.mp4']=stamp_hash(path)
        if hashes['play.mp4']!=vid['sha256']:bad.append('play.mp4')
        if hashes['frames.dat']!=info['raw']or info['raw']!=vid['source']:bad.append('raw')
        if hashes['scan.csv']!=info['measurements']:bad.append('scan.csv')
        stream=vid['stream']
        if not (stream['width']==640 and stream['height']==400 and stream['r_frame_rate']=='50/1'and stream['codec_type']=='video'):bad.append('格式')
        dur=float(stream['duration']);fc=info['frames']
        assert dur>0 and fc>0
        assert len((q/'scan.csv').read_bytes().splitlines())==fc+1
        if bad:
            errors.append([key,bad])
            if len(errors)<4:print(key,bad,flush=True)
        count+=1;movies+=path.stat().st_size;changed+=fc
        results[key]=dict(hash=hashes,receipt=stamp_hash(manifest),video=stamp_hash(q/'video.json'),scan=stamp_hash(q/'scan.json'),
                          frames=fc,seconds=dur,entry=providers[local(path)],bad=bad)
        if count%10==0:print(count,key,len(errors),flush=True)
    assert len(results)==67
    data=dict(records=results,files=count,changes=changed,videoBytes=movies,index=stamp_hash(ix),errors=errors,verified=datetime.datetime.now().astimezone().isoformat())
    target=d/('replays129.json'if not errors else 'replays129-errors.json')
    textfile(target,json.dumps(data,ensure_ascii=False,indent=2))
    print('原片',count,'变化帧',changed,'差异',len(errors),str(errors[:2]),flush=True)
    assert not errors
if __name__=='__main__':check_all()
