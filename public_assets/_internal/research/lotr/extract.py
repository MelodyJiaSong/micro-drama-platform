"""Select unaltered, silent stills from the supplied discs; never export these to the web projection."""
from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import av

from scan import BASE, DEFAULT, digest, files, save


def first_after(video: av.container.InputContainer, stream: av.video.stream.VideoStream, target: float):
    first_pts = None
    for packet in video.demux(stream):
        if first_pts is None:
            first_pts = packet.pts
        # A split RealVideo file can interleave B frames from before the seek point.
        if packet.pts is not None and first_pts is not None and packet.pts < first_pts:
            continue
        for frame in packet.decode():
            if frame.pts is not None and frame.time + .00001 >= target:
                return frame
    raise StopIteration


def extract(args: tuple[Path, dict, list[float]]) -> list[dict]:
    path, source, seconds = args
    if digest(path) != source['sha256']:
        raise ValueError(f"Source changed: {source['id']}")
    folder = BASE / 'stills' / source['id']
    folder.mkdir(parents=True, exist_ok=True)
    found = []
    for target in sorted(set(seconds)):
        if not 0 <= target < source['duration_ms']/1000:
            raise ValueError(f'Outside {source["id"]} {target}')
        filename = f'{round(target*1000):08d}.png'
        dest = folder / filename
        proof = dest.with_suffix('.json')
        if dest.is_file() and proof.is_file():
            old = json.loads(proof.read_text(encoding='utf8'))
            if old['source_sha256'] == source['sha256'] and digest(dest) == old['sha256']:
                found.append(old)
                continue
            raise ValueError(f'Please inspect changed frame {dest}')
        for seek in [True, False]:
            with av.open(str(path), metadata_errors='replace') as video:
                st = video.streams.video[0]
                if seek:
                    try:
                        video.seek(max(0,int((target - 2) / st.time_base)),stream=st,backward=True)
                    except av.error.FFmpegError:
                        continue
                try:
                    frame = first_after(video,st,target)
                except (av.error.FFmpegError,StopIteration):
                    continue
                if not target - 0.00001 <= frame.time < target+.16:
                    continue
                frame.to_image().save(dest,format='PNG')
                record = dict(source=source['id'],source_sha256=source['sha256'],target_s=target,
                              pts=frame.pts,pts_ms=round(frame.time*1000),time_base=str(st.time_base),
                              width=frame.width,height=frame.height,path=dest.relative_to(BASE).as_posix(),
                              sha256=digest(dest),scope='local_research_only')
                save(proof,record)
                found.append(record)
                print(source['id'],target,frame.pts, 'seek' if seek else 'linear',flush=True)
                break
        else:
            raise RuntimeError(f'No decoded frame at {source["id"]} + {target}')
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=DEFAULT)
    parser.add_argument('--workers',type=int,default=2)
    opts = parser.parse_args()
    source_files = files(opts.root)
    idx = json.loads((BASE/'sources.json').read_text(encoding='utf8'))
    wanted: dict[str,list[float]] = {}
    for fp in sorted((BASE.parents[2]/'background').glob('ENV*/_internal/design.json')):
        for disc,t,_ in json.loads(fp.read_text(encoding='utf8'))['refs']:
            wanted.setdefault(disc,[]).append(t)
    if not wanted or set(wanted) - source_files.keys():
        raise ValueError(f'Unknown or empty set of media: {wanted.keys()}')
    work = [(source_files[d['id']],d,wanted[d['id']]) for d in idx if d['id'] in wanted]
    with ThreadPoolExecutor(max_workers=opts.workers) as pool:
        records = [frame for group in pool.map(extract,work) for frame in group]
    save(BASE/'frames.json',records)


if __name__=='__main__':
    main()
