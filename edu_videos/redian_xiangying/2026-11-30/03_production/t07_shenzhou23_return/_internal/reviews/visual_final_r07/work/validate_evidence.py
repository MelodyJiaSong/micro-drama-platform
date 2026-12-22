from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path("edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return")
WORK = Path(__file__).resolve().parent
EXPECTED = {
    "zh": {"video": "28e7c836e099c38d9d833c45ce2c02021d4143891e6edb2e5f440ed1a437879f", "timeline": "24c50092a0b3b4d5b0d8b199f3ff9cb86996b3f34a1663d5da67afd67bc211b0", "srt": "9b749a8d5e3b29551b8c118718ad0104149cb7e536e752a476a706141ca25866", "duration": 86, "cues": 31, "s4_frames": 360, "real": 56},
    "en": {"video": "478ce96228c1fb9cfd4bbead2f751047ddf8da2cd3aeb6b7e3e1e67237654a43", "timeline": "f4eaced0b4c624c6f407677b1db308a12575af169d4bf29819800073d8068f3d", "srt": "21722c5560c5a1e16b401ed4193aa5c5766e330f5cfa0f64588092c8aa817281", "duration": 89, "cues": 43, "s4_frames": 420, "real": 59},
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    result = {}
    manifest = json.loads((WORK / "review_frames_manifest.json").read_text(encoding="utf-8"))
    for lang, expected in EXPECTED.items():
        summary = json.loads((WORK / f"{lang}_playback_summary.json").read_text(encoding="utf-8"))
        rows = [json.loads(line) for line in (WORK / f"{lang}_playback.jsonl").read_text(encoding="utf-8").splitlines()]
        final = summary["final"]
        assert summary["video"]["sha256"] == expected["video"]
        assert summary["timeline"]["sha256"] == expected["timeline"]
        assert summary["srt"]["sha256"] == expected["srt"]
        assert sha256(Path(summary["video"]["path"])) == expected["video"]
        assert final["ended"] and final["currentTime"] == expected["duration"]
        assert final["played"] == [[0, expected["duration"]]]
        assert final["playbackRate"] == 1 and not final["muted"] and final["volume"] == 1
        assert final["droppedVideoFrames"] == 0
        assert not [event for event in final["events"] if event["event"] in {"seeking", "seeked", "stalled", "waiting"}]
        assert all(row["playbackRate"] == 1 and not row["muted"] and row["volume"] == 1 for row in rows)
        assert all(not row["paused"] or row["ended"] for row in rows)
        assert all(right["currentTime"] >= left["currentTime"] for left, right in zip(rows, rows[1:]))
        assert len(summary["node_screenshots"]) == 7
        assert len(summary["cue_screenshots"]) == expected["cues"]
        for item in list(summary["node_screenshots"].values()) + list(summary["cue_screenshots"].values()):
            with Image.open(WORK / item["path"]) as image:
                assert image.size == (600, 1000)
        assert manifest[lang]["video_sha256"] == expected["video"]
        assert manifest[lang]["s4_frames"] == expected["s4_frames"]
        for target in manifest[lang]["targets"]:
            with Image.open(WORK / target["path"]) as image:
                assert image.size == (1080, 1920)
        timeline = json.loads(Path(summary["timeline"]["path"]).read_text(encoding="utf-8"))
        segments = timeline["segments"]
        ai = segments["s4"]["duration"] + segments["s5"]["duration"]
        real = segments["s1"]["duration"] + segments["s2"]["duration"] + segments["s3"]["duration"] - 3 + segments["s6"]["duration"] + segments["s7"]["duration"] - 2
        assert real == expected["real"] and ai == 25
        result[lang] = {
            "video_sha256": expected["video"],
            "timeline_sha256": expected["timeline"],
            "srt_sha256": expected["srt"],
            "played": final["played"],
            "ended": final["ended"],
            "seek_events": 0,
            "muted": final["muted"],
            "playbackRate": final["playbackRate"],
            "wall_duration_seconds": summary["wall_duration_seconds"],
            "presented_frames": final["frameCount"],
            "total_video_frames": final["totalVideoFrames"],
            "dropped_frames": final["droppedVideoFrames"],
            "samples": len(rows),
            "node_screenshots": 7,
            "cue_screenshots": expected["cues"],
            "s4_frames_reviewed": expected["s4_frames"],
            "media_seconds": {"real_video": real, "ai_video": ai, "static_or_frozen": 5, "total": real + ai + 5, "longest_static_subject": 3},
        }
    (WORK / "evidence_validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
