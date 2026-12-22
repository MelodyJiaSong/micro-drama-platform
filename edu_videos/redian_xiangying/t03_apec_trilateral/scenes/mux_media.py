from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import edu_video as ev


def run(args: list[str]) -> None:
    result = subprocess.run(args, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(result.stderr[-4000:])


def mux(lang: str, bgm: Path | None) -> None:
    topic = ev.Topic(TOPIC, lang)
    timeline = json.loads(topic.timeline_path.read_text(encoding="utf-8"))
    final = TOPIC / "final"
    final.mkdir(exist_ok=True)
    work = topic.render_dir
    concat, audio_concat = work / "concat.txt", work / "concat_audio.txt"
    audio_concat.write_text("".join(f"file '{(topic.audio_dir / f'{sid}.wav').as_posix()}'\n" for sid in timeline["segments"]), encoding="utf-8")
    fitted_paths = []
    for sid, seg in timeline["segments"].items():
        source = (topic.package_dir if "card" in seg else work) / f"{sid}.mp4"
        fingerprint = hashlib.sha256(source.read_bytes()).hexdigest()[:16]
        fitted = work / f"{sid}_{fingerprint}_fit.mp4"
        fitted_paths.append(fitted)
        if fitted.exists() and abs(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "csv=p=0", str(fitted)], check=True, capture_output=True, text=True, encoding="utf-8").stdout) - float(seg["duration"])) <= 1.5 / ev.FPS:
            continue
        pad = max(float(seg["duration"]) - float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "csv=p=0", str(source)], check=True, capture_output=True, text=True, encoding="utf-8").stdout), 0)
        run(["ffmpeg", "-y", "-v", "error", "-i", str(source), "-vf",
             f"scale=1920:1080,tpad=stop_mode=clone:stop_duration={pad:.4f},fps={ev.FPS}", "-t", f"{seg['duration']:.4f}",
             "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", str(fitted)])
    concat.write_text("".join(f"file '{path.as_posix()}'\n" for path in fitted_paths), encoding="utf-8")
    srt = final / f"{topic.stem}.srt"
    ev.write_srt(topic, srt)
    subtitle = srt.as_posix().replace(":", r"\:")
    fonts = ev.SUB_FONTS_DIR.as_posix().replace(":", r"\:")
    style = "FontName=MiSans,FontSize=20,PrimaryColour=&H001F1D1D,OutlineColour=&H00FFFFFF,BorderStyle=1,Outline=0.8,Shadow=0,MarginV=22"
    args = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
            "-f", "concat", "-safe", "0", "-i", str(audio_concat)]
    voice = "[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000"
    if bgm:
        args += ["-stream_loop", "-1", "-i", str(bgm)]
        fade = max(timeline["total"] - 3, 0)
        mix = (f"{voice},asplit=2[v][key];[2:a]aresample=48000,volume=-24dB,atrim=0:{timeline['total']},"
               f"afade=t=in:d=2,afade=t=out:st={fade}:d=3[m];[m][key]sidechaincompress=threshold=0.03:ratio=8:attack=30:release=500[d];"
               "[v][d]amix=inputs=2:normalize=0:duration=first[a]")
    else:
        mix = f"{voice}[a]"
    out = final / f"{topic.stem}.mp4"
    args += ["-filter_complex", f"[0:v]subtitles='{subtitle}':fontsdir='{fonts}':force_style='{style}'[vo];{mix}",
             "-map", "[vo]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out.with_suffix(".tmp.mp4"))]
    run(args)
    out.with_suffix(".tmp.mp4").replace(out)
    run(["ffmpeg", "-v", "error", "-xerror", "-i", str(out), "-f", "null", "-"])
    ev.cmd_preview(topic)
    print(out, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["zh", "en"], default="zh")
    parser.add_argument("--bgm", type=Path)
    args = parser.parse_args()
    mux(args.lang, args.bgm)
