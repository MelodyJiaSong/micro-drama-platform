import json
from pathlib import Path

from libs.application.dtos.eval_suite__dto import EvalSuiteQdto
from libs.domain.value_objects import image_inventory__valueobject as inventory
from libs.domain.value_objects import observation_grade__valueobject as grading
from libs.infrastructure.readers.case_admission__reader import CaseAdmission, PACKS, fingerprint, read_object, load_catalog
from libs.application.dtos.rubric__dto import Rubric
from libs.domain.value_objects.atomic_assessment__valueobject import replay
from libs.application.mappers.rubric__mapper import RubricMapper
from libs.application.queries.eval_suite__query import EvalSuiteQuery
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.domain.value_objects.eval_policy__valueobject import digest, reject_constant, unique_object
from libs.infrastructure.readers.rubric__reader import RubricReader


class RubricQuery:
    def __init__(self, reader: RubricReader) -> None:
        self.reader = reader
        self.suite = EvalSuiteQuery(reader)

    def definition(self, dataset: str) -> EvalSuiteQdto:
        try:
            definition = Rubric.model_validate(self.reader.definition(dataset)).model_dump()
            if definition["dataset_id"] != dataset:
                raise ValueError("案例不一致")
        except (ValueError, OSError) as exc:
            raise EvalSuiteError("多维评分定义不存在或无效", 404) from exc
        return EvalSuiteQdto({"definition": definition, "sha256": digest(definition)})

    def records(self, details: dict) -> dict:
        run = details["run"]
        try:
            records = self.reader.reviews(run["id"])
            if not records:
                return {"records": []}
            if details["report"]["gate"] == "invalid":
                raise ValueError("运行失效")
            mapper = RubricMapper(self.reader)
            for record in records:
                if mapper.result(run, record) != record["result"]:
                    raise ValueError("复算失败")
            return {"records": records}
        except (KeyError, OSError, ValueError, TypeError, AttributeError):
            return {"records": [], "status": "invalid", "reason": "无法复核评分记录、输入或原文证据。"}

    @staticmethod
    def compare(current: dict, prior: dict) -> dict:
        blocked = {"comparable": False, "reason": "仅可比较不同运行中同一单样本、同版规则、无重试且证据齐全的多维评分。"}
        a, b = current["run"], prior["run"]
        if a["id"] == b["id"] or a["fingerprint"] != b["fingerprint"]:
            return blocked
        for details in (current, prior):
            run = details["run"]
            records = details["rubric"]["records"]
            if (run["status"] != "completed" or len(run["trials"]) != 1 or not records
                    or records[-1]["result"]["score"] is None):
                return blocked
        after, before = [d["rubric"]["records"][-1] for d in (current, prior)]
        if after["review"]["definition_sha256"] != before["review"]["definition_sha256"]:
            return blocked
        old = {r["id"]: r["score"] for r in before["review"]["ratings"]}
        return {"comparable": True, "baseline": b["id"], "before": before["result"]["score"],
                "after": after["result"]["score"], "dimensions": old}

    def validation_score(self, details: dict) -> dict | None:
        run = details["run"]
        people = run["target"]["id"] == "inventory-" + run["dataset"]["id"]
        if not people and run["target"]["id"] != "physics-inventory-v2":
            return None
        try:
            if details["report"]["gate"] == "invalid" or len(run["trials"]) != 1:
                raise ValueError("执行快照无效")
            trial = run["trials"][0]
            if not trial["output"]:
                return {"status": "inconclusive", "score": None, "dimensions": []}
            repo = self.reader.repo_root
            admission = CaseAdmission(repo)
            row = admission.inventory_for_report(run["dataset"], run["graders"])
            # Preserve integer counts and reject repeated keys in the recorded response.
            trace = json.loads(trial["trace"], object_pairs_hook=unique_object, parse_constant=reject_constant)
            params = run["target"]["parameters"]
            ref = read_object(repo / PACKS / row["dataset"] / "reference.json")
            if trace["seal"] != row["seal"]:
                raise ValueError("样本版本不符")
            if people:
                folder = repo / PACKS / row["dataset"]
                if (params["image_use"] != ref["use"] or params["grading"] != fingerprint(Path(inventory.__file__))
                        or params["decision"] != fingerprint(Path(grading.__file__))
                        or params["images"] != {f["file"]: fingerprint(folder / f["file"])
                                                for side in inventory.SIDES for f in ref[side]}):
                    raise ValueError("图片或判据变更")
                evidence, samples = inventory.inventory_observations(row["scoring"], trace["observations"], ref)
            else:
                if (row["scoring"] != "count" or trace["roster"] != params["roster"]
                        or params["grading"] != fingerprint(Path(grading.__file__))):
                    raise ValueError("评分依据已变更")
                evidence, samples = grading.count_observations(trace["observations"], ref)
            if trial["output"] != json.dumps({k: v["accepted"] for k, v in samples.items()}, sort_keys=True):
                raise ValueError("原始观察与结果不符")
            return {**grading.assess(row["policy"], evidence), "samples": samples}
        except (OSError, ValueError, TypeError, KeyError, AttributeError, StopIteration, EvalSuiteError):
            return {"status": "invalid", "score": None, "dimensions": []}

    def measurement_results(self, details: dict) -> list[dict]:
        run = details["run"]
        records = self.reader.measurement_records(run["id"])
        if not records:
            return []
        if details["report"]["gate"] == "invalid":
            raise ValueError("运行失效")
        path = self.reader.config_path.parent
        rows = load_catalog(path / "admission.json")["cases"]
        profiles, policies = read_object(path / "measurements.json"), read_object(path / "assessment.json")
        results = []
        for record in records:
            trial, = [t for t in run["trials"] if t["id"] == record["trial_id"]]
            row, = [r for r in rows if r["dataset"] == run["dataset"]["id"] and r["case"] == trial["case_id"]]
            m = record["measurement"]
            if (m["context"]["input"]["source"] != trial["output"] or run["revision"] != record["revision"]
                    or trial["error"] or record["artifacts"] != trial["artifacts"]):
                raise ValueError("原始审查或版本不符")
            key = row["defect"]
            profile, mapping = profiles[key], policies[key]
            historical = False
            if key == "occluded-limb":
                original = read_object(path / "cases" / row["dataset"] / "historical.json")
                if run["target"]["version"] == original["target_version"]:
                    historical = True
                    profile, mapping = original["profile"], original["mapping"]
                    row = {**row, "policy": original["policy"]}
            result = replay(row, m, profile, mapping)
            results.append({**record, "assessment": result, "historical": historical})
        return results

    def run(self, run_id: str, baseline: str = "") -> EvalSuiteQdto:
        result = self.suite.run(run_id, baseline)
        data = result.payload
        data["rubric"] = self.records(data)
        # Management snapshots, uploaded traces and historical scores cannot attest isolation.
        target = data["run"]["target"]
        probe = target.get("provider") == "local-contract-probe" and target.get("model") == "none"
        data["blind_evaluation"] = {
            "status": "not_applicable" if probe else "inconclusive",
            "reason": "仅校准样本脚本，未运行被测 Agent。" if probe else
                      "没有可核验的独立运行环境记录。以下分数仅供诊断，不能证明盲测通过。",
        }
        try:
            data["measurements"] = self.measurement_results(data)
        except (ValueError, KeyError, TypeError, AttributeError, OSError, EvalSuiteError):
            data["measurement_error"] = True
        data["validation_score"] = self.validation_score(data)
        if baseline:
            prior = self.suite.run(baseline).payload
            prior["rubric"] = self.records(prior)
            data["rubric"]["comparison"] = self.compare(data, prior)
        return result
