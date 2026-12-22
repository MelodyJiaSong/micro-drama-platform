from __future__ import annotations

import json
from pathlib import Path
from threading import RLock
from uuid import uuid4
from hashlib import sha256

from libs.domain.errors.eval_suite__error import EvalSuiteError
from libs.common.eval_suite import EvalRun, EvalWorkspace
from libs.infrastructure.readers.case_admission__reader import CaseAdmission
from libs.common.eval_evidence import EvalAssessment, EvalEvidence


class EvalSuiteWriter:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root
        self.config_path = repo_root / "specs/development/ai_video_management/_internal/eval_suite/workspace.json"
        self.runs_path = repo_root / ".audit/eval_suite/runs"
        self.lock = RLock()

    def workspace(self, data: EvalWorkspace) -> None:
        CaseAdmission(self.repo_root).require(data)
        self._atomic(self.runs_path.parent / "workspace_history" / f"{data['revision']:06d}.json", data, exclusive=True)
        self._atomic(self.config_path, data)

    def run(self, data: EvalRun) -> None:
        if data["revision"] == 1:
            snapshot: EvalWorkspace = {"revision": 0, "datasets": [data["dataset"]], "graders": data["graders"], "targets": []}
            CaseAdmission(self.repo_root).require(snapshot, running=data["dataset"]["id"])
        folder = self.runs_path / data["id"]
        self._atomic(folder / "history" / f"{data['revision']:06d}.json", data, exclusive=True)
        self._atomic(folder / "run.json", data)

    def evidence(self, data: EvalEvidence) -> None:
        self._new_record(data["run_id"], "evidence", data["id"], data)

    def assessment(self, data: EvalAssessment) -> None:
        self._new_record(data["run_id"], "assessments", data["id"], data)

    def implementation(self, source: bytes) -> str:
        path = self.runs_path.parent / "implementations" / f"{sha256(source).hexdigest()}.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            if path.read_bytes() != source:
                raise FileExistsError("实现快照与指纹冲突")
        else:
            temp = path.with_name(f".{uuid4().hex}.tmp")
            temp.write_bytes(source)
            temp.replace(path)
        return path.relative_to(self.repo_root).as_posix()

    def _new_record(self, run_id: str, kind: str, record_id: str, data: object) -> None:
        path = self.runs_path / run_id / kind / f"{record_id}.json"
        if path.exists():
            raise FileExistsError("不可覆盖既有观察或评分记录")
        self._atomic(path, data, exclusive=True)

    def _atomic(self, path: Path, data: object, exclusive: bool = False) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_name(f".{uuid4().hex}.tmp")
        try:
            temp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
            if exclusive:
                try:
                    path.hardlink_to(temp)
                except FileExistsError as exc:
                    raise EvalSuiteError("该修订已存在，请刷新后重试", 409) from exc
            else:
                temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
