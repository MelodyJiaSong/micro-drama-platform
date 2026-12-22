"""按分集复用原有压缩流，不解码重渲或合成声音。"""
import hashlib
import json
import os
from pathlib import Path
import subprocess

work = Path(__file__).resolve().parent
root = work.parents[5]
os.chdir(root)
drama = work.parents[3].relative_to(root)
previews = work.parents[1].relative_to(root) / 'previews'

def read(f):
    return json.loads(Path(f).read_text(encoding='utf-8-sig'))

def sha(f):
    with open(f,'rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()

def save(f,obj):
    f.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def folder(n):
    return previews / f'ep{n:02}_arc_v2'

def url(n):
    return '/episode-preview?path='+folder(n).as_posix()

def ff(*args):
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','warning','-nostdin','-y',*args],check=True)

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,nb_frames,start_time,duration,time_base:format=duration','-of','json',path]))

def copy_join(n, keys, duration, fps):
    out=folder(n)
    out.mkdir(exist_ok=True)
    path=out/(out.name+'.mp4')
    sources=[]
    for key in keys:
        src=read(previews/key/'preview.json')
        assert sha(src['video'])==src['sha256']
        sources.append(src)
    listing=work/f'join{n}.ffconcat'
    lines=['ffconcat version 1.0']
    for i,src in enumerate(sources):
        source=Path(src['video']).resolve()
        if n==2:
            normalized=work/f'part{i}.mp4'
            ff('-i',source,'-map','0:v','-map','0:a','-c','copy','-video_track_timescale','24000',normalized)
            source=normalized
        lines.extend([f"file '{source.as_posix()}'", f"duration {src['duration']:.9f}"])
    listing.write_text('\n'.join(lines)+'\n',encoding='utf8')
    tmp=path.with_suffix('.tmp.mp4')
    flags=['-i',sources[0]['video'],'-map','0:v','-map','0:a','-map','1:s?'] if n==2 else ['-map','0:v','-map','0:a']
    # 两个 AAC 输入各带一帧编码器预卷，合并处去掉第二条的预卷。
    packets=probe(sources[0]['video'])['streams'][1]['nb_frames']
    ff('-copyts','-f','concat','-safe','0','-i',listing,*flags,'-t',str(duration+(.0232 if n==10 else 0)),'-c','copy','-bsf:a',f"noise=drop='eq(n,{packets})'",'-movflags','+faststart',tmp)
    data=probe(tmp)
    print(data,flush=True)
    assert abs(float(data['format']['duration'])-duration)<.05
    assert int(data['streams'][0]['nb_frames'])==round(fps*duration)
    tmp.replace(path)
    save(work/f'join{n}.json',dict(sha256=sha(path),inputs=[x['sha256'] for x in sources],probe=data))

if __name__=='__main__':
    copy_join(2,['ep02_arc_v1','ep03_arc_v1'],12898/24,24)
    copy_join(10,['game_arc_10','game_arc_11'],334.36,50)
