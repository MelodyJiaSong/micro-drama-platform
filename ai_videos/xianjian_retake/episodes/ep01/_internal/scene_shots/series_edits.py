"""Bind each picture interval to its actual submit ID. All intervals are half-open."""

from __future__ import annotations

from collections import Counter, defaultdict

from series_files import CACHE, FILMS, E, I, P, read, sha, write
from series_takes import preview, shot_key


def bounds(item):
    return round(item["t"] * 24), round(item["end"] * 24)


def bind(ledger, family):
    paths = {v["video"]: k for k, v in ledger.items()}
    by_prompt = defaultdict(list)
    for k, v in ledger.items():
        by_prompt[v["promptSha"]].append(k)
    if family.startswith("ep03_lotus_take") or family == "ep03_grove_final111":
        doc = preview(family)
        owners = {}
        for g in doc["seedance"]["groups"]:
            (k,) = by_prompt[g["promptSha256"]]
            assert (
                ledger[k]["code"] == g["id"]
                and ledger[k]["generatedSeconds"] == g["seconds"]
            )
            for s in g["shots"]:
                i = s["item"] - 1
                assert i not in owners
                owners[i] = k
        for i, item in enumerate(doc["items"]):
            yield (*bounds(item), owners[i])
        return
    if family == "ep03_grove_screen":
        doc = read(I / "rim/film/cut/edit/timeline.json")
        for t in doc["entries"].values():
            yield (*bounds(t), paths[t["source"]])
        return
    if family == "ep03_grove_guard_cut":
        offset = 0
        for part in ["pre", "fight", "post"]:
            doc = read(I / "reed5/production/edit" / (part + ".json"))
            for t in doc.values():
                k = t["src"]
                assert ledger[k]["videoSha"] == t["sha"], (part, k)
                yield (offset + t["start"], offset + t["stop"], k)
            offset += max(t["stop"] for t in doc.values())
        return
    # Original two-part conform. The second episode was then extended at the pier.
    ly = read(P / "ep03_ly45_finish/_internal/edit.json")
    split = read(P / family / "_internal/edit.json")["sourceRanges"]
    assert split[-1]["source"] == ly["sha"]
    checked = {}
    for c in ly["checks"]:
        k = paths[c["file"]]
        assert ledger[k]["videoSha"] == c["digest"]
        checked[c["key"]] = k
    if family == "ep03_landfall":
        for t in ly["shots"]:
            if t["frame"] >= split[0]["fromFrame"]:
                k = checked.get(t["src"]) or paths[t["src"]]
                # Finishing notes override the initial assembly, including the
                # cropped flashback from S23 which replaced S35 ST18.
                start = t["frame"]
                offset = split[0]["fromFrame"]
                for a, n, file, *_ in sorted(ly["changes"]):
                    if a < t["stop"] and a + n > start and paths[file] != k:
                        if start < a:
                            yield start - offset, a - offset, k
                        end = min(a + n, t["stop"])
                        yield max(start, a) - offset, end - offset, paths[file]
                        start = end
                if start < t["stop"]:
                    yield start - offset, t["stop"] - offset, k
        return
    assert family == "ep02_crossing"
    market = E / "_internal/market_review/recut/touch17"
    assert split[0]["source"] == read(market / "boundaries.json")["movie"]
    timeline = read(market / "edit.json")
    for c in timeline["clips"]:
        k = paths[c["path"]]
        assert ledger[k]["videoSha"] == c["sha"]
        yield c["at"], c["at"] + c["count"], k
        for b in timeline["bridges"]:
            if "style" not in b:
                continue
            if b["at"] == c["at"] and b["first"] < c["at"]:
                yield b["first"], c["at"], k
            if b["at"] == c["at"] + c["count"] and b["stop"] > b["at"]:
                yield b["at"], b["stop"], k
    timing = read(I / "production45/timing.json")["edit"]
    for index, source in enumerate(timing[:29]):
        if index and source["keep"]["blend"]:
            start = split[-1]["timeline"] + source["first"]
            yield (
                start,
                start + source["keep"]["blend"],
                paths[timing[index - 1]["keep"]["path"]],
            )
    for t in ly["shots"]:
        if t["frame"] + split[-1]["timeline"] >= 8717:
            break
        yield (
            t["frame"] + split[-1]["timeline"],
            t["stop"] + split[-1]["timeline"],
            checked.get(t["src"]) or paths[t["src"]],
        )
    # ferrypatch.py keeps 45 and 33 frames of the packing take around a cropped
    # 94-frame memory of the boatman, originally filmed in S18.
    (flash,) = [k for k, v in ledger.items() if v["group"] == "ep1_s18_g3"]
    yield 8717, 8762, checked["ep1_s27_st9"]
    yield 8762, 8856, flash
    yield 8856, 8889, checked["ep1_s27_st9"]
    # The final harbour splice replaces 438 frames and then changes the plea.
    # Verify the new delivery and the two specific recorded harbour takes.
    doc = read(I / "rim/rescue/cut/timing.json")
    assert doc["frames"] == 10282 and doc["start"] == 9327
    assert (
        read(I / "rim/rescue/cut/publish.json")["sha256"] == preview(family)["sha256"]
    )
    yield 8889, 9121, "86ef8abf"
    yield 9121, doc["start"], "87e8a201"
    tail = doc["start"] + doc["trim"][1] - doc["trim"][0]
    yield doc["start"], tail, paths[doc["source"]]
    for t in ly["shots"]:
        if 3168 <= t["frame"] < 3591:
            yield tail + t["frame"] - 3168, tail + t["stop"] - 3168, paths[t["src"]]
    start = tail + timing[34]["first"] - 3168
    yield start, start + timing[34]["keep"]["blend"], paths[timing[33]["keep"]["path"]]


def picture_edits(ledger, family):
    doc = preview(family)
    count = round(doc["duration"] * 24)
    clips = sorted(bind(ledger, family))
    assert min(c[0] for c in clips) == 0 and max(c[1] for c in clips) == count
    matches = None
    if family in FILMS:
        audit = read(CACHE / (family + ".json"))
        assert doc["sha256"] == audit["film"] and len(audit["frames"]) == count
        assert all(
            ledger[s]["videoSha"] == digest for s, digest in audit["sources"].items()
        )
        matches = audit["frames"]
    else:
        assert sha(doc["video"]) == doc["sha256"]
    rows = []
    cursor = 0
    for item in doc["items"]:
        start, end = bounds(item)
        assert cursor == start < end, (family, start, cursor)
        ranges = []
        for a, b, k in clips:
            if a < end and b > start:
                assert k in ledger
                left, right = max(start, a), min(end, b)
                assert left <= cursor, (family, left, cursor)
                ranges.append({"start": left, "end": right, "take": k})
                cursor = max(cursor, right)
        assert cursor == end
        actual = {r["take"] for r in ranges}
        if matches:
            # A crop or dissolve may reduce the visual signal. It must never
            # select a source by itself or override an authenticated edit record.
            confident = Counter(
                s
                for s, f, score, alt, second in matches[start:end]
                if score >= 0.91 and score - second >= 0.10
            )
            assert not (set(confident) - actual), (
                family,
                shot_key(item),
                confident,
                actual,
            )
        rows.append(
            {"key": shot_key(item), "start": start, "end": end, "ranges": ranges}
        )
    assert cursor == count
    print(
        family, len(rows), count, "帧", len({c[2] for c in clips}), "条原片", flush=True
    )
    return rows


if __name__ == "__main__":
    data = read(CACHE / "registry.json")
    write(CACHE / "edits.json", {name: picture_edits(data, name) for name in FILMS})
