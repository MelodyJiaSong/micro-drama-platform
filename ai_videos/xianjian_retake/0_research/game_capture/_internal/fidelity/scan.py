"""Scene-wide change candidates. Do not infer names, intentions or approval from pixels."""
from __future__ import annotations
import argparse
from collections.abc import Iterable, Iterator
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def detect(frames: Iterable[tuple[int, np.ndarray]], threshold: int = 10,
           min_pixels: int = 6, wide_fraction: float = .28) -> dict:
    if not (1 <= threshold <= 255 and min_pixels > 0 and 0 < wide_fraction < 1):
        raise ValueError("检测参数无效")
    prev = None
    events, wide, pulses, scattered = [], [], [], []
    sequence = {}
    count = 0
    for ms, frame in frames:
        if frame.dtype != np.uint8 or frame.ndim != 3 or frame.shape[2] != 3:
            raise ValueError("需要三通道原始帧")
        if prev is not None and (prev.shape != frame.shape or ms < last):
            raise ValueError("尺寸或时间轴突变，请分段")
        count += 1
        if prev is None:
            prev, start, last = frame.copy(), ms, ms
            continue
        diff = cv2.absdiff(frame, prev)
        mask = cv2.inRange(diff, (0,0,0), (threshold-1,)*3)
        mask = cv2.bitwise_not(mask)
        ratio = cv2.countNonZero(mask) / mask.size
        if ratio >= wide_fraction:
            wide.append([last, ms, round(ratio,4)])
            sequence.clear()
        elif ratio:
            _, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
            # Dithered transitions may have no connected patch even though hundreds of pixels change.
            tiny = stats[1:, cv2.CC_STAT_AREA] < min_pixels
            if tiny.any():
                total = int(stats[1:, cv2.CC_STAT_AREA][tiny].sum())
                if total >= min_pixels:
                    small = np.r_[False, tiny][labels]
                    y, x = np.nonzero(small)
                    scattered.append([last, ms, cv2.boundingRect(np.column_stack((x, y)).astype(np.int32)), total])
            for index, (x,y,w,h,area) in enumerate(stats[1:].tolist(), 1):
                if area < min_pixels:
                    continue
                box = (x,y,w,h)
                part = np.s_[y:y+h,x:x+w]
                where = labels[part] == index
                a,b = [np.rint(im[part][where].mean(axis=0)).astype(int)[::-1].tolist()
                       for im in (prev,frame)]
                events.append([last,ms,box,area,a,b])
                delta = np.array(b) - np.array(a)
                if np.min(abs(delta)) < threshold or np.ptp(delta) > 3:
                    continue
                state = sequence.setdefault(box, [])
                if state and (state[-1][1] != a or ms-state[-1][0] > 800):
                    state.clear()
                if not state:
                    state.append((last,a))
                state.append((ms,b))
                if len(state) >= 5:
                    trend = np.sign(np.diff([p[1][0] for p in state]))
                    if sum(trend[:-1] != trend[1:]) >= 2:
                        levels = [p[1][0] for p in state]
                        times = [p[0] for p in state]
                        # Only use extrema bracketed on both sides. A clip may start halfway through a peak.
                        periods = []
                        for level in (min(levels),max(levels)):
                            peaks = [times[j] for j in range(1,len(levels)-1) if levels[j] == level
                                     and times[j-1] < times[j] < times[j+1]]
                            if len(peaks)>1:
                                periods.extend(np.diff(peaks).tolist())
                        if periods:
                            found = dict(box=box, pixels=area, start=times[0], end=ms,
                                         values=state.copy(), repeat=round(float(np.median(periods))))
                            if pulses and pulses[-1]['box']==box and pulses[-1]['start']==times[0]:
                                pulses[-1]=found
                            else:
                                pulses.append(found)
        prev, last = frame.copy(), ms
    if count < 2:
        raise ValueError("缺少连续帧")
    return dict(frames=count,start=start,end=last,size=[frame.shape[1],frame.shape[0]],
                threshold=threshold,min_pixels=min_pixels,wide_fraction=wide_fraction,
                wide=wide,scattered=scattered,changes=events,pulses=pulses)


def samples(video: Path) -> Iterator[tuple[int,np.ndarray]]:
    cap = cv2.VideoCapture(str(video))
    try:
        n = 0
        while True:
            ok,img = cap.read()
            if not ok:
                break
            yield round(cap.get(cv2.CAP_PROP_POS_MSEC)),img
            n += 1
        expected = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if expected and n != expected:
            raise ValueError(f"解码不完整 {n}/{expected}")
    finally:
        cap.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--threshold",type=int,default=10)
    parser.add_argument("--min-pixels",type=int,default=6)
    args=parser.parse_args()
    if args.output.suffix!='.json':
        parser.error("输出文件须是 JSON")
    result = detect(samples(args.video),args.threshold,args.min_pixels)
    result.update(video=args.video.as_posix(),sha256=sha(args.video))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False),'utf8')
    print(result['frames'], '帧',len(result['changes']),'处局部变化',len(result['pulses']),'处重复明暗',len(result['wide']),'处大范围变化需复看')
