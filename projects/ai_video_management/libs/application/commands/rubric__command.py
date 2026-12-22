from datetime import datetime, timezone

from libs.application.dtos.eval_suite__dto import EvalSuiteQdto
from libs.application.dtos.rubric__dto import RubricCdto
from libs.domain.value_objects.atomic_measurement__valueobject import measure
from libs.infrastructure.readers.case_admission__reader import load_catalog, read_object
from libs.application.mappers.rubric__mapper import RubricMapper
from libs.application.queries.eval_suite__query import EvalSuiteQuery
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.domain.value_objects.eval_policy__valueobject import digest
from libs.infrastructure.readers.rubric__reader import RubricReader
from libs.infrastructure.writers.rubric__writer import RubricWriter


class RubricCommand:
    def __init__(self, reader: RubricReader, writer: RubricWriter) -> None:
        self.reader = reader
        self.writer = writer

    def record(self, run_id: str, review: RubricCdto) -> EvalSuiteQdto:
        with self.writer.lock:
            details = EvalSuiteQuery(self.reader).run(run_id).payload
            run = details["run"]
            if details["report"]["gate"] == "invalid" or run["status"] != "completed":
                raise EvalSuiteError("只允许重评有效且已完成的运行")
            try:
                suite = self.reader.config_path.parent
                if (suite / "measurements.json").exists():
                    rows = load_catalog(suite / "admission.json")["cases"]
                    if any(r["dataset"] == run["dataset"]["id"] and r["policy"]["mode"] == "review" for r in rows):
                        raise EvalSuiteError("该用例只收原子测量，禁止直接提交等级")
                definition = self.reader.definition(run["dataset"]["id"])
                record = {"run_id": run_id, "created_at": datetime.now(timezone.utc).isoformat(),
                          "definition": definition, "review": review.model_dump()}
                record["result"] = RubricMapper(self.reader).result(run, record)
                record["id"] = digest(record)
                self.writer.append(record)
            except (KeyError, ValueError, OSError, TypeError) as exc:
                raise EvalSuiteError("无法记录多维评分，请核对版本、图片、分值和原文引证") from exc
            return EvalSuiteQdto(record)

    def record_measurement(self, run_id: str, trial_id: str, observer: str, units: dict,
                           output_sha256: str) -> EvalSuiteQdto:
        from hashlib import sha256

        with self.writer.lock:
            details = EvalSuiteQuery(self.reader).run(run_id).payload
            run = details["run"]
            if details["report"]["gate"] == "invalid" or run["status"] != "completed":
                raise EvalSuiteError("仅接受已完成且可复核的运行")
            try:
                path = self.reader.config_path.parent
                trial, = [t for t in run["trials"] if t["id"] == trial_id]
                if trial["error"] or sha256(trial["output"].encode()).hexdigest() != output_sha256:
                    raise ValueError("原文版本不符")
                row, = [r for r in load_catalog(path / "admission.json")["cases"]
                        if r["dataset"] == run["dataset"]["id"] and r["case"] == trial["case_id"]]
                if row["defect"] == "occluded-limb":
                    task = path / "cases" / row["dataset"] / "runner_inputs/review.json"
                    if (run["target"]["version"] != sha256(task.read_bytes()).hexdigest()
                            or trial["artifacts"] != read_object(task)["permitted_materials"]):
                        raise ValueError("须按当前正反例重新送审")
                profile = read_object(path / "measurements.json")[row["defect"]]
                measurement = measure(row["id"], profile, dict(source=trial["output"], observer=observer, units=units))
                record = dict(run_id=run_id, revision=run["revision"], trial_id=trial_id, artifacts=trial["artifacts"],
                              measurement=measurement, recorded_at=datetime.now(timezone.utc).isoformat())
                record["id"] = digest(record)
                self.writer.append_measurement(record)
                return EvalSuiteQdto(record)
            except (ValueError, KeyError, AttributeError, OSError, TypeError) as exc:
                raise EvalSuiteError("测量无法绑定原文，请检查运行、字段和引文") from exc
