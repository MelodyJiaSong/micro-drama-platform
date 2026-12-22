"""复核 v3 成片帧、拍前输入、盲审白名单与独立评分依据，不重跑审查。"""
from hashlib import sha256
import json
from pathlib import Path

import cv2
import numpy as np


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf8"))


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def main() -> None:
    cases = Path(__file__).resolve().parent
    root = next(p for p in cases.parents if (p / "AGENTS.md").is_file())
    workspace = read(cases.parent / "workspace.json")
    preview = root / "ai_videos/xianjian_retake/episodes/ep01/previews/s1_cut_v3"
    edl = read(preview / "_internal/edl.json")
    video = preview / "mutoujian.mp4"
    movie_hash = digest(video)
    cap = cv2.VideoCapture(str(video))
    for shot, version in (("st2", 2), ("st13", 1)):
        case = cases / f"{shot}_v{version}"
        rule = read(case / "rubric.json")
        frame = root / rule["frame"]
        oracle = frame.with_name("case.json")
        gold = read(oracle)
        dataset, = [x for x in workspace["datasets"] if x["id"] == case.name]
        trial, = dataset["cases"]
        assert digest(oracle) in trial["reference"] and trial["id"] == rule["case_id"]
        assert sum(d["weight"] for d in rule["dimensions"]) == 100
        expected = {"absence", "path", "occlusion"} if shot == "st2" else {"shape", "alignment", "cause"}
        if shot == "st2":
            expected.add("control")
        assert {d["id"] for d in rule["dimensions"] if d["critical"]} == expected | {"severity"}
        assert gold["source_sha256"] == movie_hash and gold["fps"] == edl["fps"]
        row, = [x for x in edl["picture"] if x["shot"] == shot]
        assert digest(frame) == rule["frame_sha256"] == gold["sha256"]
        context = root / gold["context"]
        for file, n in [(frame, gold["frame_number"]), (context, gold["context_frame"])]:
            if n is None:
                refs = read((root / row["source"]).parent / "generation.json")["refs"]
                assert any(ref["sha256"] == digest(file) for ref in refs)
            else:
                assert row["start"] <= n / edl["fps"] < row["end"]
                cap.set(cv2.CAP_PROP_POS_FRAMES, n)
                ok, actual = cap.read()
                assert ok and np.array_equal(actual, cv2.imread(str(file)))
        materials = [gold["context"], gold["frame"]]
        if shot == "st2":
            public = root / "ai_videos/_internal/eval_cases" / case.name
            pair = read(public / "case.json")
            source = read(case / "contrast_source.json")
            context = public / pair["context"]
            assert digest(public / "case.json") in trial["reference"]
            assert digest(root / source["file"]) == source["sha256"]
            assert pair["context_frame"] == source["frame"]
            control = cv2.VideoCapture(str(root / source["file"]))
            control.set(cv2.CAP_PROP_POS_FRAMES, source["frame"])
            ok, pixels = control.read()
            control.release()
            assert ok and np.array_equal(pixels, cv2.imread(str(context)))
            assert digest(context) == pair["context_sha256"] != digest(frame)
            assert digest(public / pair["frame"]) == digest(frame)
            materials = [p.relative_to(root).as_posix() for p in (context, public / pair["frame"])]
            assert read(case / "runner_inputs/review.json") == read(public / "definition/runner_inputs/review.json")
        for path in (case / "runner_inputs").glob("*.json"):
            data = read(path)
            target, = [t for t in workspace["targets"] if t["version"] == digest(path)]
            assert json.loads(target["prompt"]) == data
            assert data["permitted_materials"] == materials
            assert data["sha256"] == [digest(context), digest(frame)]
            assert gold["observed"] not in target["prompt"]
        print(shot, "OK")
    cap.release()


if __name__ == "__main__":
    main()
