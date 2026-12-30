"""Build the full source register without using release order as a proxy for usage."""

from __future__ import annotations

import shutil
from functools import lru_cache
from pathlib import Path

from series_files import (
    CACHE,
    ROOT,
    E,
    I,
    P,
    read,
    sha,
    submission_times,
    verified_credits,
    write,
)

H = lru_cache(None)(sha)
DOCS = {
    "film108": "ep03_grove_native108",
    "film109": "ep03_grove_final109",
    "double110": "ep03_grove_final110",
    "wind111": "ep03_grove_final111",
    "lotus_take115": "ep03_lotus_take115",
    "lotus_take126": "ep03_lotus_pass125",
    "lotus_take128": "ep03_lotus_photo127",
    "lotus_trial132": "ep03_lotus_trial132",
    "lotus_retake133": "ep03_lotus_take133",
}
STAGES = [
    E / "_internal/market_720",
    E / "_internal/market_review/recut",
    E / "_internal/market_review/recut/r15",
    E / "_internal/market_review/recut/finish",
    I / "battle",
    I / "drama",
    I / "production45",
    I / "rim/harbour",
    I / "rim/film",
    I / "reed5/production",
]


@lru_cache(None)
def preview(name, audio=False):
    return read(P / name / ("audio_preview.json" if audio else "preview.json"))


def shot_key(item):
    return item["chapter"] + "_" + item["shot"].split("_")[-1]


def originals(record):
    f = Path(record["receipt"])
    report = read(f)
    if f.name == "generation.json":
        name = report["key"]
        _, scene, code = name.split("_")
        (stage,) = [
            folder
            for folder in STAGES
            if (folder / "staging" / name / report["video"]).is_file()
        ]
        family = "crossing" if int(scene[1:]) <= 30 else "landfall"
        planned = []
        if code.startswith("st"):
            planned = [code]
        elif (stage / "timeline.json").is_file():
            g = read(stage / "timeline.json")[name]
            assert g["seconds"] == report["duration_s"]
            planned = g["shots"]
        elif stage == I / "production45":
            g = read(stage / "timing.json")["groups"][name]
            planned = g["shots"]
        elif stage == I / "rim/harbour":
            planned = read(stage / "proposal.json")[name]["goal"]["shots"]
        elif stage == I / "rim/film" and scene != "s30":
            family = "screen"
        elif stage == I / "reed5/production":
            family = "guard"
        else:
            assert scene == "s30" and stage == I / "rim/film"
        ledger = stage / "ledger" / (name + ".json")
        if ledger.is_file():
            entry = read(ledger)
            if entry.get("sid") == report["submit_id"] and entry.get("sha"):
                assert entry["sha"] == record["sha"], name
        return {
            "code": code,
            "group": name,
            "generatedSeconds": report["duration_s"],
            "credits": report["credits"],
            "model": report["model"],
            "promptPath": f.with_name("prompt.txt").as_posix(),
            "refs": [
                {
                    "path": r["src"],
                    "name": r["key"],
                    "tag": r["tag"],
                    "kind": r["kind"],
                    "role": r["role"],
                    "sha": r["sha256"],
                }
                for r in report["refs"]
            ],
            # The submission plan, not the filename, owns the debit. Two
            # production groups explicitly requested just one shot.
            "singleShot": planned[0].split("_")[-1] if len(planned) == 1 else None,
            "family": family,
            "keys": [scene + "_" + s.split("_")[-1] for s in planned],
        }
    batch, code = f.parent.parent.name, f.parent.name
    receipt = read(f.parent / "receipt.json")
    receipt = receipt.get("receipt", receipt)
    assert receipt["submit_id"] == report.get("sid", report.get("id"))
    if batch == "oval6":
        g = read(f.parent / "trial.json")
        return {
            "code": "林战远景",
            "group": code,
            "generatedSeconds": g["duration"],
            "credits": report["credits"],
            "model": g["model"],
            "promptPath": f.with_name("prompt.txt").as_posix(),
            "refs": [
                {
                    "path": r["upload"],
                    "name": Path(r["source"]).stem,
                    "tag": r["tag"],
                    "kind": r["kind"],
                    "role": "林战走位参考",
                    "sha": r["sha256"],
                }
                for r in g["refs"]
            ],
            "family": "wide",
            "keys": [shot_key(x) for x in preview("ep03_grove_wide_take")["items"]],
        }
    doc = preview(DOCS[batch])
    (g,) = [x for x in doc["seedance"]["groups"] if x["id"] == code]
    if (f.parent / "manifest.json").exists():
        src = read(f.parent / "manifest.json")
        assert src["promptSha256"] == g["promptSha256"], code
        g = src
    assert (
        H(g["promptPath"])
        == g["promptSha256"]
        == report.get("prompt", g["promptSha256"])
    ), code
    assert report.get("seconds", g["seconds"]) == g["seconds"]
    assert report.get("credits", receipt["credit_count"]) == receipt["credit_count"]
    if report.get("originalInputs"):
        assert [r["sha256"] for r in g["inputs"]] == report["originalInputs"]
    # The trial has three chapters headed A, B and C. It tests a single physical shot.
    if batch == "lotus_trial132":
        assert doc["items"][g["shots"][0]["item"] - 1]["shot"] == "st17"
        keys = ["s34_st17"]
    else:
        keys = [shot_key(doc["items"][s["item"] - 1]) for s in g["shots"]]
    return {
        "code": code,
        "group": code,
        "generatedSeconds": g["seconds"],
        "credits": receipt["credit_count"],
        "model": doc["seedance"].get("model", "Seedance 2.5"),
        "promptPath": g["promptPath"],
        "refs": [
            {
                "path": r["path"],
                "name": r.get("name") or r["tag"],
                "tag": r["tag"],
                "kind": r["kind"],
                "role": r.get("role", ""),
                "sha": r["sha256"],
            }
            for r in g["inputs"]
        ],
        "family": "current",
        "keys": keys,
        "sections": {
            key.split("_")[-1]: s["text"]
            for key, s in zip(keys, g["shots"])
            if s.get("text")
        },
        "singleShot": keys[0].split("_")[-1] if len(keys) == 1 else None,
    }


def register():
    result = {}
    stamps = submission_times()
    for sid, record in read(CACHE / "sources.json").items():
        r = originals(record)
        width, height, fps, frames, duration = record["meta"]
        assert (
            type(r["generatedSeconds"]) is int
            and abs(duration - r["generatedSeconds"]) < 0.12
        ), (r["code"], duration)
        verified_credits(sid, r["credits"])
        path = Path(r["promptPath"])
        r.update(
            id=sid[:8],
            submit=sid,
            recorded=stamps[sid],
            text=path.read_text(encoding="utf-8-sig").strip(),
            promptSha=H(path),
            video=record["file"],
            videoSha=record["sha"],
            rawPoster=(ROOT / "original_frames" / (record["sha"] + ".jpg")).as_posix(),
            rawPosterSha=record["poster"],
            width=int(width),
            height=int(height),
            fps=fps,
            frames=int(frames),
            duration=duration,
            usedIn=[],
        )
        assert sid[:8] not in result and r["text"] and r["refs"]
        result[sid[:8]] = {k: v for k, v in r.items() if v is not None}
    return result


def collect():
    data = register()
    root = ROOT / "inputs"
    archives = read(I / "hall084/archived_inputs.json")
    if (ROOT / "series_archives.json").exists():
        archives.update(read(ROOT / "series_archives.json"))
    missing = {}
    available = {}
    for r in data.values():
        for ref in r["refs"]:
            digest = ref["sha"]
            path = Path(ref["path"])
            target = root / (digest + path.suffix.lower())
            current = path.is_file() and H(path) == digest
            if not target.exists():
                origin = path if current else Path(archives.get(digest, ""))
                if not origin.is_file() or H(origin) != digest:
                    missing[digest] = ref["path"]
                    continue
                shutil.copyfile(origin, target)
            assert H(target) == digest
            if not current and digest in archives:
                ref["archive"] = archives[digest]
            ref["snapshot"] = target.as_posix()
            available[digest] = target.as_posix()
    write(CACHE / "missing.json", missing)
    write(CACHE / "registry.json", data)
    print(
        "原片",
        len(data),
        "原始输入",
        len(available),
        "待追溯",
        len(missing),
        flush=True,
    )
    return data


if __name__ == "__main__":
    collect()
