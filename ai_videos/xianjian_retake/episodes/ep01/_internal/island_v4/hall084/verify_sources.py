"""Validate the current per-scene publication against local receipts and the running reader."""

import hashlib
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

import requests

from .segments import E, O, Path, av, d, read, save, sha

root = E / "_internal/scene_shots"
out = Path(".audit/scene_shots/ep01_084")
server = "http://127.0.0.1:8766"
local = threading.local()
digest = lru_cache(None)(sha)


def client():
    if not hasattr(local, "http"):
        local.http = requests.Session()
        local.http.trust_env = False
    return local.http


def content(path):
    res = client().get(server + "/api/file", params={"path": str(path)}, timeout=20)
    res.raise_for_status()
    return res.json()["content"]


def verify_media(task):
    kind, path, expected, frames = task
    assert Path(path).is_file()
    real = digest(path)
    if expected:
        assert real == expected, (kind, path, real, expected)
    if kind == "prompt":
        assert (
            content(path).strip().lstrip("\ufeff").replace("\r\n", "\n")
            == Path(path).read_text(encoding="utf-8-sig").strip()
        ), path
        return kind
    if frames:
        with av.open(path) as clip:
            video = clip.streams.video[0]
            assert video.frames == frames and video.width > 0, (path, video.frames, frames)
            if kind == "cut":
                audio = clip.streams.audio[0]
                assert audio.duration * audio.time_base == video.duration * video.time_base
    # Verify the exact bytes the browser receives for all reference files, posters and previews.
    # The untrimmed generated takes have already been checked in full on disk. Exercise
    # byte-range access at the end as well as the start to support browser seeking.
    partial = kind in {"raw", "film", "audio"}
    for start in [0, max(0, Path(path).stat().st_size - 512)] if partial else [None]:
        headers = {} if start is None else {"Range": f"bytes={start}-{start + 511}"}
        res = client().get(
            server + "/api/media",
            params={"path": path, "v": int(real[:12], 16)},
            headers=headers,
            timeout=35,
        )
        res.raise_for_status()
        if partial:
            assert res.status_code == 206, (path, res.status_code)
            with open(path, "rb") as f:
                f.seek(start)
                assert res.content == f.read(512)
        else:
            assert hashlib.sha256(res.content).hexdigest() == real, path
    return kind


def main():
    index = read(root / "index.json")
    batch = root / index["sha"][:12]
    assert index == read(batch / "index.json") and index["sha"] == d["sha256"]
    tasks = {}

    def add(kind, p, sha="", frames=0):
        p = Path(p).as_posix()
        if p in tasks:
            old = tasks[p]
            assert not sha or old[2] == sha
        else:
            tasks[p] = (kind, p, sha, frames)

    keys = set()
    submissions = set()
    book = read(E / "filming.json")["content"]["scenes"]
    original_shots = {sc["id"]: {s["id"] for s in sc["shots"]} for sc in book}
    counts = Counter()
    add("film", d["video"], d["sha256"], round(d["duration"] * 24))
    audio = read(O / "audio_preview.json")
    add("audio", audio["audio"], audio["sha256"])
    for chapter in index["scenes"]:
        scene = chapter["id"]
        doc = read(batch / (scene + ".json"))
        assert doc["id"] == scene and doc["sha"] == index["sha"]
        for k, t in doc["takes"].items():
            assert k not in keys and t["id"] == k
            keys.add(k)
            assert t["submit"] and t["submit"] not in submissions
            submissions.add(t["submit"])
            manifest = read(t["manifest"])
            if "duration_s" in manifest:
                assert manifest["submit_id"] == t["submit"]
                assert Path(t["video"]) == Path(t["manifest"]).parent / manifest["video"]
                requested = manifest["duration_s"]
                receipt = manifest
            else:
                group = next(g for g in manifest["seedance"]["groups"] if g["id"] == k)
                assert group["promptSha256"] == t["promptSha"]
                requested = group["seconds"]
                receipt = read(Path(t["video"]).with_name("video.json"))
                assert receipt["sid"] == t["submit"] and receipt["sha"] == t["videoSha"]
                assert Path(t["video"]).name == "original.mp4"
            assert type(requested) is int and requested == t["generatedSeconds"] > 0
            assert type(receipt["credits"]) is int and receipt["credits"] == t["credits"] >= 0
            counts["generationSeconds"] += requested
            counts["credits"] += receipt["credits"]
            if t["usedIn"]:
                counts["usedVideoSeconds"] += requested
                counts["usedVideoCredits"] += receipt["credits"]
            assert abs(t["duration"] - requested) < 1 / 24
            counts["single" if t.get("singleShot") else "group"] += 1
            counts["used"] += int(bool(t["usedIn"]))
            add("prompt", t["promptPath"], t["promptSha"])
            add("raw", t["video"], t["videoSha"], t["frames"])
            assert Path(t["rawPoster"]) == root / "original_frames" / (t["videoSha"] + ".jpg")
            add("rawPoster", t["rawPoster"], t["rawPosterSha"])
            assert Path(t["promptPath"]).read_text(encoding="utf-8-sig").strip() == t["text"]
            for r in t["refs"]:
                counts["bindings"] += 1
                add("input", r["snapshot"], r["sha"])
                if r.get("thumb"):
                    add("thumb", r["thumb"])
        reachable = set()
        for s in doc["shots"]:
            row = d["items"][counts["shots"]]
            counts["shots"] += 1
            assert (
                row["shot"] == scene + "_" + s["id"]
                and s["start"] == round(row["t"] * 24)
                and s["end"] == round(row["end"] * 24)
            )
            add("cut", batch / s["clip"], frames=s["end"] - s["start"])
            add("poster", batch / s["poster"])
            reachable.update(s["used"] + s["other"])
            for b in s["previews"]:
                add("preview", b["clip"], b["sha"], b["end"] - b["start"])
                add("previewFrame", b["poster"])
        assert reachable == set(doc["takes"])
        direct = {t["singleShot"] for t in doc["takes"].values() if t.get("singleShot")}
        assert direct == original_shots[scene] and direct <= {s["id"] for s in doc["shots"]}
        counts["directShots"] += len(direct)
        counts["sharedOnlyShots"] += len(doc["shots"]) - len(direct)
        for shot in doc["shots"]:
            files = {k for k, t in doc["takes"].items() if t.get("singleShot") == shot["id"]}
            assert files <= set(shot["used"] + shot["other"]), (scene, shot["id"])
        assert chapter["used"] == len({k for r in doc["shots"] for k in r["used"]})
        assert chapter["takes"] == len(doc["takes"])
        for check in doc["checks"]:
            counts["checks"] += 1
            for p in check["pair"]:
                assert p["scene"] == scene
                add("pair", batch / p["clip"], frames=p["end"] - p["start"])
                add("still", batch / p["poster"])
        counts["backgrounds"] += len(doc["backgrounds"])
    assert len(keys) == index["takes"] and counts["shots"] == index["count"]
    print("verifying", len(tasks), "files", dict(counts), flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        counts.update(pool.map(verify_media, tasks.values()))
    out.mkdir(exist_ok=True, parents=True)
    report = dict(
        cut=index["sha"],
        files=len(tasks),
        counts=dict(counts),
        bytes=sum(Path(p).stat().st_size for p in tasks),
    )
    save(out / "integrity.json", report)
    print(report)


if __name__ == "__main__":
    main()
