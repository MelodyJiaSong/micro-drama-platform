import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("output")
    args = parser.parse_args()
    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    root = manifest_path.parent.parent
    catalog = json.loads((root / "catalog" / "catalog.json").read_text(encoding="utf-8"))
    registered = {item["clip_id"]: item["motion_id"] for item in catalog["motions"] if item["model"] == "exmr"}
    next_motion_number = max((int(item["motion_id"].rsplit("_", 1)[1]) for item in catalog["motions"]), default=0) + 1
    plans = []
    reviews = []
    for action in sorted(manifest["actions"], key=lambda item: item["clip_id"]):
        clip_id = action["clip_id"]
        sword = root / "qc" / clip_id / "sword"
        report_path = sword / "reimport.json"
        if clip_id in registered and not report_path.is_file():
            continue
        workspace = root / "workspaces" / ("clip_0057_single" if clip_id == "clip_0057" else clip_id)
        exports = root / "exports" / clip_id
        report = json.loads(report_path.read_text(encoding="utf-8"))
        preview = root / "previews" / clip_id / "dual_screen.mp4"
        evidence_path = preview.with_suffix(".json")
        receipt = json.loads((workspace / "exmr" / "exmr_receipt.json").read_text(encoding="utf-8"))
        artifacts = {
            "fbx": str(exports / "root_cleaned_mesh.fbx"),
            "source": str(exports / "root_raw.fbx"),
            "in_place": str(exports / "in_place.fbx"),
            "blend": str(sword / "sequence.blend"),
            "native": str(workspace / "exmr" / "corrected_initial_motion.bvh"),
            "contacts": str(workspace / "exmr" / "corrected_initial_contacts.npz"),
            "preview": str(preview),
            "props": report["props"],
            "grips": report["grips"],
        }
        for path in artifacts.values():
            if not Path(path).is_file():
                raise FileNotFoundError(path)
        automatic_path = sword / "automatic.json"
        automatic = {
            "schema_version": 1,
            "type": "automatic_qc",
            "status": "pass",
            "clip_id": clip_id,
            "source_fbx_sha256": hashlib.sha256(Path(artifacts["in_place"]).read_bytes()).hexdigest(),
            "reimport_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest(),
            "preview_sha256": hashlib.sha256(preview.read_bytes()).hexdigest(),
            "frames": report["frames"],
            "fps": report["fps"],
            "finite_sword_positions": report["finite_sword_positions"],
            "sword_mesh_present": "JianBlade" in report["mesh_objects"],
            "visual_review": "pending",
        }
        if not automatic["finite_sword_positions"] or not automatic["sword_mesh_present"]:
            raise RuntimeError(f"invalid sword evidence: {clip_id}")
        automatic_path.write_text(json.dumps(automatic, ensure_ascii=False, indent=2), encoding="utf-8")
        evidence = [
            {"type": "automatic_qc", "path": str(automatic_path)},
            {"type": "blender_reimport", "path": str(report_path)},
            {"type": "dual_screen_visual", "path": str(evidence_path)},
        ]
        plans.append({
            "clip_id": clip_id,
            "model": "exmr",
            "workspace": str(workspace),
            "artifacts": artifacts,
            "pipeline": {"engine": "rgbmocap", "model": "exmr", "version": "receipt-v2+sword-v1", "parameters": {"camera": "static", "rife": False, "smoothing": receipt["identity"]["options"]["smoothing"], "correction": "normal", "prop": "right_hand_jian"}},
        })
        motion_id = registered.get(clip_id, f"motion_{next_motion_number + len(plans) - 1:04d}")
        reviews.append({"motion_id": motion_id, "automatic": "pass", "visual": "pending", "eligible": True, "reason": "人物和独立宝剑网格已回导，剑轨迹由右手骨骼驱动；尚未独立视觉审查，不批准入库。", "evidence": evidence})
    Path(args.output).write_text(json.dumps(plans, ensure_ascii=False, indent=2), encoding="utf-8")
    review_path = Path(args.output).with_name(Path(args.output).name.replace("motion_plan", "motion_qc_pending"))
    review_path.write_text(json.dumps(reviews, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "motions": len(plans), "output": args.output, "review": str(review_path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
