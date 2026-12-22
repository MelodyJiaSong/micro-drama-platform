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
        workspace = Path(job[job.index("--project") + 1]) / "exmr"
        people = json.loads((workspace / "people.json").read_text(encoding="utf-8"))
        selected = {int(job[index + 1]) for index, value in enumerate(job) if value == "--person"}
        participants = []
        for person in people["people"]:
            if person["id"] not in selected:
                continue
            take = next((workspace / person["preview"] / "takes").iterdir())
            receipt = json.loads((take / "exmr_receipt.json").read_text(encoding="utf-8"))
            correction = json.loads((take / "correction_report.json").read_text(encoding="utf-8"))
            corrected = correction["results"]["corrected_initial"]
            export = json.loads((take / "export.json").read_text(encoding="utf-8"))
            raw = take / "initial_motion.bvh"
            cleaned = take / "corrected_initial_motion.bvh"
            contacts = take / "corrected_initial_contacts.npz"
            participants.append({
                "person_id": person["id"],
                "take": str(take),
                "frames": export["frames"],
                "fps": export["fps"],
                "raw_bvh": str(raw),
                "raw_bvh_sha256": sha256(raw),
                "cleaned_bvh": str(cleaned),
                "cleaned_bvh_sha256": sha256(cleaned),
                "contacts": str(contacts),
                "correction_warning": corrected.get("warning", ""),
                "exmr_seconds": receipt["elapsed"],
                "correction_seconds": correction["elapsed"],
                "peak_vram_allocated_gib": receipt.get("peak_vram_allocated_gib"),
            })
        complete = len(participants) == 2 and all(Path(item["raw_bvh"]).is_file() and Path(item["cleaned_bvh"]).is_file() and Path(item["contacts"]).is_file() for item in participants)
        automatic = "pass" if complete and all(not item["correction_warning"] for item in participants) else "fail"
        shared_scene = root / "exports" / clip_id / "blender" / "shared_mesh.blend"
        report = {
            "schema_version": 1,
            "type": "automatic_qc",
            "clip_id": clip_id,
            "clip_sha256": clips[clip_id]["sha256"],
            "model": "exmr",
            "status": automatic,
            "participants": participants,
            "shared_scene": str(shared_scene),
            "shared_scene_sha256": sha256(shared_scene),
            "visual_review": "pending",
        }
        report_path = root / "qc" / clip_id / "automatic.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        records.append({
            "clip_id": clip_id,
            "person_ids": [item["person_id"] for item in participants],
            "exmr_seconds": sum(item["exmr_seconds"] for item in participants),
            "correction_seconds": sum(item["correction_seconds"] for item in participants),
            "automatic_qc": automatic,
            "automatic_qc_path": str(report_path),
            "participants": participants,
        })
    payload = {
        "schema_version": 1,
        "measurement_scope": "pair_reconstruction",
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
