"""Extract exact 24 fps shot intervals from the verified EP01 cut without altering the master."""

import hashlib
import json
import subprocess as sp
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import av
import cv2
import numpy as np

E = Path("ai_videos/xianjian_retake/episodes/ep01")
P = E / "previews"
I = E / "_internal/island_v4"
W = I / "hall084"
O = P / "ep01_hall082_cut"
T = P / "ep01_hall084_cut"
A = I / "hall082"


def read(p):
    return json.loads(Path(p).read_bytes())


def sha(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(p, doc):
    p = Path(p)
    tmp = p.with_suffix(".tmp")
    tmp.write_bytes((json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode())
    tmp.replace(p)


def ff(*a):
    sp.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-threads", "6", *map(str, a)], check=True)


d = read(O / "preview.json")
src = Path(d["video"])
assert d["sha256"] == "c7192064a751581a0d53e942f497059b552eaaba2053b5a7aeb3674a7fbec0ab"


def frames(path, start, end):
    cap = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 4])
    if start:
        cap.set(cv2.CAP_PROP_POS_FRAMES, start)
    for n in range(start, end):
        ok, im = cap.read()
        if not ok:
            break
        yield n, im
    cap.release()


def saveim(p: Path, img: np.ndarray, q=94):
    cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, q])[1].tofile(str(p))


def materialize(d, refresh=False):
    path = Path(d["video"])
    assert sha(path) == d["sha256"]
    batch = E / "_internal/scene_shots" / d["sha256"][:12]
    batch.mkdir(exist_ok=True, parents=True)
    starts = [round(i["t"] * 24) for i in d["items"]]
    ends = [round(i["end"] * 24) for i in d["items"]]
    assert starts[1:] == ends[:-1]
    posters = {round(i["photoAt"] * 24): j for j, i in enumerate(d["items"])}
    assert len(posters) == len(starts)
    assert all(starts[j] <= n < ends[j] for n, j in posters.items())

    def correct(output, n):
        if not output.exists():
            return False
        with av.open(str(output)) as c:
            v, a = c.streams.video[0], c.streams.audio[0]
            return (
                v.frames == n
                and v.start_time == a.start_time == 0
                and v.duration * v.time_base == a.duration * a.time_base
                and round(v.duration * v.time_base * 24) == n
            )

    def cut(j):
        start, end = starts[j], ends[j]
        output = batch / f"{j:03}.mp4"
        if not refresh and correct(output, end - start):
            return
        # Separate accurate seeks avoid losing the last B-frame delay from each audio excerpt.
        tmp = batch / f"{j:03}.tmp.mp4"
        ff(
            "-ss",
            f"{start / 24:.8f}",
            "-i",
            path,
            "-t",
            f"{(end - start) / 24:.8f}",
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-c:v",
            "libx264",
            "-threads",
            3,
            "-preset",
            "veryfast",
            "-crf",
            14,
            "-c:a",
            "aac",
            "-b:a",
            "224k",
            "-movflags",
            "+faststart",
            tmp,
        )
        assert correct(tmp, end - start), (j, start, end)
        tmp.replace(output)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(cut, range(len(starts))))
    print(len(starts), "audio/video bounds verified", flush=True)
    if refresh or not all((batch / f"{j:03}.jpg").exists() for j in range(len(starts))):
        for n, frame in frames(path, 0, ends[-1]):
            if n in posters:
                saveim(
                    batch / f"{posters[n]:03}.jpg",
                    cv2.resize(frame, (640, 360), interpolation=cv2.INTER_AREA),
                    91,
                )
    print(len(posters), "posters", batch)


if __name__ == "__main__":
    materialize(read(T / "preview.json") if "--updated" in sys.argv else d, "--refresh" in sys.argv)
