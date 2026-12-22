import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("visual_report")
    parser.add_argument("catalog")
    parser.add_argument("output")
    args = parser.parse_args()
    visual = json.loads(Path(args.visual_report).read_text(encoding="utf-8"))
    catalog_path = Path(args.catalog).resolve()
    root = catalog_path.parent.parent
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    clips = {item["clip_id"]: item for item in catalog["clips"]}
    motions = {item["clip_id"]: item for item in catalog["motions"]}
    reviews = []
    for result in visual["results"]:
        clip_id = result["clip_id"]
        motion = motions[clip_id]
        automatic_path = root / "qc" / clip_id / "automatic.json"
        automatic = json.loads(automatic_path.read_text(encoding="utf-8"))
        automatic["visual_review"] = result["visual"]
        automatic["visual_reviewer"] = visual["reviewer"]
        automatic["visual_reviewed_at"] = visual["reviewed_at"]
        automatic_path.write_text(json.dumps(automatic, ensure_ascii=False, indent=2), encoding="utf-8")
        dual_path = root / "previews" / clip_id / "dual_screen.json"
        dual = json.loads(dual_path.read_text(encoding="utf-8"))
        dual.update({"visual_review": result["visual"], "reviewer": visual["reviewer"], "reviewed_at": visual["reviewed_at"], "reason": result["reason"]})
        dual_path.write_text(json.dumps(dual, ensure_ascii=False, indent=2), encoding="utf-8")
        reviews.append({
            "motion_id": motion["motion_id"],
            "automatic": automatic["status"],
            "visual": result["visual"],
            "reviewer": visual["reviewer"],
            "reviewed_at": visual["reviewed_at"],
            "eligible": clips[clip_id]["category"] != "weapon" or all(motion["artifacts"].get(key) for key in ("props", "grips")),
            "reason": result["reason"],
            "evidence": [
                {"type": "automatic_qc", "path": str(automatic_path)},
                {"type": "blender_reimport", "path": str(root / "qc" / clip_id / "reimport" / "reimport.json")},
                {"type": "dual_screen_visual", "path": str(root / "previews" / clip_id / "dual_screen.json")},
            ],
        })
    output = Path(args.output)
    output.write_text(json.dumps(reviews, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "reviews": len(reviews), "output": str(output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
