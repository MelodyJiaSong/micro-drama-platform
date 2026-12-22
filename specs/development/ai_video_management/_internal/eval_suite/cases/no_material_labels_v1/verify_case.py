"""核对第二个案例冻结材料，不执行评测或修改制作产物。"""
from pathlib import Path
import hashlib
import json
import subprocess


def main() -> None:
    root = next(path for path in Path(__file__).resolve().parents if (path / "AGENTS.md").is_file())
    fixture = root / "edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery/_internal/eval_cases/no_material_labels_v1"
    manifest = json.loads((fixture / "manifest.json").read_text(encoding="utf-8"))
    case = json.loads((fixture / "case.json").read_text(encoding="utf-8"))
    assert manifest["case_id"] == case["id"] == "no_material_labels_v1"
    for item in manifest["files"]:
        path = (fixture / item["path"]).resolve()
        assert path.is_relative_to(fixture.resolve()), item["path"]
        raw = path.read_bytes()
        assert len(raw) == item["size_bytes"], item["path"]
        assert hashlib.sha256(raw).hexdigest() == item["sha256"], item["path"]
    assert hashlib.sha256((fixture / case["video"]).read_bytes()).hexdigest() == case["source_video_sha256"] == manifest["source_video_sha256"]
    preview = json.loads((fixture / "preview.json").read_text(encoding="utf-8"))
    assert preview["video_sha256"] == case["source_video_sha256"]
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", str(fixture / case["video"])], text=True))
    metadata = case["video_metadata"]
    assert (probe["streams"][0]["width"], probe["streams"][0]["height"]) == (metadata["width"], metadata["height"])
    assert abs(float(probe["format"]["duration"]) - metadata["duration_seconds"]) < .1
    assert all(0 <= item["timestamp"] < metadata["duration_seconds"] and (fixture / item["frame"]).is_file() for item in case["negative_anchors"])
    assert {item["status"] for item in case["grading"]} == {"pass", "fail", "pending"}
    assert case["positive_reference"] is None
    print(f"OK: {case['id']} · {len(manifest['files'])} files · {len(case['negative_anchors'])} negative anchors · no eval executed")


if __name__ == "__main__":
    main()
