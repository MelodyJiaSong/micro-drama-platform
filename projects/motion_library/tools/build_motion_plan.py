import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("reconstruction_queue")
    parser.add_argument("output")
    args = parser.parse_args()
    queue_path = Path(args.reconstruction_queue).resolve()
    root = queue_path.parent.parent
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    plans = []
    for job in queue["jobs"]:
        clip_id = Path(job[1]).parent.name
        workspace = Path(job[job.index("--project") + 1])
        pair = "--find-person" in job
        exports = root / "exports" / clip_id
        blend = exports / "blender" / "shared_mesh.blend" if pair else exports / "blender" / "scene" / "scene.blend"
        if pair:
            artifacts = {
                "fbx": str(exports / "root_cleaned_mesh"),
                "source": str(exports / "root_raw"),
                "in_place": str(exports / "in_place"),
                "blend": str(blend),
                "shared_scene": str(blend),
                "native": str(workspace / "exmr"),
                "contacts": str(root / "reviews" / "person_selection.json"),
                "preview": str(root / "previews" / clip_id / "dual_screen.mp4"),
            }
            parameters = {"camera": "static", "rife": False, "person_ids": [job[index + 1] for index, value in enumerate(job) if value == "--person"]}
        else:
            model = workspace / "exmr"
            receipt = json.loads((model / "exmr_receipt.json").read_text(encoding="utf-8"))
            artifacts = {
                "fbx": str(exports / "root_cleaned_mesh.fbx"),
                "source": str(exports / "root_raw.fbx"),
                "in_place": str(exports / "in_place.fbx"),
                "blend": str(blend),
                "native": str(model / "corrected_initial_motion.bvh"),
                "contacts": str(model / "corrected_initial_contacts.npz"),
                "preview": str(root / "previews" / clip_id / "dual_screen.mp4"),
            }
            parameters = {"camera": "static", "rife": False, "smoothing": receipt["identity"]["options"]["smoothing"], "correction": "normal"}
        plans.append({
            "clip_id": clip_id,
            "model": "exmr",
            "workspace": str(workspace),
            "artifacts": artifacts,
            "pipeline": {"engine": "rgbmocap", "model": "exmr", "version": "receipt-v2", "parameters": parameters},
        })
    output = Path(args.output)
    output.write_text(json.dumps(plans, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "motions": len(plans), "output": str(output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
