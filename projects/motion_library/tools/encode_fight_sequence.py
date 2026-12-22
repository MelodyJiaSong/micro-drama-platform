import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("sequence_report")
    parser.add_argument("--ffmpeg", default=shutil.which("ffmpeg"))
    args = parser.parse_args()
    if not args.ffmpeg:
        raise RuntimeError("ffmpeg is required")
    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    report_path = Path(args.sequence_report).resolve()
    report = json.loads(report_path.read_text(encoding="utf-8"))
    output = report_path.parent
    frames = [Path(path) for path in report["render_frames"]]
    if not frames or not all(path.is_file() for path in frames):
        raise RuntimeError("rendered sequence frames are missing")
    preview = output / "preview.mp4"
    command = [
        args.ffmpeg, "-v", "error", "-y", "-framerate", str(report["render_fps"]),
        "-i", str(frames[0].parent / "%04d.png"), "-an", "-c:v", "libx264", "-crf", "18",
        "-preset", "fast", "-pix_fmt", "yuv420p", "-r", str(manifest["fps"]),
        "-frames:v", str(manifest["frames"]), str(preview),
    ]
    subprocess.run(command, check=True)
    transition = manifest.get("transition_frames", 0)
    panel_height = manifest.get("panel_height", 360)
    transition_seconds = transition / manifest["fps"]
    inputs = []
    filters = []
    for index, action in enumerate(manifest["actions"]):
        inputs.extend(["-i", action["source_video"]])
        start = (action.get("hold_frame", action["start_frame"]) - 1) / manifest["fps"]
        action_seconds = (action["end_frame"] - action["start_frame"]) / manifest["fps"]
        duration = 1 / manifest["fps"] if action.get("hold_frame") else action_seconds
        hold = f"tpad=stop_mode=clone:stop_duration={action_seconds - duration:.9f}," if action.get("hold_frame") else ""
        filters.append(
            f"[{index}:v]trim=start={start:.9f}:duration={duration:.9f},setpts=PTS-STARTPTS,{hold}"
            f"fps={manifest['fps']},scale=640:{panel_height}:force_original_aspect_ratio=decrease,"
            f"pad=640:{panel_height}:(ow-iw)/2:(oh-ih)/2,setsar=1,settb=AVTB,format=yuv420p[v{index}]"
        )
    current = "v0"
    for index in range(1, len(manifest["actions"])):
        target = f"x{index}"
        offset = (report["cuts"][index]["timeline_start"] - 1) / manifest["fps"]
        filters.append(f"[{current}][v{index}]xfade=transition=fade:duration={transition_seconds:.9f}:offset={offset:.9f}[{target}]")
        current = target
    filters.append(f"[{len(manifest['actions'])}:v]scale=640:{panel_height},setsar=1,fps={manifest['fps']}[main]")
    filters.append(f"[main][{current}]hstack=inputs=2[comparison]")
    comparison = output / "comparison.mp4"
    subprocess.run([
        args.ffmpeg, "-v", "error", "-y", *inputs, "-i", str(preview),
        "-filter_complex", ";".join(filters), "-map", "[comparison]", "-an", "-c:v", "libx264",
        "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", "-frames:v", str(manifest["frames"]), str(comparison),
    ], check=True)
    contact = output / "contact_sheet.jpg"
    subprocess.run([
        args.ffmpeg, "-v", "error", "-y", "-i", str(preview), "-vf",
        f"fps=12/{manifest['frames'] / manifest['fps']:.9f},scale=320:180,tile=4x3",
        "-frames:v", "1", str(contact),
    ], check=True)
    transition_sheet = output / "transitions.jpg"
    midpoints = [item["timeline_start"] + transition // 2 - 1 for item in report["cuts"][1:]]
    select = "+".join(f"eq(n\\,{frame})" for frame in midpoints)
    subprocess.run([
        args.ffmpeg, "-v", "error", "-y", "-i", str(preview), "-vf",
        f"select='{select}',scale=320:180,tile=4x3", "-frames:v", "1", str(transition_sheet),
    ], check=True)
    result = {
        "schema_version": 1,
        "preview": str(preview),
        "preview_sha256": hashlib.sha256(preview.read_bytes()).hexdigest(),
        "comparison": str(comparison),
        "comparison_sha256": hashlib.sha256(comparison.read_bytes()).hexdigest(),
        "contact_sheet": str(contact),
        "transition_sheet": str(transition_sheet),
        "frames": manifest["frames"],
        "fps": manifest["fps"],
        "source_reference": "same source ranges and crossfade timing; original footage on the right",
    }
    (output / "encode.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, **result}, ensure_ascii=False))


if __name__ == "__main__":
    main()
