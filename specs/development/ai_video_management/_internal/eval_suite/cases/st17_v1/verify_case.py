"""只核对冻结输入、规则与评分绑定，语义命中由独立盲审后对照原文判断。"""
import hashlib
import json
from pathlib import Path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    case = Path(__file__).resolve().parent
    root = next(p for p in case.parents if (p / "AGENTS.md").is_file())
    workspace = json.loads((case.parents[1] / "workspace.json").read_text(encoding="utf8"))
    dataset, = [d for d in workspace["datasets"] if d["id"] == case.name]
    trial, = dataset["cases"]
    target, = [t for t in workspace["targets"] if t["id"] == "st17-physics-v8"]
    runner = case / "runner_inputs/review.json"
    data = json.loads(runner.read_text(encoding="utf8"))
    assert runner.relative_to(root).as_posix() in trial["input"]
    assert trial["grader_ids"] == ["visual-detection"] and trial["split"] == "regression"
    assert target["parameters"]["eval_task"] == "detection"
    assert digest(runner) == target["parameters"]["task_sha256"] == target["version"]
    assert json.loads(target["prompt"]) == data
    assert data["shot"]["id"] == "st17" and data["law"] == "physics"
    assert [item["id"] for item in data["review"]["must"]] == [f"P{i}" for i in range(1, 11)]
    frame, = data["permitted_materials"]
    oracle = (root / frame).with_name("case.json")
    gold = json.loads(oracle.read_text(encoding="utf8"))
    assert gold["frame"] == frame and gold["id"] == dataset["id"]
    assert digest(root / frame) == data["sha256"] == gold["sha256"] == target["parameters"]["frame_sha256"]
    assert digest(oracle) in trial["reference"]
    for key in ("hit", "partial", "miss", "unknown"):
        assert gold[key] in trial["reference"]
        assert gold[key] not in target["prompt"] + trial["input"]
    print("OK · ST17 冻结首帧、盲审输入、评分依据一致。未重新执行审稿。")


if __name__ == "__main__":
    main()
