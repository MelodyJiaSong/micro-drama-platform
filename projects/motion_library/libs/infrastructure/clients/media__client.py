import json
from pathlib import Path
import shutil
import subprocess
import tempfile


class MediaClient:
    def probe(self, source: Path, output: Path) -> dict:
        command = [self._tool("ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(source)]
        result = subprocess.run(command, capture_output=True, check=True)
        data = json.loads(result.stdout)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(result.stdout)
        video = next((stream for stream in data["streams"] if stream["codec_type"] == "video"), None)
        if video is None:
            raise ValueError(f"no video stream: {source}")
        return {
            "container": data.get("format", {}).get("format_name", ""), "codec": video.get("codec_name", ""),
            "width": video.get("width"), "height": video.get("height"), "fps": video.get("avg_frame_rate", ""),
            "duration": float(video.get("duration", data.get("format", {}).get("duration", 0))),
            "frames": int(video["nb_frames"]) if video.get("nb_frames", "").isdigit() else None,
        }

    def contact_sheet(self, source: Path, output: Path, duration: float, count: int = 12) -> list[float]:
        times = [duration * (index + 0.5) / count for index in range(count)]
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="contact_", dir=output.parent) as temporary:
            for index, seconds in enumerate(times):
                frame = Path(temporary) / f"{index:02d}.jpg"
                command = [
                    self._tool("ffmpeg"), "-v", "error", "-y", "-ss", f"{seconds:.6f}",
                    "-i", str(source), "-vf", "scale=320:-2", "-frames:v", "1", str(frame),
                ]
                subprocess.run(command, check=True)
            subprocess.run([
                self._tool("ffmpeg"), "-v", "error", "-y", "-framerate", "1",
                "-i", str(Path(temporary) / "%02d.jpg"), "-vf", "tile=4x3", "-frames:v", "1", str(output),
            ], check=True)
        output.with_suffix(".json").write_text(json.dumps({"times_seconds": times}, indent=2), encoding="utf-8")
        return times

    def review_sheets(self, source: Path, output_dir: Path, interval: float) -> None:
        output_dir.mkdir(parents=True, exist_ok=True)
        result = subprocess.run([
            self._tool("ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(source),
        ], capture_output=True, check=True)
        data = json.loads(result.stdout)
        video = next(stream for stream in data["streams"] if stream["codec_type"] == "video")
        duration = float(video.get("duration", data["format"]["duration"]))
        times = [index * interval for index in range(int(duration / interval))]
        with tempfile.TemporaryDirectory(prefix="review_", dir=output_dir) as temporary:
            for page, offset in enumerate(range(0, len(times), 12), 1):
                for index, seconds in enumerate(times[offset:offset + 12]):
                    hours = int(seconds // 3600)
                    minutes = int(seconds % 3600 // 60)
                    label = f"{hours:02d}\\:{minutes:02d}\\:{seconds % 60:06.3f}"
                    frame = Path(temporary) / f"{index:02d}.jpg"
                    filt = f"scale=320:-2,drawtext=text='{label}':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.65"
                    subprocess.run([
                        self._tool("ffmpeg"), "-v", "error", "-y", "-ss", f"{seconds:.6f}",
                        "-i", str(source), "-vf", filt, "-frames:v", "1", str(frame),
                    ], check=True)
                subprocess.run([
                    self._tool("ffmpeg"), "-v", "error", "-y", "-framerate", "1",
                    "-i", str(Path(temporary) / "%02d.jpg"), "-vf", "tile=4x3", "-frames:v", "1",
                    str(output_dir / f"review_{page:03d}.jpg"),
                ], check=True)

    def cut(self, source: Path, output: Path, start: float, end: float) -> None:
        output.parent.mkdir(parents=True, exist_ok=True)
        command = [self._tool("ffmpeg"), "-v", "error", "-y", "-i", str(source), "-ss", f"{start:.6f}", "-t", f"{end - start:.6f}", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-c:a", "aac", str(output)]
        subprocess.run(command, check=True)

    @staticmethod
    def _tool(name: str) -> str:
        path = shutil.which(name)
        if not path:
            raise RuntimeError(f"{name} not found")
        return path
