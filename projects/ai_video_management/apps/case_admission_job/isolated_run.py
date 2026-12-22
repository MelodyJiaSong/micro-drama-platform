"""Opt-in, audited execution. The UI and legacy imports cannot submit or attest trials."""
import argparse
from datetime import datetime, timezone
import json
from hashlib import sha256
import secrets
import sys
import subprocess
from uuid import uuid4

from apps.case_admission_job import blind, isolate
from libs.domain.value_objects.atomic_measurement__valueobject import measure
from libs.domain.value_objects.atomic_assessment__valueobject import replay

AUDIT = blind.REPO / ".audit/eval_suite/isolated"
PUBLIC = blind.REPO / "ai_videos/_internal/eval_runs/isolated"
CONFIG = blind.REPO / blind.SUITE
TARGETS = blind.read_object(CONFIG / "isolated_targets.json")
Blocked = blind.Blocked


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, value):
    with path.open("xb") as file:
        file.write(blind.encode(value))


def prepare(case_id):
    if case_id not in TARGETS:
        raise Blocked("未配置匹配的隔离验证器，禁止派发")
    guard = blind.CaseAdmission(blind.REPO)
    guard.require(blind.read_object(CONFIG / "workspace.json"), full=True)
    row = next((r for r in blind.load_catalog(guard.registry)["cases"] if r["id"] == case_id), None)
    if not row or row["scoring"] != "pair":
        raise Blocked("未准入或没有确定性评分策略")
    profile = blind.read_object(CONFIG / "measurements.json")[row["defect"]]
    if profile["method"] != "attempts":
        raise Blocked("不支持该测量方式")
    kind = TARGETS[case_id]
    if ((kind == "python" and row["defect"] != "asset-origin")
            or (kind == "llm" and row["subject"] != "prompt") or kind not in ("python", "llm")):
        raise Blocked("用例与执行器类型不符")
    # Final requests are constructed from packet bytes alone. Side labels stay in the controller.
    requests = {side: isolate.request_for(kind, json.loads(body))
                for side, body in blind.packets(blind.REPO, row)}
    return row, profile, requests


def decision(kind, raw):
    if kind == "python":
        value = raw
        if set(value) != {"accepted"}:
            raise Blocked("非预期的 Python 输出")
    else:
        if (raw.get("model") != isolate.MODEL or raw.get("done") is not True
                or raw.get("done_reason") != "stop"):
            raise Blocked("模型输出不完整")
        value = json.loads(raw["response"], object_pairs_hook=blind.unique_object, parse_constant=blind.reject_constant)
        if (not isinstance(value, dict) or set(value) != {"accepted", "evidence"}
                or not isinstance(value["evidence"], str) or not value["evidence"].strip()):
            raise Blocked("模型响应缺少判定或事实依据")
    if type(value["accepted"]) is not bool:
        raise Blocked("放行状态必须为布尔值")
    return value["accepted"]


def evaluate(row, profile, requests, trials):
    attempts = [{}, {}]
    seen = set()
    engines = set()
    kind = TARGETS[row["id"]]
    guest = sha256(isolate.GUEST.read_text(encoding="utf8").encode()).hexdigest()
    if len(trials) != 4:
        raise Blocked("必须完整执行两组两轮")
    for i, trial in enumerate(trials):
        side, nonce = trial["side"], trial["nonce"]
        round_no = i // 2
        if (side not in requests or side in attempts[round_no] or nonce in seen
                or trial["round"] != round_no + 1 or trial["request"] != requests[side]):
            raise Blocked("请求、轮次或样本映射不一致")
        reply = trial["receipt"]
        isolate.validate_receipt(requests[side], reply, nonce)
        if reply["guest"] != guest:
            raise Blocked("隔离执行器版本不一致")
        env = reply["environment"]
        engines.add((env["python"], env.get("binary"), env.get("engine")))
        seen.add(nonce)
        attempts[round_no][side] = decision(kind, reply["raw"])
    if len(engines) != 1:
        raise Blocked("运行时版本不一致")
    record = measure(row["id"], profile, {"attempts": attempts})
    assessment = replay(row, record, profile, {})
    return record, assessment


def run(case_id):
    row, profile, requests = prepare(case_id)
    kind = TARGETS[case_id]
    run_id = uuid4().hex
    folder = AUDIT / run_id
    folder.mkdir(parents=True, exist_ok=False)
    metadata = dict(id=run_id, case=case_id, seal=row["seal"], started=now(), kind=kind,
                    target="tools.reference_use.accepts" if kind == "python" else isolate.MODEL,
                    policy=row["policy"], profile=profile)
    save(folder / "run.json", metadata)
    trials = []
    try:
        for n in (1, 2):
            sides = list(requests)
            secrets.SystemRandom().shuffle(sides)
            for side in sides:
                idx = len(trials) + 1
                trial = dict(round=n, side=side, nonce=secrets.token_hex(16), request=requests[side], started=now())
                save(folder / f"{idx}.request.json", trial)
                reply = isolate.invoke(requests[side], trial["nonce"])
                save(folder / f"{idx}.receipt.json", reply)
                trials.append(dict(trial, receipt=reply))
                print(f"{case_id} {run_id} {idx}/4", file=sys.stderr, flush=True)
        record, result = evaluate(row, profile, requests, trials)
        save(folder / "measurement.json", record)
        save(folder / "assessment.json", result)
        save(folder / "complete.json", {"finished": now()})
    except Exception as exc:
        save(folder / "blocked.json", dict(stopped=now(), error=str(exc), status="inconclusive"))
        raise
    return verify(run_id, prepared=(row, profile, requests))


def verify(run_id, prepared=None):
    if len(run_id) != 32 or any(c not in "0123456789abcdef" for c in run_id):
        raise Blocked("无效运行编号")
    folder = AUDIT / run_id
    meta = blind.read_object(folder / "run.json")
    case_id = meta["case"]
    row, profile, requests = prepared or prepare(case_id)
    target = "tools.reference_use.accepts" if TARGETS[case_id] == "python" else isolate.MODEL
    if (meta["target"] != target or (folder / "blocked.json").exists() or meta["id"] != run_id or meta["seal"] != row["seal"]
            or meta["kind"] != TARGETS[case_id] or meta["policy"] != row["policy"] or meta["profile"] != profile):
        raise Blocked("执行或规则版本不一致")
    trials = [dict(blind.read_object(folder / f"{n}.request.json"),
                   receipt=blind.read_object(folder / f"{n}.receipt.json")) for n in range(1, 5)]
    record, result = evaluate(row, profile, requests, trials)
    if (record != blind.read_object(folder / "measurement.json") or result != blind.read_object(folder / "assessment.json")):
        raise Blocked("复算不一致")
    return dict(id=run_id, case=case_id, kind=meta["kind"], target=meta["target"], seal=row["seal"],
                replies=[dict(round=t["round"], side=t["side"],
                              message=t["receipt"]["raw"].get("response", ""),
                              binding=t["receipt"]["binding"]) for t in trials],
                finished=blind.read_object(folder / "complete.json")["finished"],
                attempts=record["context"]["input"]["attempts"], assessment=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--case", choices=sorted(TARGETS))
    action.add_argument("--verify")
    parser.add_argument("--refresh", action="store_true", help="复核后更新该用例的本机结果展示")
    args = parser.parse_args()
    try:
        # A recheck can refresh only a controller-created completed record.
        summary = run(args.case) if args.case else verify(args.verify)
        if args.case or args.refresh:
            PUBLIC.mkdir(parents=True, exist_ok=True)
            temp = PUBLIC / (uuid4().hex + ".tmp")
            save(temp, summary)
            temp.replace(PUBLIC / (summary["case"] + ".json"))
    except (ValueError, OSError, RuntimeError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, "INCONCLUSIVE: " + str(exc) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "replies"}, ensure_ascii=False))
    return 0 if summary["assessment"]["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
