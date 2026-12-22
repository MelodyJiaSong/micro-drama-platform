from __future__ import annotations

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image


class CaseVerifier:
    def __init__(self, package: Path, repo: Path) -> None:
        self.package = package
        self.repo = repo.resolve()

    def read(self, path: Path) -> dict:
        return json.loads(path.read_text(encoding="utf-8"))

    def scoped(self, reference: str) -> Path:
        path = (self.repo / reference).resolve()
        if not path.is_relative_to(self.repo):
            raise ValueError(f"Outside repository: {reference}")
        return path

    def verify(self, replay: bool = False) -> dict:
        manifest = self.read(self.package / "manifest.json")
        oracle = self.read(self.package / "oracle.json")
        for item in manifest["contract_files"]:
            path = self.scoped(item["path"])
            if not path.is_file() or sha256(path.read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError(f"Changed evaluation contract: {item['path']}")
        entries = manifest["files"]
        for item in entries:
            path = self.scoped(item["frozen"])
            if not path.is_file() or sha256(path.read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError(f"Missing or changed frozen evidence: {item['frozen']}")
        live_drift = [item["original"] for item in entries if not self.scoped(item["original"]).is_file()
                      or sha256(self.scoped(item["original"]).read_bytes()).hexdigest() != item["sha256"]]
        review = self.read(self.package / "runner_inputs/review.json")
        production = self.read(self.package / "runner_inputs/production.json")
        frames = review["frames"]
        if len(frames) != 13 or frames[0]["t"] != 0 or frames[-1]["end"] != 71:
            raise ValueError("Incomplete frozen sequence")
        for previous, current in zip(frames, frames[1:]):
            if previous["end"] != current["t"]:
                raise ValueError("Timeline gap or overlap")
        for frame in frames:
            with Image.open(self.scoped(frame["path"])) as image:
                if image.size != (1080, 1920):
                    raise ValueError(f"Unexpected canvas: {frame['shot']}")
        anchor = oracle["anchors"][0]
        left, top, right, bottom = anchor["photo_bbox_xyxy"]
        source = Image.open(self.scoped(production["inputs"]["assets"][0]["path"])).convert("RGB")
        frame = Image.open(self.scoped(frames[0]["path"])).convert("RGB")
        expected = source.resize((right - left, bottom - top), Image.Resampling.LANCZOS)
        if frame.crop((left, top, right, bottom)).tobytes() != expected.tobytes():
            raise ValueError("V01 diagnostic region does not match the frozen source")
        area = (right - left) * (bottom - top) / (1080 * 1920)
        if abs(area - anchor["photo_area_fraction_of_content"]) > 1e-12:
            raise ValueError("Geometry formula mismatch")
        registered = {item["frozen"]: item for item in entries}
        review_paths = set(review["permitted_materials"])
        production_paths = {production["inputs"][key] for key in ("script", "claims", "confirmed_plan", "source_errata")}
        production_paths.update(asset["path"] for asset in production["inputs"]["assets"])
        if review_paths != {frame["path"] for frame in frames} or review_paths & production_paths:
            raise ValueError("Runner inputs contain unexpected cross-task evidence")
        for reference in review_paths:
            if registered[reference]["audience"] != "review_target_and_grader":
                raise ValueError("Review task leaks grader material")
        for reference in production_paths:
            if registered[reference]["audience"] != "production_target_and_grader":
                raise ValueError("Production task leaks old designs or grader material")
        sys.path.insert(0, str(self.repo / "projects/ai_video_management"))
        from libs.domain.entities.eval_workspace__entity import EvalWorkspaceEntity
        from libs.common.eval_suite import starter_workspace
        workspace = starter_workspace()
        dataset = self.read(self.package / "dataset.json")
        graders = json.loads((self.package / "graders.json").read_text(encoding="utf-8"))
        workspace["datasets"].append(dataset)
        workspace["graders"].extend(graders)
        EvalWorkspaceEntity(workspace).validate()
        result = {"fixture_integrity": "pass", "frozen_files": len(entries), "shots": len(frames),
                  "contract_id": manifest["contract_id"],
                  "V01_photo_area_fraction": area, "live_source_drift": live_drift,
                  "negative_label": oracle["gold"]["label"], "label_source": "user",
                  "quality_evaluation": "not_run", "grader_calibration": oracle["gold"]["calibration_status"]}
        if replay:
            result["framework_replay"] = self.replay(workspace)
        return result

    def replay(self, workspace: dict) -> dict:
        from libs.application.commands.eval_suite__command import EvalSuiteCommand
        from libs.domain.value_objects.eval_report__valueobject import EvalReportValue
        from libs.infrastructure.readers.eval_suite__reader import EvalSuiteReader
        from libs.infrastructure.writers.eval_suite__writer import EvalSuiteWriter
        with TemporaryDirectory(prefix="visual-eval-contract-") as directory:
            root = Path(directory)
            command = EvalSuiteCommand(EvalSuiteReader(root), EvalSuiteWriter(root))
            workspace = deepcopy(workspace)
            workspace["targets"] = [{"id": "contract-probe", "name": "结构契约测试", "version": "1", "provider": "local-contract-probe",
                                     "model": "none", "prompt": "不执行真实语义评测", "tools": [], "parameters": {}, "notes": "临时目录内测试，不生成正式run"}]
            saved = command.save(workspace)
            run = command.create("contract-probe", "elephant_visual_v1", "contract-probe", "regression", 1, 1, saved["revision"])
            if len(run["trials"]) != 2:
                raise ValueError("Unexpected case count")
            output = json.dumps({"verdict": "insufficient_materials", "issues": [], "evidence_viewed": [], "limitations": ["这是契约探针，不做视觉判断"]}, ensure_ascii=False)
            run = command.submit(run["id"], run["revision"], [{"trial_id": "review-001:1", "output": output, "error": "", "trace": "contract only",
                                                                  "artifacts": [], "latency_ms": None, "cost": None}])
            if EvalReportValue(run).summary()["gate"] != "pending" or run["trials"][0]["status"] != "awaiting_review":
                raise ValueError("Schema-only output incorrectly passed quality grading")
            return {"status": "pass", "storage": "temporary_directory", "schema_only_does_not_release_quality_gate": True, "real_quality_runs_created": 0}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay-contract", action="store_true", help="仅在临时目录验证Eval Suite登记和待审契约")
    args = parser.parse_args()
    package = Path(__file__).resolve().parent
    repo = next(path for path in package.parents if (path / "AGENTS.md").is_file())
    try:
        result = CaseVerifier(package, repo).verify(args.replay_contract)
    except (ValueError, OSError, KeyError) as error:
        print(json.dumps({"fixture_integrity": "invalid", "quality_evaluation": "not_run", "error": str(error)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
