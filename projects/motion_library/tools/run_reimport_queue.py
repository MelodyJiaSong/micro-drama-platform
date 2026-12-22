import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("reconstruction_queue")
    parser.add_argument("--engine", default="C:/workspace/toyxyz_RGBMocap")
    args = parser.parse_args()
    queue_path = Path(args.reconstruction_queue).resolve()
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    root = queue_path.parent.parent
    engine = Path(args.engine).resolve()
    project = Path(__file__).resolve().parent
    records = []
    for job in queue["jobs"]:
        clip_id = Path(job[1]).parent.name
        pair = "--find-person" in job
        artifact = root / "exports" / clip_id / "blender" / "shared_mesh.blend" if pair else root / "exports" / clip_id / "root_cleaned_mesh.fbx"
        qc = root / "qc" / clip_id
        report = qc / "reimport" / "reimport.json"
        dual = root / "previews" / clip_id / "dual_screen.mp4"
        evidence = dual.with_suffix(".json")
        if report.is_file() and dual.is_file() and evidence.is_file():
            saved = json.loads(report.read_text(encoding="utf-8"))
            saved_evidence = json.loads(evidence.read_text(encoding="utf-8"))
            if (saved.get("source_sha256") == hashlib.sha256(artifact.read_bytes()).hexdigest()
                    and saved_evidence.get("reimport_report_sha256") == hashlib.sha256(report.read_bytes()).hexdigest()
                    and saved_evidence.get("preview_sha256") == hashlib.sha256(dual.read_bytes()).hexdigest()
                    and saved_evidence.get("coverage_mode") in {"full_clip", "leading_continuous_shot"}
                    and isinstance(saved_evidence.get("covered_source_seconds"), (int, float))
                    and saved_evidence.get("output_frames") == round(saved_evidence["covered_source_seconds"] * 30)):
                records.append({"clip_id": clip_id, "status": "skipped_existing"})
                continue
        started = time.perf_counter()
        command = [
            str(engine / "runtime_character" / "blender.exe"), "--background", "--factory-startup", "--python-exit-code", "1",
            "--python", str(project / "blender_reimport.py"), "--", str(artifact), str(qc / "reimport"), "--render-step", "3",
        ]
        imported = subprocess.run(command, cwd=engine, capture_output=True)
        (qc / "reimport.log").write_bytes(imported.stdout + imported.stderr)
        if imported.returncode == 0:
            dual_command = [
                sys.executable, str(project / "dual_screen.py"), str(root / "clips" / clip_id / "clip.mp4"),
                str(report), str(dual),
            ]
            if clip_id in queue.get("leading_shot_clips", []):
                dual_command.append("--leading-shot")
            dual_result = subprocess.run(dual_command, capture_output=True)
            (qc / "dual_screen.log").write_bytes(dual_result.stdout + dual_result.stderr)
        else:
            dual_result = None
        success = imported.returncode == 0 and dual_result is not None and dual_result.returncode == 0 and dual.is_file()
        records.append({"clip_id": clip_id, "status": "pass" if success else "fail", "seconds": time.perf_counter() - started, "artifact": str(artifact), "report": str(report), "dual_screen": str(dual)})
        (qc / "reimport_receipt.json").write_text(json.dumps(records[-1], ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": all(item["status"] != "fail" for item in records), "records": records}, ensure_ascii=False))
    raise SystemExit(0 if all(item["status"] != "fail" for item in records) else 1)


if __name__ == "__main__":
    main()
