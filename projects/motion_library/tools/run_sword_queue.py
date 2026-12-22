import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("--engine", default="C:/workspace/toyxyz_RGBMocap")
    parser.add_argument("--only")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    root = manifest_path.parent.parent
    project = Path(__file__).resolve().parent
    engine = Path(args.engine).resolve()
    catalog = json.loads((root / "catalog" / "catalog.json").read_text(encoding="utf-8"))
    registered = {item["clip_id"] for item in catalog["motions"] if item["model"] == "exmr"}
    records = []
    for action in manifest["actions"]:
        clip_id = action["clip_id"]
        if args.only and clip_id != args.only:
            continue
        if clip_id in registered:
            records.append({"clip_id": clip_id, "status": "skipped_registered"})
            continue
        output = root / "qc" / clip_id / "sword"
        output.mkdir(parents=True, exist_ok=True)
        single = {
            "schema_version": 1,
            "title": action["name"],
            "fps": manifest["fps"],
            "frames": action["end_frame"] - action["start_frame"],
            "transition_frames": 0,
            "actions": [action],
        }
        single_path = output / "manifest.json"
        single_path.write_text(json.dumps(single, ensure_ascii=False, indent=2), encoding="utf-8")
        report = output / "reimport.json"
        preview = root / "previews" / clip_id / "dual_screen.mp4"
        evidence = preview.with_suffix(".json")
        fbx_sha = hashlib.sha256(Path(action["fbx"]).read_bytes()).hexdigest()
        if not args.force and report.is_file() and evidence.is_file() and preview.is_file():
            saved = json.loads(report.read_text(encoding="utf-8"))
            saved_evidence = json.loads(evidence.read_text(encoding="utf-8"))
            if (saved.get("source_sha256") == fbx_sha
                    and saved_evidence.get("reimport_report_sha256") == hashlib.sha256(report.read_bytes()).hexdigest()
                    and saved_evidence.get("preview_sha256") == hashlib.sha256(preview.read_bytes()).hexdigest()):
                records.append({"clip_id": clip_id, "status": "skipped_existing"})
                continue
        result = subprocess.run([
            str(engine / "runtime_character" / "blender.exe"), "--background", "--factory-startup",
            "--python-exit-code", "1", "--python", str(project / "blender_sword_sequence.py"),
            "--", str(single_path), str(output),
        ], cwd=engine, capture_output=True)
        (output / "render.log").write_bytes(result.stdout + result.stderr)
        if result.returncode:
            raise RuntimeError(f"sword render failed: {clip_id}; see {output / 'render.log'}")
        dual = subprocess.run([
            sys.executable, str(project / "dual_screen.py"), action["source_video"], str(report), str(preview),
        ], capture_output=True)
        (output / "dual_screen.log").write_bytes(dual.stdout + dual.stderr)
        if dual.returncode:
            raise RuntimeError(f"sword dual-screen failed: {clip_id}; see {output / 'dual_screen.log'}")
        records.append({"clip_id": clip_id, "status": "pass", "report": str(report), "preview": str(preview)})
        (root / "logs" / "sword_queue_receipt.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "records": records}, ensure_ascii=False))


if __name__ == "__main__":
    main()
