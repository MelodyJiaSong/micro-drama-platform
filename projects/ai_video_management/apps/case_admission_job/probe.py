"""Legacy inventory report support. Never prepare an agent workspace."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from libs.infrastructure.readers.case_admission__reader import (
    CaseAdmission, PACKS, fingerprint, load_catalog, read_object,
)

REPO = Path(__file__).resolve().parents[4]
ROSTER = Path(".agents/references/project/review_roster.json")
RULES = ("P2", "P3")
TASK = "仅对所给的一幅调度图执行以上审查中可从单帧观察的道具部分。先列出画面中可携带的道具，按外观分类。每类给出名称、数量和每件物品内部的代表点（原图像素，左上为原点），记录可见异常。不要假设剧情或期望数量，不给通过结论。只返回 JSON，格式为 {\"objects\":[{\"name\":\"…\",\"count\":整数或null,\"points\":[[x,y],…]}],\"observation\":\"…\"}。不确定时用 null。"


def save(path, data):
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def source_prompt(roster):
    law = roster["laws"]["physics"]
    checks = [r for r in law["rubric"] if r["id"] in RULES]
    if "physics" not in roster["stages"]["pregen"]["laws"] or len(checks) != len(RULES):
        raise ValueError("出片前物理审查项已变更，请复核测量范围")
    return "\n".join([law["what"], law["checks"], *law["method"],
                      *(r["question"] for r in checks), TASK])


def prepare():
    raise SystemExit("TC-0019 已下架，共享目录派发已关闭。仅可查阅历史报告。")


def record(base):
    if not any(r["id"] == "TC-0019" for r in load_catalog(CaseAdmission(REPO).registry)["cases"]):
        raise SystemExit("TC-0019 已下架，只能查阅历史报告。")
    from libs.application.commands.eval_suite__command import EvalSuiteCommand
    from libs.domain.value_objects import observation_grade__valueobject as grading
    from libs.infrastructure.readers.eval_suite__reader import EvalSuiteReader
    from libs.infrastructure.writers.eval_suite__writer import EvalSuiteWriter

    reader = EvalSuiteReader(REPO)
    command = EvalSuiteCommand(reader, EvalSuiteWriter(REPO))
    workspace = reader.workspace()
    target = next(t for t in workspace["targets"] if t["id"] == "physics-inventory-v2")
    params = target["parameters"]
    state = read_object(base / "session.json")
    policy = CaseAdmission(REPO)
    catalog = load_catalog(policy.registry)
    row = next(r for r in catalog["cases"] if r["id"] == state["case"])
    if (row["seal"] != state["seal"] or state["roster"] != fingerprint(REPO / ROSTER)
            or state["roster"] != params["roster"] or params["grading"] != fingerprint(Path(grading.__file__))
            or state["prompt"] != sha256(target["prompt"].encode()).hexdigest()):
        raise ValueError("审查范围、评分实现或样本版本已改变")
    raw = {}
    for side in ("before", "after"):
        item = state["samples"][side]
        folder = base / item["folder"]
        if (folder.resolve().parent != base.resolve() or fingerprint(folder / "image.png") != item["image"]
                or item["image"] != params["images"][side] or
                (folder / "task.txt").read_text(encoding="utf8") != target["prompt"]):
            raise ValueError("盲审材料与目标不匹配")
        raw[side] = read_object(folder / "response.json")
    ref = read_object(REPO / PACKS / row["dataset"] / "reference.json")
    evidence, samples = grading.count_observations(raw, ref)
    result = grading.assess(row["policy"], evidence)
    trace = {"seal": row["seal"], "roster": state["roster"], "observations": raw}
    output = json.dumps({k: v["accepted"] for k, v in samples.items()}, sort_keys=True)
    run = command.create("TC-0019 · 道具守恒盲测", row["dataset"], target["id"], "regression",
                         1, 1, workspace["revision"])
    command.submit(run["id"], run["revision"], [dict(trial_id=run["trials"][0]["id"],
                   output=output, trace=json.dumps(trace, ensure_ascii=False), artifacts=[],
                   latency_ms=None, cost=None, error="")])
    print(run["id"], json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, help="已获得两份独立 response.json 的盲审目录")
    args = parser.parse_args()
    if args.record:
        record(args.record)
    else:
        prepare()
