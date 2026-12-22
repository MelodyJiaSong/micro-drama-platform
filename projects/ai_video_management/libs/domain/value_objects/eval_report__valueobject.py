from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from libs.common.eval_suite import EvalRun
from libs.domain.value_objects.eval_policy__valueobject import VERDICTS, aggregate


@dataclass(frozen=True)
class EvalReportValue:
    run: EvalRun
    decisions: list[dict[str, Any]] | None = None

    def summary(self) -> dict[str, Any]:
        run, rows = self.run, self.decisions
        if rows is None:
            # Frozen contract probes have no verified evidence and cannot issue a verdict.
            return {"gate": "pending" if run.get("task") == "contract_probe" else "inconclusive"}
        trials = run["trials"]
        total = len(trials)
        counts = {status: sum(row["status"] == status for row in rows) for status in VERDICTS}
        for state in ("error", "pending_output", "awaiting_review"):
            counts[state] = sum(t["status"] == state for t in trials)
        decided = counts["pass"] + counts["fail"]
        submitted = sum(t["output"] is not None for t in trials)
        first = [row for t, row in zip(trials, rows) if t["attempt"] == 1]
        first_rate = (sum(row["status"] == "pass" for row in first) / len(first)
                      if first and all(row["status"] in {"pass", "fail"} for row in first) else None)
        gate = aggregate([row["status"] for row in rows])
        if run["status"] != "completed" and gate == "pass":
            gate = "inconclusive"
        latencies = [t["latency_ms"] for t in trials if t["latency_ms"] is not None]
        costs = [t["cost"] for t in trials if t["cost"] is not None]
        original = None
        if "policy_sha256" not in run and run["status"] == "completed" and total:
            critical = {g["id"] for g in run["graders"] if g["critical"]}
            blocked = any(j["grader_id"] in critical and j["status"] == "fail" for t in trials for j in t["judgements"])
            original = "pass" if not blocked and not counts["error"] and sum(t["status"] == "pass" for t in trials) / total >= run["pass_threshold"] else "fail"
        return {"id": run["id"], "name": run["name"], "status": run["status"], "created_at": run["created_at"],
                "target": run["target"]["name"], "target_version": run["target"]["version"], "dataset": run["dataset"]["name"],
                "fingerprint": run["fingerprint"], "total": total, "planned": len(run["dataset"]["cases"]) * run["repetitions"],
                "counts": counts, "pass_rate": counts["pass"] / decided if decided else None,
                "submitted": submitted, "first_pass_rate": first_rate, "decided": decided, "coverage": submitted / total if total else None,
                "decision_rate": decided / total if total else None, "gate": gate, "original_gate": original,
                "decisions": rows, "latency_ms": sum(latencies) / len(latencies) if latencies else None,
                "latency_samples": len(latencies), "cost": sum(costs) if costs else None, "cost_samples": len(costs)}

    def compare(self, baseline: EvalReportValue) -> dict[str, Any]:
        if self.decisions is None or baseline.decisions is None:
            return {"comparable": False, "reason": "未复核证据", "changes": []}
        current, prior = self.summary(), baseline.summary()
        if (current["fingerprint"] != prior["fingerprint"]
                or any(s["total"] != s["planned"] or not s["total"] or s["decided"] != s["total"]
                       or s["status"] != "completed" for s in (current, prior))):
            return {"comparable": False, "reason": "规则或样本不同、存在追加重试，或尚有无法判定的执行。", "changes": []}
        before = {row["trial_id"]: row["status"] for row in baseline.decisions}
        changes = [{"trial_id": row["trial_id"], "before": before[row["trial_id"]], "after": row["status"],
                    "kind": "regression" if row["status"] == "fail" else "improvement"}
                   for row in self.decisions if row["status"] != before[row["trial_id"]]]
        return {"comparable": True, "complete": True, "changes": changes,
                "baseline_pass_rate": prior["pass_rate"], "current_pass_rate": current["pass_rate"]}
