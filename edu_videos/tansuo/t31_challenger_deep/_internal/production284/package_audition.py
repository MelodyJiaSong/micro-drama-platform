"""Package the actual dialogue audio as an explicitly labelled local still-frame reel.

No paid video generation, no fabricated animation or listening approval.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[5]
TOPIC = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
REL = TOPIC.relative_to(ROOT).as_posix()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(argv, **kwargs):
    return subprocess.run(argv, check=True, encoding="utf-8", errors="replace", **kwargs)


def timestamp(t):
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def caption_chunks(text, lang):
    # Provisional caption timing follows measured whole-line audio, not ASR alignment.
    if lang == "zh":
        pieces = re.findall(r".{1,32}(?:[，。！？；、]|$)|.{1,32}", text)
        return pieces or [text]
    return textwrap.wrap(text, width=62, break_long_words=False, break_on_hyphens=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=["zh", "en"], default="zh")
    ap.add_argument("--render", action="store_true")
    args = ap.parse_args()
    lang = args.lang
    audio_file = TOPIC / ("audio_preview.en.json" if lang == "en" else "audio_preview.json")
    audio = read(audio_file)
    timeline_path = TOPIC / "audio/preview/visual-v2" / ("en" if lang == "en" else "") / "timeline.json"
    timeline = read(timeline_path)
    contexts = read(WORK / "contexts.json")["lines"]
    shots = timeline["shots"]
    assert len(shots) == 26 and sum(len(s["lines"]) for s in shots) == 36
    assert len(audio["cues"]) == 36
    out = TOPIC / "previews" / f"animatic_v2_{lang}"
    frames = out / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 17)
    inputs = []
    for shot, item in zip(shots, audio["items"]):
        key = shot.get("src", shot["id"])
        ids = [row["id"] for row in contexts if row["shot"] == key]
        frame_name = f"{shot['scene']}_{ids[0] if ids else key}.png"
        source = TOPIC / "_internal/reviews/visual2_lines_r3/materials/screen" / lang / frame_name
        assert source.is_file(), source
        item["image"] = source.relative_to(ROOT).as_posix()
        item["flag"] = "note"
        inputs.append({"shot": shot["id"], "path": source.relative_to(ROOT).as_posix(), "sha256": sha(source)})
        image = Image.open(source).convert("RGB")
        image.thumbnail((1280, 620), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (1280, 720), "#06111b")
        canvas.paste(image, ((1280 - image.width) // 2, (620 - image.height) // 2))
        draw = ImageDraw.Draw(canvas)
        label = "分镜预演 · 静帧参考 · 非Seedance成片" if lang == "zh" else "STORY REEL / STILL REFERENCES / NOT A SEEDANCE FILM"
        box = draw.textbbox((0, 0), label, font=font)
        width = box[2] - box[0]
        draw.rectangle((1280-width-27, 7, 1274, 35), fill="#06111b")
        draw.text((1280-width-20, 10), label, fill="#e9cc89", font=font)
        canvas.save(frames / f"{shot['id']}.png")
    put(audio_file, audio)
    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1280", "PlayResY: 720", "WrapStyle: 2", "", "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Default,Microsoft YaHei,27,&H00FFFFFF,&H00FFFFFF,&H00100B06,&H00100B06,0,0,0,0,100,100,0,0,1,1,0,2,55,55,14,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for cue in audio["cues"]:
        chunks = caption_chunks(cue["text"], lang)
        groups = [chunks[i:i+2] for i in range(0, len(chunks), 2)]
        lengths = [sum(len(v) for v in group) for group in groups]
        total_length = sum(lengths)
        cursor = cue["t"]
        for group, size in zip(groups, lengths):
            end = cursor + (cue["end"] - cue["t"]) * size / total_length
            content = (cue.get("who", "") + ": " if cue.get("who") else "") + r"\N".join(group)
            content = content.replace("{", "(").replace("}", ")")
            ass.append(f"Dialogue: 0,{timestamp(cursor)},{timestamp(end)},Default,,0,0,0,,{content}")
            cursor = end
    (out / "subtitles.ass").write_text("\n".join(ass)+"\n", encoding="utf-8-sig")
    concat = ["ffconcat version 1.0"]
    for shot in shots:
        if shot['id'] == 'R19' and (WORK/'bathymetry/orbit_receipt.json').is_file():
            orbit = read(WORK/'bathymetry/orbit_receipt.json')
            assert orbit['duration'] == shot['duration']
            for frame in [r for r in orbit['frames'] if f'/terrain_orbit/{lang}/' in r['path']]:
                relative = Path(frame['path']).relative_to(TOPIC.relative_to(ROOT)).as_posix()
                concat += [f"file '../../{relative}'", f"duration {1/orbit['fps']:.8f}"]
        else:
            concat += [f"file 'frames/{shot['id']}.png'", f"duration {shot['duration']}"]
    concat.append(f"file 'frames/{shots[-1]['id']}.png'")
    (out / "frames.ffconcat").write_text("\n".join(concat)+"\n", encoding="utf-8")
    output = out / "story_reel.mp4"
    if args.render:
        with (out / "encode.log").open("w", encoding="utf-8") as log:
            run(["ffmpeg", "-hide_banner", "-y", "-f", "concat", "-safe", "0", "-i", "frames.ffconcat",
                 "-i", str(ROOT / audio["audio"]), "-vf", "fps=24,ass=subtitles.ass", "-c:v", "libx264", "-preset", "veryfast",
                 "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "copy", "-t", str(timeline["total"]), "-movflags", "+faststart", output.name],
                cwd=out, stdout=log, stderr=log)
    if not output.is_file():
        print("Prepared", lang, "frames and subtitles; pass --render to encode")
        return
    probe = json.loads(run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(output)], capture_output=True).stdout)
    duration = float(probe["format"]["duration"])
    assert abs(duration - timeline["total"]) < .15
    assert {s["codec_type"] for s in probe["streams"]} >= {"audio", "video"}
    with (out / "decode.log").open("w", encoding="utf-8") as log:
        run(["ffmpeg", "-v", "error", "-i", str(output), "-f", "null", "-"], stdout=log, stderr=log)
    video_sha = sha(output)
    preview = {**audio, "version": f"animatic-v2-{lang}",
               "title": "深海探索 · 整集分镜预演 v2" if lang == "zh" else "Deep Ocean · Full story reel v2",
               "tagline": "静帧分镜＋本地三维地形巡游＋AI试听配音；动物动作、海水运动及Seedance特效尚未生成。",
               "video": output.relative_to(ROOT).as_posix(), "duration": duration,
               "state": "local_animatic_not_paid_video", "locked": False,
               "notes": [{"title": "当前范围", "items": ["26镜静帧预演，非Seedance动态成片；尚未锁片。", "字幕按逐句实测音频比例估时，未做远程ASR、实际回听或口型验收。", "他处动物与纵向放大3倍的区域地形已标识；无配乐、无音效。", "请审整集接话、发音、停顿、节奏；实际听过并同意后再提交收费动态镜头。"]}],
               "languages": [{"lang": "zh", "label": "中文"}, {"lang": "en", "label": "English"}]}
    preview.pop("audio", None)
    preview.pop("languages", None)
    put(out / "preview.json", preview)
    put(out / "receipt.json", {"version": preview["version"], "audio": audio["audio"], "audio_sha256": sha(ROOT/audio["audio"]),
                               "timeline": timeline_path.relative_to(ROOT).as_posix(), "timeline_sha256": sha(timeline_path),
                               "source_scripts": {name: sha(TOPIC/name) for name in ["script.md", "script.en.md"]},
                               "video_sha256": video_sha, "duration": duration, "frames": inputs,
                               "full_decode": "pass", "user_listened": False, "paid_video_generated": False,
                               "subtitle_timing": "estimated within measured whole-line audio; not ASR aligned"})
    print(json.dumps({"lang": lang, "duration": duration, "video": preview["video"], "sha256": video_sha}, ensure_ascii=False))


if __name__ == "__main__":
    main()
