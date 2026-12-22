import argparse
import hashlib
import json
from pathlib import Path


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("queue")
    parser.add_argument("output")
    parser.add_argument("--batch-seconds", type=float, required=True)
    args = parser.parse_args()
    queue = json.loads(Path(args.queue).read_text(encoding="utf-8"))
    root = Path(args.output).resolve().parent.parent
    catalog = json.loads((root / "catalog" / "catalog.json").read_text(encoding="utf-8"))
    clips = {item["clip_id"]: item for item in catalog["clips"]}
    records = []
    for job in queue["jobs"]:
        clip_id = Path(job[1]).parent.name
        workspace = Path(job[job.index("--project") + 1])
        model = workspace / "exmr"
        receipt_path = model / "exmr_receipt.json"
        correction_path = model / "correction_report.json"
        export_path = model / "export.json"
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        correction = json.loads(correction_path.read_text(encoding="utf-8"))
        corrected = correction["results"]["corrected_initial"]
        export = json.loads(export_path.read_text(encoding="utf-8"))
        raw = model / "initial_motion.bvh"
        cleaned = model / "corrected_initial_motion.bvh"
        complete = all(path.is_file() for path in (raw, cleaned, model / "corrected_initial_contacts.npz"))
        warning = corrected.get("warning", "")
        automatic = "pass" if complete and not warning else "fail"
        report = {
            "schema_version": 1,
            "type": "automatic_qc",
            "clip_id": clip_id,
            "clip_sha256": clips[clip_id]["sha256"],
            "model": "exmr",
            "status": automatic,
            "frames": export["frames"],
            "fps": export["fps"],
            "raw_bvh": str(raw),
            "raw_bvh_sha256": sha256(raw),
            "cleaned_bvh": str(cleaned),
            "cleaned_bvh_sha256": sha256(cleaned),
            "contacts": str(model / "corrected_initial_contacts.npz"),
            "correction_warning": warning,
            "visual_review": "pending",
        }
        report_path = root / "qc" / clip_id / "automatic.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        records.append({
            "clip_id": clip_id,
            "frames": export["frames"],
            "fps": export["fps"],
            "exmr_seconds": receipt["elapsed"],
            "peak_vram_allocated_gib": receipt.get("peak_vram_allocated_gib"),
            "peak_vram_reserved_gib": receipt.get("peak_vram_reserved_gib"),
            "correction_seconds": correction["elapsed"],
            "contacts": corrected["contacts"],
            "automatic_qc": automatic,
            "automatic_qc_path": str(report_path),
            "receipt": str(receipt_path),
        })
    payload = {
        "schema_version": 1,
        "measurement_scope": "reconstruction",
        "batch_wall_seconds": args.batch_seconds,
        "batch_wall_seconds_source": "batch wall time measured and supplied by the queue runner",
        "records": records,
        "completed": sum(item["automatic_qc"] == "pass" for item in records),
        "total": len(records),
        "visual_review": "NOT_RUN",
        "blender_reimport": "NOT_RUN",
    }
    output = Path(args.output)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "total": len(records), "automatic_pass": payload["completed"], "output": str(output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
