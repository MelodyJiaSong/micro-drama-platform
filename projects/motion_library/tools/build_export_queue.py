import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("reconstruction_queue")
    parser.add_argument("output")
    args = parser.parse_args()
    source = Path(args.reconstruction_queue)
    queue = json.loads(source.read_text(encoding="utf-8"))
    jobs = []
    preview_jobs = []
    for reconstruction in queue["jobs"]:
        video = Path(reconstruction[1])
        clip_id = video.parent.name
        project = str(Path(reconstruction[reconstruction.index("--project") + 1]))
        exports = Path(args.output).parent.parent / "exports" / clip_id
        preview = Path(args.output).parent.parent / "previews" / clip_id / "3d.mp4"
        pair = "--find-person" in reconstruction
        selections = ["--all-takes"]
        if pair:
            selections = [item for index, value in enumerate(reconstruction) if value == "--person" for item in (value, reconstruction[index + 1])]
        outputs = [
            ("initial", "root_raw.fbx", False, False),
            ("corrected_initial", "root_cleaned.fbx", False, False),
            ("corrected_initial", "root_cleaned_mesh.fbx", False, True),
            ("corrected_initial", "in_place.fbx", True, True),
        ]
        for result, filename, in_place, mesh in outputs:
            destination = exports / filename
            if pair:
                destination = exports / filename.removesuffix(".fbx")
                if destination.is_dir() and any(destination.glob("*.fbx")):
                    continue
            elif destination.is_file():
                continue
            job = ["export", project, "--model", "exmr", *selections, "--result", result, "--format", "fbx"]
            job.extend(["--output-dir" if pair else "--output", str(destination)])
            if mesh:
                job.extend(["--fbx-profile", "ue5_mannequin", "--ue5-target", "quinn", "--include-mesh"])
            if in_place:
                job.append("--in-place")
            jobs.append(job)
        blend = ["export", project, "--model", "exmr", *selections, "--result", "corrected_initial", "--format", "blend", "--output", str(exports / "blender" / "scene.blend")]
        if "--find-person" in reconstruction:
            blend.append("--combined")
        if not (exports / "blender" / "scene" / "scene.blend").is_file():
            jobs.append(blend)
        if not preview.is_file():
            preview_jobs.append(["preview", project, "--model", "exmr", "--output", str(preview)])
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"version": 1, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
    preview_queue = target.with_name(target.name.replace("export", "preview"))
    preview_queue.write_text(json.dumps({"version": 1, "jobs": preview_jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "jobs": len(jobs), "preview_jobs": len(preview_jobs), "output": str(target), "preview_output": str(preview_queue)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
