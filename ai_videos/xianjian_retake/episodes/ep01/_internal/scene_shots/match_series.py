"""Cross-check original receipts against the actual image on every cut frame.

Run from the repository root. Only pictures are decoded. Cache by file digest.
The comparison is independent of captions, billing, group labels and shot numbers.
"""

import os
from concurrent.futures import ThreadPoolExecutor

os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"

import av
import cv2
import numpy as np
from series_files import CACHE, FILMS, ROOT, P, read, sha, sources, write

cv2.setNumThreads(1)
PREVIEWS = ROOT / "original_frames"
PREVIEWS.mkdir(exist_ok=True)
FP = CACHE / "luma"
FP.mkdir(exist_ok=True)


def stream(file, digest, original=False):
    poster = PREVIEWS / (digest + ".jpg")
    cache = FP / (digest + ".npz")
    if cache.exists() and (not original or poster.exists()):
        with np.load(cache) as d:
            return d["pixels"], d["meta"].tolist()
    frames = []
    with av.open(str(file)) as container:
        v = container.streams.video[0]
        v.thread_count = 2
        v.thread_type = "AUTO"
        fps = float(v.average_rate)
        for i, frame in enumerate(container.decode(v)):
            if i == 0 and original:
                thumb = frame.reformat(
                    400,
                    round(v.height * 400 / v.width),
                    format="bgr24",
                    interpolation="AREA",
                ).to_ndarray()
                ok, data = cv2.imencode(".jpg", thumb, [cv2.IMWRITE_JPEG_QUALITY, 87])
                assert ok
                poster.write_bytes(data)
            # Keep a full-frame descriptor to permit a second pass for crops.
            y = frame.planes[0]
            assert frame.format.name in ("yuv420p", "yuvj420p", "yuv444p", "yuv422p"), (
                frame.format
            )
            raw = np.frombuffer(y, np.uint8, count=y.line_size * y.height).reshape(
                y.height, y.line_size
            )
            frames.append(
                cv2.resize(raw[:, : y.width], (48, 28), interpolation=cv2.INTER_AREA)
            )
        meta = [v.width, v.height, fps, len(frames), float(v.duration * v.time_base)]
    frames = np.asarray(frames, np.uint8)
    np.savez(cache, pixels=frames, meta=meta)
    return frames, meta


def inspect_take(row):
    f, v, sid, path = row
    digest = sha(path)
    assert v.get("sha", digest) == digest, path
    _, meta = stream(path, digest, True)
    return sid, {
        "file": path.as_posix(),
        "sha": digest,
        "meta": meta,
        "receipt": f.as_posix(),
        "poster": sha(PREVIEWS / (digest + ".jpg")),
    }


def inspect():
    ledger = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for sid, record in pool.map(inspect_take, sources()):
            ledger[sid] = record
            if len(ledger) % 20 == 0:
                print("原片", len(ledger), sid[:8], flush=True)
    write(CACHE / "sources.json", ledger)
    for k in FILMS:
        v = read(P / k / "preview.json")
        digest = sha(v["video"])
        assert digest == v["sha256"]
        _, meta = stream(v["video"], digest)
        print(k, digest[:10], meta, flush=True)
    return ledger


def descriptor(image):
    """Exclude letterboxing and subtitles. Compare both structure and detail."""
    y = image[:, 3:21, 4:44].astype(np.float32)
    y -= y.mean(axis=(1, 2), keepdims=True)
    edges = (
        y
        - (np.roll(y, 1, 1) + np.roll(y, -1, 1) + np.roll(y, 1, 2) + np.roll(y, -1, 2))
        * 0.25
    )
    features = (y + 1.3 * edges).reshape(len(y), -1)
    return features / np.maximum(np.linalg.norm(features, axis=1, keepdims=True), 1.0)


def match(ledger, version):
    # Search all sources in that shoot, including discarded attempts. A second
    # frame from the same take may match equally well and is not a competing ID.
    v = read(P / version / "preview.json")
    film = v["sha256"]
    ids = [
        sid
        for sid, r in ledger.items()
        if ("/scenes/" in r["receipt"]) == (version not in FILMS[2:4])
    ]
    images = [stream(None, ledger[sid]["sha"])[0] for sid in ids]
    first = np.cumsum([0] + [len(p) for p in images[:-1]])
    bank = descriptor(np.concatenate(images))
    frames, meta = stream(v["video"], film)
    assert meta[2] == 24 and len(frames) == round(v["duration"] * 24), meta
    output = []
    for i in range(0, len(frames), 128):
        scores = descriptor(frames[i : i + 128]) @ bank.T
        top = scores.argmax(1)
        by_take = np.maximum.reduceat(scores, first, axis=1)
        best = by_take.argmax(1)
        rows = np.arange(len(best))
        by_take[rows, best] = -1
        backup = by_take.argmax(1)
        output.extend(
            [
                [
                    ids[a][:8],
                    int(b - first[a]),
                    round(float(c), 5),
                    ids[d][:8],
                    round(float(e), 5),
                ]
                for a, b, c, d, e in zip(
                    best, top, scores[rows, top], backup, by_take[rows, backup]
                )
            ]
        )
    write(
        CACHE / (version + ".json"),
        {
            "film": film,
            "sources": {s[:8]: ledger[s]["sha"] for s in ids},
            "frames": output,
        },
    )
    print(version, "匹配", len(output), "帧", flush=True)


if __name__ == "__main__":
    data = inspect()
    for key in FILMS:
        match(data, key)
