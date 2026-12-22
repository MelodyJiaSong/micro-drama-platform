"""Replay historical image responses as unverified diagnostics only."""
import argparse
import json
from pathlib import Path

from apps.case_admission_job.probe import REPO
from libs.application.commands.eval_suite__command import EvalSuiteCommand
from libs.domain.value_objects import image_inventory__valueobject as inventory
from libs.domain.value_objects import observation_grade__valueobject as grading
from libs.infrastructure.readers.case_admission__reader import (
    CaseAdmission, PACKS, fingerprint, load_catalog, read_object,
)
from libs.infrastructure.readers.eval_suite__reader import EvalSuiteReader
from libs.infrastructure.writers.eval_suite__writer import EvalSuiteWriter

STAGES = ("kind", "people")


def inputs(workspace, rows):
    images = {}
    for row in rows:
        name = row["dataset"]
        folder = REPO / PACKS / name
        target = next(t for t in workspace["targets"] if t["id"] == "inventory-" + name)
        params = target["parameters"]
        ref = read_object(folder / "reference.json")
        for side in inventory.SIDES:
            for i, frame in enumerate(ref[side]):
                src = frame["file"]
                images[row["id"], side, i] = dict(id=row["id"], side=side, index=i,
                                                  source=src, sha256=fingerprint(folder / src))
        hashes = {v["source"]: v["sha256"] for v in images.values() if v["id"] == row["id"]}
        if (params["images"] != hashes or params["image_use"] != ref["use"]
                or params["grading"] != fingerprint(Path(inventory.__file__))
                or params["decision"] != fingerprint(Path(grading.__file__))):
            raise ValueError("输入、用途或计分程序已变更")
    return images


def responses(base, images, prompt):
    manifest = read_object(base / "manifest.json")
    if len(manifest) != len(images) or {(v["id"], v["side"], v["index"]): v for v in manifest.values()} != images:
        raise ValueError("匿名图片清单与样本不符")
    responses = {}
    for stage, task in zip(STAGES, prompt.splitlines(), strict=True):
        folder = base / stage
        answers = read_object(folder / "response.json")
        if (answers.keys() != manifest.keys() or (folder / "task.txt").read_text(encoding="utf8") != task
                or any(Path(k).name != k or fingerprint(folder / k) != v["sha256"] for k, v in manifest.items())):
            raise ValueError("盲审任务、图片或答案不匹配")
        responses[stage] = answers
    raw = {}
    for token, item in manifest.items():
        counts = responses["people"][token]
        if not isinstance(counts, dict) or "image_kind" in counts:
            raise ValueError("计数阶段不可改写类型")
        # The current empty-plate check needs counts only. Older sessions may include colors.
        raw[item["id"], item["side"], item["index"]] = {"colors": [], **counts, "image_kind": responses["kind"][token]}
    return raw


def record(command, workspace, row, raw):
    name = row["dataset"]
    ref = read_object(REPO / PACKS / name / "reference.json")
    data = {s: [raw[row["id"], s, i] for i in range(len(ref[s]))] for s in inventory.SIDES}
    evidence, samples = inventory.inventory_observations(row["scoring"], data, ref)
    result = grading.assess(row["policy"], evidence)
    trace = {"seal": row["seal"], "observations": data}
    output = json.dumps({k: v["accepted"] for k, v in samples.items()}, sort_keys=True)
    run = command.create(row["id"] + " · " + row["label"], name, "inventory-" + name,
                         "regression", 1, 1, workspace["revision"])
    command.submit(run["id"], run["revision"], [dict(trial_id=run["trials"][0]["id"],
                   output=output, trace=json.dumps(trace, ensure_ascii=False), artifacts=[],
                   latency_ms=None, cost=None, error="")])
    print(row["id"], run["id"], result["status"], result["score"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, help="仅复核已有历史原答，不证明执行隔离")
    parser.add_argument("--case", help="可选，仅处理指定用例")
    args = parser.parse_args()
    if not args.record:
        parser.error("共享目录不能保证隔离。请用 python -m apps.case_admission_job.blind --check 核验单样本输入")
    reader = EvalSuiteReader(REPO)
    workspace = reader.workspace()
    guard = CaseAdmission(REPO)
    guard.require(workspace, full=True)
    rows = [r for r in load_catalog(guard.registry)["cases"] if r["scoring"] in inventory.USES
            and (not args.case or r["id"] == args.case)]
    if not rows:
        parser.error("找不到适用的人物观察用例")
    images = inputs(workspace, rows)
    targets = {"inventory-" + r["dataset"] for r in rows}
    prompt, = {t["prompt"] for t in workspace["targets"] if t["id"] in targets}
    if read_object(args.record / "seals.json") != {r["id"]: r["seal"] for r in rows}:
        raise ValueError("盲测期间用例或参考标注已更改")
    raw = responses(args.record, images, prompt)
    command = EvalSuiteCommand(reader, EvalSuiteWriter(REPO))
    for row in rows:
        record(command, workspace, row, raw)


if __name__ == "__main__":
    main()
