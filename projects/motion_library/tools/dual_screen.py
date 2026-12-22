import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frame_alignment_error(report, source_seconds):
    actual = report["frame_end"] - report["frame_start"] + 1
    expected = round(source_seconds * report["fps"])
    if abs(actual - expected) > 2:
        return f"Blender frame range {actual} does not match source {expected} frames at {report['fps']} fps"
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("reimport_report")
    parser.add_argument("output")
    parser.add_argument("--leading-shot", action="store_true")
    args = parser.parse_args()
    source = Path(args.source).resolve()
    report_path = Path(args.reimport_report).resolve()
    output = Path(args.output).resolve()
    report = json.loads(report_path.read_text(encoding="utf-8"))
    frames = [Path(item) for item in report["render_frames"]]
    if not frames or not all(path.is_file() for path in frames):
        raise RuntimeError("reimport render frames are missing")
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError("ffmpeg and ffprobe are required")
    probe = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(source)], capture_output=True, check=True)
    source_seconds = float(json.loads(probe.stdout)["format"]["duration"])
    covered_seconds = (report["frame_end"] - report["frame_start"] + 1) / report["fps"]
    output_frames = round(covered_seconds * 30)
    alignment_error = frame_alignment_error(report, covered_seconds if args.leading_shot else source_seconds)
    if alignment_error:
        raise RuntimeError(alignment_error)
    if args.leading_shot and covered_seconds > source_seconds + 2 / report["fps"]:
        raise RuntimeError("leading-shot coverage exceeds the source duration")
    output.parent.mkdir(parents=True, exist_ok=True)
    sequence = frames[0].parent / "%04d.png"
    source_filter = f"[1:v]trim=duration={covered_seconds:.9f}," if args.leading_shot else "[1:v]"
    command = [
        ffmpeg, "-v", "error", "-y",
        "-framerate", str(report["render_fps"]), "-i", str(sequence), "-i", str(source),
        "-filter_complex",
        "[0:v]fps=30,scale=640:640,setsar=1,setpts=PTS-STARTPTS[left];"
        + source_filter + "fps=30,scale=640:640:force_original_aspect_ratio=decrease,"
        "pad=640:640:(ow-iw)/2:(oh-ih)/2,setsar=1,setpts=PTS-STARTPTS[right];"
        "[left][right]hstack=inputs=2[out]",
        "-map", "[out]", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "fast",
        "-frames:v", str(output_frames), "-shortest", str(output),
    ]
    subprocess.run(command, check=True)
    evidence = {
        "schema_version": 1,
        "type": "dual_screen_visual",
        "source": str(source),
        "source_sha256": sha256(source),
        "reimport_report": str(report_path),
        "reimport_report_sha256": sha256(report_path),
        "preview": str(output),
        "preview_sha256": sha256(output),
        "layout": "reimport_left_source_right",
        "source_duration_seconds": source_seconds,
        "covered_source_seconds": covered_seconds,
        "output_frames": output_frames,
        "coverage_mode": "leading_continuous_shot" if args.leading_shot else "full_clip",
        "visual_review": "pending",
    }
    evidence_path = output.with_suffix(".json")
    evidence_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "preview": str(output), "evidence": str(evidence_path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
