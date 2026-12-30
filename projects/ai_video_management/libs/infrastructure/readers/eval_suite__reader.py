from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path
import re
from typing import cast

from PIL import Image

from libs.domain.value_objects.eval_policy__valueobject import digest, strict_json, unique_object, reject_constant, task_for
from libs.domain.value_objects.eval_evidence__valueobject import EvalEvidenceValue
from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.common.eval_suite import EvalRun, EvalWorkspace, starter_workspace
from libs.common.eval_evidence import EvalVisualGraderDefinition, EvalAssessment, EvalEvidence, PHOTO_AREA_FORMULA, BODY_OVERLAY_COUNT_FORMULA


def _evidence_path(reference: str) -> Path:
    """Resolve frozen evaluation references after the teaching archive moved."""
    path = Path(reference)
    return Path("ai_videos") / path if reference.startswith("edu_videos/") else path


class EvalSuiteReader:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root.resolve()
        self.config_path = repo_root / "specs/development/ai_video_management/_internal/eval_suite/workspace.json"
        self.runs_path = repo_root / ".audit/eval_suite/runs"

    @staticmethod
    def policy_sha256() -> str:
        libs = Path(__file__).resolve().parents[2]
        paths = [path for folder in ("domain/value_objects", "domain/entities", "common", "application/commands", "application/queries", "infrastructure/readers")
                 for path in (libs / folder).glob("eval*.py")]
        return digest({path.name: sha256(path.read_bytes()).hexdigest() for path in paths})

    def binding_problems(self, run: EvalRun, record: EvalEvidence) -> list[str]:
        try:
            EvalEvidenceValue(record).validate()
            if record["run_id"] != run["id"] or not 1 <= record["run_revision"] <= run["revision"]:
                return ["运行编号或修订不匹配"]
            path = self.runs_path / run["id"] / "history" / f"{record['run_revision']:06d}.json"
            original = self._read(path)
            for snapshot in (run, original):
                trial = next(t for t in snapshot["trials"] if t["id"] == record["trial_id"])
                if trial["output"] is None or sha256(trial["output"].encode()).hexdigest() != record["output_sha256"]:
                    return ["观察不属于当前trial输出"]
            case = next(c for c in run["dataset"]["cases"] if c["id"] == trial["case_id"])
            problems = self.verify_evidence(record, production=task_for(case) == "production")
            if problems:
                return problems
            params = run["target"]["parameters"]
            if params.get("source_video_sha256") and not any(s["id"] == "video" and s["sha256"] == params["source_video_sha256"] for s in record["sources"]):
                problems.append("验收视频与目标不一致")
            if params.get("case_contract") and run["dataset"]["id"] == "elephant_visual_v1":
                folder = self.config_path.parent / "cases" / run["dataset"]["id"]
                manifest = self._read(folder / "manifest.json")
                if manifest["contract_id"] != params["case_contract"]:
                    problems.append("冻结契约不匹配")
                for entry in manifest["contract_files"]:
                    if self.digest(entry["path"]) != entry["sha256"]:
                        problems.append("冻结规则或输入清单失效")
                for entry in manifest["files"]:
                    if self.digest(entry["frozen"]) != entry["sha256"]:
                        problems.append("冻结材料失效")
                measurement = next((m for m in record["measurements"] if m["id"] == self.diagnostic_rule("detection")["measurement_id"]), None)
                if measurement and measurement["value"] is not None:
                    files = {s["id"]: s["path"] for s in record["sources"]}
                    inputs = measurement["inputs"]
                    expected = (self._read(folder / "runner_inputs/review.json")["frames"][0]["path"],
                                self._read(folder / "runner_inputs/production.json")["inputs"]["assets"][0]["path"])
                    if (files[inputs["canvas_source_id"]], files[inputs["photo_source_id"]]) != expected:
                        problems.append("画布或照片不属于冻结镜头")
            return problems
        except (OSError, ValueError, TypeError, KeyError, StopIteration, AttributeError, EvalSuiteError, ArithmeticError, RecursionError):
            return ["证据结构、执行修订或原始来源无法核对"]

    @staticmethod
    def diagnostic_rule(task: str) -> EvalVisualGraderDefinition:
        visual = task == "detection"
        return {"id": task, "version": "2", "name": "只核对可复算事实", "description": "不判定语义质量",
                "measurement_id": "v01_photo_area_fraction" if visual else "confirmed_body_overlay_shots",
                "focus_shot": "V01" if visual else "正文",
                "defect_code": "image_dominance_insufficient" if visual else "material_identity_overlay"}

    def run_problems(self, run: EvalRun, policy: str) -> list[str]:
        history = self.history(run["id"])
        if not history or digest(history[-1]) != digest(run) or [h["revision"] for h in history] != list(range(1, run["revision"] + 1)):
            return ["运行快照与不可覆盖的修订历史不一致"]
        if "policy_sha256" in run and run["policy_sha256"] != policy:
            return ["判定实现已变化，须建立新运行；历史结论不自动继承"]
        fixed = ("id", "fingerprint", "target", "dataset", "graders", "split", "repetitions", "task", "policy_sha256")
        planned = {f"{case['id']}:{n}" for case in run["dataset"]["cases"] for n in range(1, run["repetitions"] + 1)}
        completed = {}
        for snapshot in history:
            if any(snapshot.get(k) != run.get(k) for k in fixed):
                return ["执行期间输入或判定规则发生变化"]
            trials = {t["id"]: t for t in snapshot["trials"]}
            if len(trials) != len(snapshot["trials"]) or not planned.issubset(trials) or not completed.keys() <= trials.keys():
                return ["执行缺失或重复"]
            for key, trial in trials.items():
                if key != f"{trial['case_id']}:{trial['attempt']}":
                    return ["执行编号不匹配"]
                value = (trial["output"], trial["error"])
                if key in completed and completed[key] != value:
                    return ["同一执行被覆盖，不能自动判定"]
                if trial["output"] is not None or trial["error"]:
                    completed[key] = value
        return []

    def workspace(self) -> EvalWorkspace:
        if not self.config_path.exists():
            return starter_workspace()
        return cast(EvalWorkspace, self._read(self.config_path))

    @staticmethod
    def _read(path: Path) -> dict:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object, parse_constant=reject_constant)

    def run(self, run_id: str) -> EvalRun | None:
        if not run_id.isalnum() or len(run_id) != 32:
            return None
        path = self.runs_path / run_id / "run.json"
        return cast(EvalRun, self._read(path)) if path.exists() else None

    def runs(self) -> list[EvalRun]:
        if not self.runs_path.exists():
            return []
        runs = []
        for path in self.runs_path.glob("*/run.json"):
            run = self.run(path.parent.name)
            if run is None or run["id"] != path.parent.name:
                raise EvalSuiteError("运行标识与存储路径不匹配")
            runs.append(run)
        return sorted(runs, key=lambda run: run["created_at"], reverse=True)

    def history(self, run_id: str) -> list[EvalRun]:
        if self.run(run_id) is None:
            return []
        return [cast(EvalRun, self._read(path)) for path in sorted((self.runs_path / run_id / "history").glob("*.json"))]

    def artifact_exists(self, reference: str) -> bool:
        path = _evidence_path(reference)
        if path.is_absolute() or ".." in path.parts or not path.parts or path.parts[0] != "ai_videos":
            return False
        candidate = self.repo_root / path
        if not candidate.resolve().is_relative_to(self.repo_root / path.parts[0]):
            return False
        return candidate.is_file() and not any(parent.is_symlink() or getattr(parent, "is_junction", lambda: False)() for parent in [candidate, *candidate.parents] if parent != self.repo_root)

    def evidence(self, run_id: str) -> list[EvalEvidence]:
        return cast(list[EvalEvidence], self._records(run_id, "evidence"))

    def assessments(self, run_id: str) -> list[EvalAssessment]:
        return cast(list[EvalAssessment], self._records(run_id, "assessments"))

    def _records(self, run_id: str, kind: str) -> list[dict]:
        if self.run(run_id) is None:
            return []
        paths = (self.runs_path / run_id / kind).glob("*.json")
        items = []
        for path in paths:
            item = self._read(path)
            if item["id"] != path.stem or (len(path.stem) == 64 and digest({k: v for k, v in item.items() if k != "id"}) != path.stem):
                raise ValueError("记录编号或摘要不符")
            items.append(item)
        return sorted(items, key=lambda item: item.get("recorded_at", item.get("created_at", "")))

    def source(self, reference: str) -> Path:
        relative = _evidence_path(reference)
        if relative.is_absolute() or ".." in relative.parts or not relative.parts or relative.parts[0] not in {".audit", "specs", "ai_videos", "projects"}:
            raise ValueError("证据来源必须是仓库允许范围内的相对路径")
        candidate = self.repo_root / relative
        if not candidate.resolve().is_relative_to(self.repo_root) or any(parent.is_symlink() or getattr(parent, "is_junction", lambda: False)() for parent in [candidate, *candidate.parents] if parent != self.repo_root):
            raise ValueError("证据来源不能越界或经过链接")
        return candidate

    def digest(self, reference: str) -> str:
        return sha256(self.source(reference).read_bytes()).hexdigest()

    def code_digest(self, path: Path) -> str:
        return sha256(path.read_bytes()).hexdigest()

    def code_bytes(self, path: Path) -> bytes:
        return path.read_bytes()

    def verify_evidence(self, record: EvalEvidence, production: bool = False) -> list[str]:
        problems = []
        sources = {item["id"]: item for item in record["sources"]}
        for source in sources.values():
            try:
                if self.digest(source["path"]) != source["sha256"]:
                    problems.append(f"来源指纹变化：{source['id']}")
            except (OSError, ValueError):
                problems.append(f"来源缺失或越界：{source['id']}")
        if problems:
            return problems
        output_source = sources[record["output_source_id"]]
        output_text = self.source(output_source["path"]).read_text(encoding="utf-8-sig")
        if sha256(output_text.encode()).hexdigest() != record["output_sha256"]:
            problems.append("来源不是已绑定trial的原始输出")
        try:
            raw_output = strict_json(output_text)
            if production and isinstance(raw_output, dict) and "issues" not in raw_output and not record["observations"]:
                return problems
            if not isinstance(raw_output, dict) or not isinstance(raw_output.get("issues"), list):
                return ["原始输出缺少 issues 数组"]
            expected = {f"/issues/{index}" for index in range(len(raw_output["issues"]))}
            actual = {item["pointer"] for item in record["observations"] if item["source_id"] == record["output_source_id"]}
            if expected != actual or len(actual) != len(record["observations"]):
                problems.append("观察清单必须逐项覆盖原输出issues，不能漏录或补写")
        except (ValueError, KeyError, TypeError):
            problems.append("原始输出缺少可记录的issues数组")
        for item in record["observations"]:
            try:
                raw = raw_output
                for token in item["pointer"].strip("/").split("/"):
                    token = token.replace("~1", "/").replace("~0", "~")
                    raw = raw[int(token)] if isinstance(raw, list) else raw[token]
                shots = raw.get("shots", re.findall(r"V\d+", raw.get("shot", "")))
                if item["statement"] != raw["observed"] or item["viewer_effect"] != raw["viewer_effect"] or item["shots"] != shots or item["issue_code"] != raw.get("issue_code"):
                    problems.append(f"观察与原始输出不一致：{item['id']}")
            except (ValueError, KeyError, IndexError, TypeError, OSError, AttributeError):
                problems.append(f"无法核对观察原文：{item['id']}")
        return problems

    def verify_photo_measurement(self, record: EvalEvidence, measurement_id: str) -> bool | None:
        item = next((item for item in record["measurements"] if item["id"] == measurement_id), None)
        if item is None or item["status"] == "not_measured":
            return None
        sources = {source["id"]: source for source in record["sources"]}
        try:
            inputs = item["inputs"]
            ids = {inputs["canvas_source_id"], inputs["photo_source_id"]}
            if (len(ids) != 2 or not ids.issubset(item["source_ids"]) or item["status"] != "derived"
                    or any(type(v) is not int for v in [*inputs["rect_xyxy"], *inputs["canvas_size"]])):
                return False
            with Image.open(self.source(sources[inputs["canvas_source_id"]]["path"])) as opened:
                canvas = opened.convert("RGB")
            with Image.open(self.source(sources[inputs["photo_source_id"]]["path"])) as opened:
                photo = opened.convert("RGB")
            left, top, right, bottom = inputs["rect_xyxy"]
            if not 0 <= left < right <= canvas.width or not 0 <= top < bottom <= canvas.height:
                return False
            size = (right - left, bottom - top)
            expected = photo.resize(size, Image.Resampling.LANCZOS)
            ratio = size[0] * size[1] / (canvas.width * canvas.height)
            return item["unit"] == "fraction" and item["formula"] == PHOTO_AREA_FORMULA and inputs["canvas_size"] == list(canvas.size) and ratio == item["value"] and canvas.crop((left, top, right, bottom)).tobytes() == expected.tobytes()
        except (KeyError, TypeError, ValueError, OSError, Image.DecompressionBombError, ArithmeticError):
            return False

    def verify_body_overlay_count(self, record: EvalEvidence, measurement_id: str) -> bool | None:
        item = next((item for item in record["measurements"] if item["id"] == measurement_id), None)
        if item is None or item["status"] == "not_measured":
            return None
        try:
            source = next(source for source in record["sources"] if source["id"] == record["output_source_id"])
            raw = json.loads(self.source(source["path"]).read_text(encoding="utf-8-sig"))
            relevant = [i for i in raw["issues"] if i.get("issue_code") == "material_identity_overlay"]
            if any(not isinstance(i.get("shot"), str) or not re.fullmatch(r"V[0-9]+", i["shot"])
                   or type(i.get("exception_applicable")) is not bool for i in relevant):
                return False
            count = len({issue["shot"] for issue in raw["issues"] if issue.get("issue_code") == "material_identity_overlay" and issue.get("exception_applicable") is False})
            return item["unit"] == "镜头" and item["status"] == "derived" and item["formula"] == BODY_OVERLAY_COUNT_FORMULA and item["value"] == count and record["output_source_id"] in item["source_ids"]
        except (KeyError, TypeError, ValueError, OSError, StopIteration):
            return False
