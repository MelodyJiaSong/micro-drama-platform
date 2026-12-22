import argparse
import json
from pathlib import Path
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root")
    args = parser.parse_args()
    root = Path(args.root)
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError("ffmpeg and ffprobe are required")
    outputs = []
    for video in sorted(root.glob("clip_*/dual_screen.mp4")):
        probe = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(video)], capture_output=True, check=True)
        duration = float(json.loads(probe.stdout)["format"]["duration"])
        output = video.with_name("dual_contact.jpg")
        filt = f"fps=12/{max(duration, 0.001):.9f},scale=640:320,tile=4x3"
        subprocess.run([ffmpeg, "-v", "error", "-y", "-i", str(video), "-vf", filt, "-frames:v", "1", str(output)], check=True)
        outputs.append(str(output))
    print(json.dumps({"ok": True, "count": len(outputs), "outputs": outputs}, ensure_ascii=False))


if __name__ == "__main__":
    main()
