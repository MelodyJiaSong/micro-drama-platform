"""Rebuild the EP1 visual review from the actual render receipts and frame-accurate cut.

Run as a module from the project root. Keep the episode master and the submission
manifests read-only. Each reviewed cut has its own directory and a single index
switches the reader to a complete snapshot.
"""

import json
import re
import shutil
from collections import Counter, defaultdict
from functools import lru_cache

from .checks import checklist
from .record_source import documents
from .segments import (
    A,
    E,
    O,
    P,
    Path,
    T,
    W,
    av,
    cv2,
    ff,
    frames,
    np,
    read,
    save,
    saveim,
    sha,
    sys,
)
from .segments import d as base

root = E / "_internal/scene_shots"
H = lru_cache(None)(sha)


def ingest():
    # Keep originals intact if a later asset replaces an older version in place.
    files = read(W / "archived_inputs.json")
    inputs = root / "inputs"
    inputs.mkdir(exist_ok=True, parents=True)
    originals = root / "original_frames"
    originals.mkdir(exist_ok=True, parents=True)
    records = {}
    for t in documents():
        k = t["id"]
        assert k not in records
        assert type(t["generatedSeconds"]) is int and t["generatedSeconds"] > 0, k
        assert type(t["credits"]) is int and t["credits"] >= 0, k
        f = Path(t["video"])
        with av.open(str(f)) as c:
            v = c.streams.video[0]
            t.update(
                fps=float(v.average_rate),
                frames=v.frames,
                duration=float(v.duration * v.time_base),
                videoSha=H(f),
                width=v.width,
                height=v.height,
            )
            assert (
                v.frames > 0 and v.width > 0 and v.height > 0 and 23.9 <= float(v.average_rate) < 24.5
            ), (k, v.average_rate)
            t["_pts"] = sorted(float(p.pts * v.time_base) for p in c.demux(v) if p.pts is not None)
            assert len(t["_pts"]) == v.frames
            assert t["_pts"][0] == 0 and t["_pts"][-1] < t["duration"]
            # "duration" is the container track bound, never the requested duration.
            assert abs(t["duration"] - t["generatedSeconds"]) < 1 / 24, k
            # A source interval ends at the next presentation timestamp. The
            # final sample can be shorter than the others, especially on retakes.
            t["_pts"].append(t["duration"])
        # Never illustrate a source with the current cut, a storyboard or an in-point.
        cover = originals / (t["videoSha"] + ".jpg")
        if not cover.is_file():
            with av.open(str(f)) as clip:
                frame = next(clip.decode(video=0))
                assert frame.pts == 0
                width = min(frame.width, 640)
                height = round(frame.height * width / frame.width)
                image = frame.reformat(width, height, "bgr24").to_ndarray()
                tmp = cover.with_suffix(".tmp")
                saveim(tmp, image, 90)
                tmp.replace(cover)
        t["rawPoster"] = cover.as_posix()
        t["rawPosterSha"] = H(cover)
        t["promptSha"] = H(t["promptPath"])
        t["text"] = Path(t["promptPath"]).read_text(encoding="utf-8-sig").strip()
        assert t["text"] and t["refs"]
        for r in t["refs"]:
            sig = r["sha"]
            f = Path(r["path"])
            p = inputs / (sig + f.suffix.lower())
            if not p.is_file():
                found = f if f.is_file() and H(f) == sig else Path(files[sig])
                assert H(found) == sig
                shutil.copyfile(found, p)
            assert H(p) == sig
            r["snapshot"] = p.as_posix()
            if not f.is_file() or H(f) != sig:
                r["archive"] = files[sig]
            if r["kind"] == "image":
                thumb = inputs / (sig + ".thumb.jpg")
                if not thumb.exists():
                    img = cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_COLOR)
                    scale = min(1, 480 / max(img.shape[:2]))
                    saveim(
                        thumb,
                        cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA),
                        89,
                    )
                r["thumb"] = thumb.as_posix()
        records[k] = t
    print(
        len(records),
        "takes",
        sum(len(t["refs"]) for t in records.values()),
        "reference bindings",
        flush=True,
    )
    return records


def sources():
    # Base timeline up to the first reel change, then the remounted sections.
    gaze = read(P / "ep01_gaze_cut/_internal/edl.json")
    threshold = read(E / "_internal/threshold_fixes/edit_receipt.json")["edits"]

    def run(a, b, key, start, end=None):
        assert 0 <= a < b and start >= 0
        end = end if end is not None else start + b - a
        return [(key, round(start + (end - start) * i / (b - a))) for i in range(b - a)]

    timeline = []

    def append(a, b, key, start, end=None):
        assert a == len(timeline), (a, len(timeline))
        timeline.extend(run(a, b, key, start, end))

    def take(path):
        return Path(path).parent.name.split("_")[-1]

    for edit in gaze["edits"]:
        if edit["start"] >= 3116:
            break
        k = take(gaze["sources"][edit["key"]]["file"])
        append(edit["start"], edit["end"], k, edit["srcIn"], edit["srcOut"])
    cut = threshold[1]
    assert (cut["start"], cut["end"]) == (1244, 1265)
    timeline[1244:1265] = run(1244, 1265, take(cut["key"]), cut["srcIn"], cut["srcOut"])
    append(3116, 3272, "56d82eb8", 0)
    # HallMatch01 is retimed, using a margin of the retained R02 plate at the join.
    timeline.extend(
        ("HallMatch01", round(n)) for n in read(A / "HallMatch01/continuity.json")["sourceFrames"]
    )
    append(3488, 3686, "R02", 89)
    append(3686, 3998, "c1026b49", 216)
    append(3998, 4406, "5c37f3c8", 0)
    append(4406, 4542, "8e45667d", 0)
    append(4542, 4568, "R04", 0)
    append(4568, 4622, "8e45667d", 179)
    append(4622, 4673, "R04", 42)
    append(4673, 4797, "63844b57", 18)
    append(4797, 4976, "63844b57", 157)
    append(4976, 5222, "BG01", 17)
    append(5222, 5349, "BG02", 14)
    # S2 lost one second in the corridor edit. Apply later EDLs at that offset.
    for z in [*threshold, *gaze["edits"]]:
        a, b = z["start"] - 24, z["end"] - 24
        if 5349 <= a < 5563 and z in threshold or 5563 <= a < 6800 and z in gaze["edits"]:
            append(
                a,
                b,
                take(z["key"] if a < 5563 else gaze["sources"][z["key"]]["file"]),
                z["srcIn"],
                z["srcOut"],
            )
    append(6800, 7025, "a982f02d", 6)
    for z in gaze["edits"]:
        a, b = z["start"] - 24, z["end"] - 24
        if 7025 <= a < 8125:
            append(a, b, take(gaze["sources"][z["key"]]["file"]), z["srcIn"], z["srcOut"])
    for z in threshold:
        a, b = z["start"] - 24, z["end"] - 24
        if 8125 <= a:
            append(a, b, take(z["key"]), z["srcIn"], z["srcOut"])
    assert len(timeline) == 8295
    return timeline


# Historical groupings are alternatives, never silently substituted for a used take.
extra = {
    "R01": ("s2", 4, 5),
    "R02": ("s2", 6, 10),
    "R03": ("s2", 21, 21),
    "R04": ("s2", 21, 22),
    **{k: ("s3", 5, 7) for k in ("P01", "R05", "BG01")},
    **{k: ("s3", 8, 9) for k in ("P02", "R06", "BG02")},
}


def history(records, scene, shot, groups, used):
    found = []
    for k, r in records.items():
        if k in used or r["scene"] != scene:
            continue
        if k in extra:
            _, a, b = extra[k]
            if a <= int(shot[2:]) <= b:
                found.append(k)
        elif scene + "_" + shot in r.get("keys", []) or r["code"] == shot or r["code"] in groups:
            found.append(k)
    return sorted(found, key=lambda k: records[k]["recorded"], reverse=True)


def plan(d, records, batch, updated):
    edl = sources()
    book = read(E / "filming.json")["content"]["scenes"][:6]
    groups = {
        scene["id"] + "_" + s: g["id"] for scene in book for g in scene["groups"] for s in g["shots"]
    }
    shots = []
    for j, v in enumerate(d["items"]):
        sid, st = v["shot"].split("_")
        assert v["chapter"] == sid and re.fullmatch(r"st[1-9]\d*", st)
        a, b = round(v["t"] * 24), round(v["end"] * 24)
        spans = []
        for n in range(a, b):
            k, f = edl[n]
            assert records[k]["scene"] == sid
            assert f < records[k]["frames"], (n, k, f)
            if not spans or spans[-1]["take"] != k or abs(spans[-1]["last"] - f) > 2:
                spans.append(dict(take=k, frame=f, at=n, time=round(records[k]["_pts"][f], 5)))
            spans[-1].update(last=f, end=n + 1)
        if updated and v["shot"] in ("s2_st16", "s2_st17"):
            # The assisted door move uses the panel from the earlier retained HallMatch01 take.
            frame = round(read(A / "HallMatch01/continuity.json")["sourceFrames"][3390 - 3272])
            spans.append(
                dict(
                    take="HallMatch01",
                    frame=frame,
                    last=round(read(A / "HallMatch01/continuity.json")["sourceFrames"][3417 - 3272]),
                    at=max(a, 4207),
                    end=min(b, 4283),
                    time=round(records["HallMatch01"]["_pts"][frame], 5),
                    layer="门扇",
                )
            )
        for span in spans:
            pts = records[span["take"]]["_pts"]
            assert 0 <= span["frame"] <= span["last"] < len(pts) - 1
            span["time"] = pts[span["frame"]]
            span["sourceEnd"] = pts[span["last"] + 1]
            assert 0 <= span["time"] < span["sourceEnd"]
        main = [span for span in spans if not span.get("layer")]
        assert [a] + [z["end"] for z in main] == [z["at"] for z in main] + [b]
        used = list(dict.fromkeys(s["take"] for s in spans))
        codes = {
            groups.get(v["shot"]),
            *(records[k]["code"] for k in used if records[k]["code"].startswith("g")),
        }
        if sid == "s1" and 41 <= a < 448:
            codes.add("g2")
        if sid == "s1" and 785 <= a and v["shot"] not in groups:
            codes.add(
                "g4"
                if a < 1265
                else "g5"
                if a < 1687
                else "g6"
                if a < 2271
                else "g7"
                if a < 2701
                else "g8"
            )
        more = history(records, sid, st, codes, used)
        notes = []
        if len(used) > 1 and not any(z.get("layer") for z in spans):
            notes.append("本镜剪自多条回片，可按剪入顺序切换来源。")
        if sid == "s2" and a < 3488 and b > 3272:
            notes.append("HallMatch01 按原声调过动作节奏，修过走廊边缘和门槛。")
        if v["shot"] == "s2_st7":
            notes.append("尾段用 R02 对齐背景，随后切到 R02 的表演。")
        if v["shot"] in ("s2_st16", "s2_st17"):
            notes.append("首领进门跨 ST16 和 ST17。请在「连续性检查」中打开「同一扇门」对照。")
            if updated:
                notes.append(
                    "G4 保留人物表演，HallMatch01 提供同一门扇开合的画面。调整了入门路线与取景。"
                )
        row = dict(
            scene=sid,
            id=st,
            title=v["title"].split(" · ", 2)[-1],
            detail=v.get("detail", ""),
            subtitle=v.get("subtitle", ""),
            start=a,
            end=b,
            spans=spans,
            used=used,
            other=more,
            notes=notes,
            clip=f"{j:03}.mp4",
            poster=f"{j:03}.jpg",
            photo=round(v["photoAt"] * 24),
        )
        assert (batch / row["clip"]).exists() and (batch / row["poster"]).exists()
        shots.append(row)
    assert shots[-1]["end"] == len(edl) and len(set((s["scene"], s["id"]) for s in shots)) == len(shots)
    missing = set(records) - {k for s in shots for k in s["used"] + s["other"]}
    assert not missing, missing
    return shots


def comparisons(d, shots, batch, updated):
    publish = checklist(updated)

    def act(value):
        focus = value if isinstance(value, int) else value[2]
        shot = next(s for s in shots if s["start"] <= focus < s["end"])
        a, b, title = shot["start"], shot["end"], shot["title"]
        clip = shot["clip"]
        if not isinstance(value, int):
            a, b, _, title = value
            clip = f"pair-{a}-{b}.mp4"
            if not (batch / clip).exists():
                ff(
                    "-ss",
                    f"{a / 24:.7f}",
                    "-i",
                    d["video"],
                    "-t",
                    f"{(b - a) / 24:.7f}",
                    "-c:v",
                    "libx264",
                    "-threads",
                    4,
                    "-preset",
                    "fast",
                    "-crf",
                    15,
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-movflags",
                    "+faststart",
                    batch / clip,
                )
            with av.open(str(batch / clip)) as c:
                assert c.streams.video[0].frames == b - a
        ids = [s["id"] for s in shots if s["start"] < b and s["end"] > a]
        poster = f"at-{focus}.jpg"
        return dict(
            shot=shot["id"],
            scene=shot["scene"],
            title=title,
            focus=focus,
            start=a,
            end=b,
            clip=clip,
            poster=poster,
            ids=ids,
        )

    checks = {
        scene: [
            dict(
                title=c[0],
                description=c[1],
                pair=[act(c[2]), act(c[3])],
                flag=c[4] if len(c) > 4 else "",
            )
            for c in group
        ]
        for scene, group in publish.items()
    }
    targets = {
        z["focus"]
        for group in checks.values()
        for c in group
        for z in c["pair"]
        if not (batch / z["poster"]).exists()
    }
    if targets:
        for n, pic in frames(d["video"], 0, max(targets) + 1):
            if n in targets:
                saveim(batch / f"at-{n}.jpg", pic, 95)
    return checks


def public_boards():
    proof = read(root / "boards.json")
    assert proof["board"] == H(P / "ep01_arc_v7/audio_preview.json")
    assert proof["audio"] == H(read(P / "ep01_arc_v7/audio_preview.json")["audio"])
    board = defaultdict(list)
    for row in proof["items"]:
        assert H(row["clip"]) == row["sha"] and Path(row["poster"]).is_file()
        board[row["shot"]].append(
            {k: row[k] for k in ("source", "label", "clip", "poster", "sha", "start", "end")}
        )
    return board


def backgrounds(rows, db):
    # Only backgrounds bound to selected visual sources. Preserve equal names
    # with different content, and collapse aliases only after SHA-256 comparison.
    bgs = {}
    for row in rows:
        for k in row["used"]:
            t = db[k]
            for j, r in enumerate(t["refs"]):
                if r["kind"] != "image" or not re.search(r"bg\d+|客栈.+廊|客栈门内", r["name"], re.I):
                    continue
                bg = bgs.setdefault(
                    r["sha"],
                    dict(
                        name=re.sub(r"^bg\d+_", "", r["name"]).replace("s3_st", "ST"),
                        take=k,
                        ref=j,
                        shots=[],
                        takes=[],
                    ),
                )
                if k not in bg["takes"]:
                    bg["takes"].append(k)
                if row["id"] not in bg["shots"]:
                    bg["shots"].append(row["id"])
    counts = Counter(bg["name"] for bg in bgs.values())
    serial = Counter()
    for bg in bgs.values():
        title = bg["name"]
        if counts[title] > 1:
            serial[title] += 1
            bg["name"] = title + " · " + str(serial[title])
    assert bgs
    return sorted(bgs.values(), key=lambda bg: -len(bg["shots"]))


def build(d, updated):
    assert H(d["video"]) == d["sha256"]
    batch = root / d["sha256"][:12]
    records = ingest()
    assert all(t["submit"] for t in records.values())
    assert len({t["submit"] for t in records.values()}) == len(records)
    shots = plan(d, records, batch, updated)
    boards = public_boards()
    for shot in shots:
        shot["previews"] = boards[shot["scene"] + "_" + shot["id"]]
        assert shot["previews"]
    checks = comparisons(d, shots, batch, updated)
    for t in records.values():
        del t["_pts"]
        # Credit a shot only when it was the sole target at submission.
        # Some retake manifests name one anchor for a longer performance.
        # The known ranges in "extra" take precedence over these anchors.
        code = t["code"]
        targets = t.get("keys", [])
        if re.fullmatch(r"st[1-9]\d*", code):
            t["singleShot"] = code
        elif code in extra:
            scene, start, end = extra[code]
            assert scene == t["scene"]
            if start == end:
                t["singleShot"] = f"st{start}"
        elif len(targets) == 1:
            assert targets[0].startswith(t["scene"] + "_st")
            t["singleShot"] = targets[0].split("_")[-1]
        else:
            assert re.fullmatch(r"g[1-9]\d*", code) or len(targets) > 1
    index = dict(
        schema=1,
        episode=E.as_posix(),
        name="仙剑奇侠传",
        title="第 1 集 · 三更之约",
        version="084" if updated else "082",
        sha=d["sha256"],
        film=(T if updated else O).as_posix(),
        scenes=[],
        fps=24,
        count=len(shots),
        takes=len(records),
    )
    for chapter in d["chapters"]:
        sid = chapter["id"]
        rows = [r for r in shots if r["scene"] == sid]
        db = {k: v for k, v in records.items() if v["scene"] == sid}
        unique = {k for r in rows for k in r["used"]}
        for k, v in db.items():
            v["usedIn"] = [r["id"] for r in rows if k in r["used"]]
            if v.get("singleShot"):
                assert any(
                    r["id"] == v["singleShot"] and k in r["used"] + r["other"] for r in rows
                ), (sid, k, v["singleShot"])
            if v.get("keys") and len(v["keys"]) > 1:
                v["sections"] = {
                    s.split("_")[-1]: text
                    for s, text in zip(v["keys"], v["paragraphs"])
                    if text in v["text"]
                }
            v.pop("paragraphs", None)
        title = chapter["title"].split(" · ", 1)[1]
        info = dict(
            id=sid,
            title=title,
            count=len(rows),
            takes=len(db),
            used=len(unique),
            start=rows[0]["start"],
            end=rows[-1]["end"],
        )
        index["scenes"].append(info)
        out = batch / (sid + ".json")
        data = dict(
            schema=1,
            id=sid,
            sha=d["sha256"],
            shots=rows,
            takes=db,
            checks=checks[sid],
            backgrounds=backgrounds(rows, db),
        )
        assert all(pic["scene"] == sid for check in checks[sid] for pic in check["pair"])
        payload = (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf8")
        tmp = out.with_suffix(".tmp")
        tmp.write_bytes(payload)
        tmp.replace(out)
        print(sid, len(rows), len(db), len(unique), len(payload), "bytes", flush=True)
        assert len(payload) < 2 * 1024 * 1024
    save(batch / "index.json", index)
    save(root / "index.json", index)
    print(
        "published", index["version"], len(shots), sum(len(c) for c in checks.values()), "comparisons"
    )


if __name__ == "__main__":
    updated = "--updated" in sys.argv
    build(read(T / "preview.json") if updated else base, updated)
