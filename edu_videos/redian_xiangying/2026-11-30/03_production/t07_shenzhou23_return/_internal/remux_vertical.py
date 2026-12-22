from pathlib import Path
import argparse
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[4]
STEM = "t07_shenzhou23_return"


def run(lang: str) -> None:
    suffix = ".en" if lang == "en" else ""
    timeline_path = ROOT / f"timeline{suffix}.json"
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    render_dir = ROOT / ("renders/en" if lang == "en" else "renders")
    final = ROOT / "final"
    repair_audio = ROOT / "audio/repair/l04_r06/zh_voice_86.wav"
    source_audio = repair_audio if lang == "zh" and repair_audio.is_file() else final / f"{STEM}{suffix}.wide.mp4"
    audio_args = ["-c:a", "aac", "-b:a", "192k"] if source_audio.suffix == ".wav" else ["-c:a", "copy"]
    subtitles = final / f"{STEM}{suffix}.srt"
    output = final / f"{STEM}{suffix}.native.mp4"
    sub = subtitles.as_posix().replace(":", r"\:")
    fonts = (REPO / ".cache/fonts/misans").as_posix().replace(":", r"\:")
    style = (
        "FontName=MiSans,FontSize=11,Bold=0,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H001F1D1D,BorderStyle=1,Outline=1,Shadow=0,MarginV=10,Alignment=2"
    )
    inputs = []
    filters = []
    keys = list(timeline["segments"])
    for index, key in enumerate(keys):
        inputs += ["-i", str(render_dir / f"{key}.mp4")]
        filters.append(f"[{index}:v]fps=30,setsar=1,setpts=PTS-STARTPTS[v{index}]")
    filters.append("".join(f"[v{index}]" for index in range(len(keys))) + f"concat=n={len(keys)}:v=1:a=0[cat]")
    filters.append(
        f"[cat]scale=972:1728:flags=lanczos,pad=1080:1920:54:0:color=0x071321,"
        f"subtitles='{sub}':fontsdir='{fonts}':force_style='{style}'[v]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            *inputs,
            "-i", str(source_audio),
            "-filter_complex", ";".join(filters),
            "-map", "[v]", "-map", f"{len(keys)}:a:0",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
            *audio_args, "-t", str(timeline["total"]), str(output),
        ],
        check=True,
    )
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["zh", "en"], default="zh")
    run(parser.parse_args().lang)
