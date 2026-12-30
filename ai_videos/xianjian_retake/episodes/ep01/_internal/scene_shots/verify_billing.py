"""Reconcile every published shot, across edits, against the original successful service responses."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone

from series_files import (
    CACHE,
    ROOT,
    D,
    read,
    service_receipts,
    submission_times,
    verified_credits,
    write,
)


def submitted(t):
    dt = datetime.fromisoformat(t["recorded"])
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone(timedelta(hours=8)))
    return dt.timestamp(), t["submit"]


def pages():
    index = read(ROOT / "index.json")
    for item in index["scenes"]:
        path = ROOT / index["sha"][:12] / (item["id"] + ".json")
        p = read(path)
        assert index["sha"] == p["sha"] and item["count"] == len(p["shots"])
        yield (
            "ep01",
            p["id"],
            p["takes"],
            [{"id": index["version"], "shots": p["shots"]}],
        )
    for item in read(ROOT / "series.json")["scenes"]:
        p = read(ROOT / "series" / (item["part"] + "_" + item["id"] + ".json"))
        assert item["revision"] == p["revision"] and item["count"] == len(
            p["variants"][0]["shots"]
        )
        yield p["part"], p["id"], p["takes"], p["variants"]


def verify_billing():
    receipts, failed = service_receipts()
    stamps = submission_times()
    nav = read(D / "2_世界观人设/_internal/review_navigation.json")
    menu = {(s.get("part", "ep01"), s["id"]) for s in nav["shotScenes"]}
    checked, unique, owners, by_shot = set(), {}, {}, {}
    primary, variants, rows = {}, 0, 0
    for part, scene, takes, editions in pages():
        checked.add((part, scene))
        for t in takes.values():
            sid = t["submit"]
            verified_credits(sid, t["credits"])
            assert (
                t["recorded"] == stamps[sid]
                and type(t["generatedSeconds"]) is int
                and t["generatedSeconds"] > 0
            )
            identity = (
                t["generatedSeconds"],
                t["videoSha"],
                t["promptSha"],
                t["credits"],
            )
            assert unique.setdefault(sid, identity) == identity, sid
            if t.get("singleShot") and t["credits"] > 0:
                key = (part, scene, t["singleShot"])
                assert owners.setdefault(sid, key) == key, (sid, key)
        for i, edition in enumerate(editions):
            variants += 1
            for shot in edition["shots"]:
                rows += 1
                key = (part, scene, shot["id"])
                choices = {
                    takes[k]["submit"]: takes[k] for k in shot["used"] + shot["other"]
                }
                billed = sorted(
                    [
                        t
                        for t in choices.values()
                        if t.get("singleShot") == shot["id"] and t["credits"] > 0
                    ],
                    key=submitted,
                )
                history = [t["submit"] for t in billed]
                assert by_shot.setdefault(key, history) == history, (key, edition["id"])
                if i == 0:
                    assert key not in primary
                    primary[key] = history
    assert menu == checked, sorted(menu ^ checked)
    assert set(receipts) == set(unique), sorted(set(receipts) ^ set(unique))
    assert not set(failed) & set(unique)
    # There is a single payer even when a shot appears twice, is excluded in a
    # particular edit, or its video is also used in another scene.
    assert {k for v in by_shot.values() for k in v} == set(owners)
    assert sum(map(len, by_shot.values())) == len(owners)
    assert {k for v in primary.values() for k in v} == set(owners)
    counts = Counter(map(len, primary.values()))
    display = {
        "pages": len(checked),
        "defaultRows": len(primary),
        "versions": variants,
        "rows": rows,
        "shotsWithHistory": len(by_shot),
        "uniqueSuccesses": len(unique),
        "excludedFailed": len(failed),
        "chargedVideos": sum(c > 0 for c in receipts.values()),
        "totalCredits": sum(receipts.values()),
        "shotDebits": len(owners),
        "shotCredits": sum(receipts[s] for s in owners),
        "histogram": dict(sorted(counts.items())),
        "highest": ["/".join(k) for k, v in primary.items() if len(v) == max(counts)],
    }
    write(
        CACHE / "shot_receipts.json",
        {
            "receipts": {"/".join(k): v for k, v in by_shot.items() if v},
            "failed": sorted(failed),
            "totals": display,
        },
    )
    print(display)
    return display


if __name__ == "__main__":
    verify_billing()
