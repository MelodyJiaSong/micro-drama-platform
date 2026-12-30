"""Enumerate exact EP01 render receipts, including retakes filed outside scenes/."""

from functools import lru_cache

from ...scene_shots.series_files import submission_times, verified_credits
from .segments import E, I, P, d, read, sha

H = lru_cache(None)(sha)
more = [
    ("inn053", "ep01_inn053_inputs"),
    ("inn056", "ep01_inn056_inputs"),
    ("inn067", "ep01_inn067_inputs"),
    ("inn070", "ep01_inn070_bg"),
    ("hall075", "ep01_hall074"),
    ("hall082", "ep01_hall080"),
    ("hall085", "ep01_hall085"),
]


def documents():
    for seg in d["chapters"]:
        sid = seg["id"]
        for p in sorted((E / "scenes" / sid).glob("*/*/renders/*/generation.json")):
            g = read(p)
            yield {
                "id": g["submit_id"][:8],
                "code": g["key"].split("_")[-1],
                "scene": sid,
                "group": g["key"],
                "video": (p.parent / g["video"]).as_posix(),
                "manifest": p.as_posix(),
                "promptPath": (p.parent / "prompt.txt").as_posix(),
                "submit": g["submit_id"],
                "generatedSeconds": g["duration_s"],
                "credits": verified_credits(g["submit_id"], g["credits"]),
                "model": g.get("model", ""),
                "recorded": submission_times()[g["submit_id"]],
                "resolution": g.get("resolution", ""),
                "refs": [
                    {
                        "tag": i["tag"],
                        "name": i.get("key", ""),
                        "kind": i["kind"],
                        "role": i["role"],
                        "path": i["src"],
                        "sha": i["sha256"],
                    }
                    for i in g["refs"]
                ],
            }
    for folder, name in more:
        p = P / name / "audio_preview.json"
        x = read(p)
        meta = x["seedance"]
        for g in meta["groups"]:
            k = g["id"]
            record = I / folder / k / "video.json"
            info = read(record)
            f = record.parent / "original.mp4"
            assert H(g["promptPath"]) == g["promptSha256"]
            assert H(f) == info["sha"]
            doc = [x["items"][item["item"] - 1] for item in g["shots"]]
            keys = [item.get("key") or item["shot"] for item in doc]
            yield {
                "id": k,
                "code": k,
                "scene": doc[0]["chapter"],
                "group": k,
                "video": f.as_posix(),
                "manifest": p.as_posix(),
                "promptPath": g["promptPath"],
                "submit": info["sid"],
                "generatedSeconds": g["seconds"],
                "credits": verified_credits(info["sid"], info["credits"]),
                "model": meta.get("model", "Seedance 2.5"),
                "recorded": submission_times()[info["sid"]],
                "resolution": meta.get("resolution", "720p"),
                "keys": keys,
                "paragraphs": [s["text"] for s in g["shots"]],
                "refs": [
                    {
                        "tag": i["tag"],
                        "name": i["name"],
                        "kind": i["kind"],
                        "role": i["role"],
                        "path": i["path"],
                        "sha": i["sha256"],
                    }
                    for i in g["inputs"]
                ],
            }
