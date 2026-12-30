"""按当前中文整集时间轴合成故事板粗剪，并接入已有动态镜头。"""
from __future__ import annotations

import hashlib
import json
import subprocess
import textwrap
from pathlib import Path
from typing import Any

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[3]
VERSION = "episode_animatic204"
CACHE = TOPIC / "renders" / VERSION / "zh"
SEGMENTS = CACHE / "segments"
OUTPUT = TOPIC / "renders" / "exports" / VERSION / "t01_inside_a_chip.zh.animatic204.mp4"
PREVIEW_DIR = TOPIC / "previews" / "episode_animatic_zh"
NATIVE_ID = "v6_24"
VFX_ID = "v6_04b"


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def probe(path: Path) -> dict[str, Any]:
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)
    ]))


def duration(path: Path) -> float:
    return float(probe(path)["format"]["duration"])


def stamp(seconds: float) -> str:
    centiseconds = round(seconds * 100)
    return f"{centiseconds // 360000}:{centiseconds // 6000 % 60:02}:{centiseconds // 100 % 60:02}.{centiseconds % 100:02}"


def ass_document(label: str, cues: list[dict[str, Any]], offset: float, end: float) -> str:
    result = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Noto Sans SC,28,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,48,48,20,1
Style: Label,Noto Sans SC,18,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,7,20,20,10,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    result += f"Dialogue: 0,0:00:00.00,{stamp(end)},Label,,0,0,0,,{label}\n"
    for cue in cues:
        start = max(0.0, float(cue["t"]) - offset)
        cue_end = min(end, float(cue["end"]) - offset)
        if cue_end <= start:
            continue
        speaker = "林" if cue.get("who") == "林工" else cue.get("who", "")
        text = f"{speaker}：{cue['text']}" if speaker else cue["text"]
        text = text.replace("{", "(").replace("}", ")").replace("\\", "/")
        caption = r"\N".join(textwrap.wrap(text, width=40))
        result += f"Dialogue: 1,{stamp(start)},{stamp(cue_end)},Caption,,0,0,0,,{caption}\n"
    return result


def run(command: list[str], cwd: Path | None = None) -> None:
    subprocess.run(command, check=True, cwd=cwd)


def encode_segment(index: int, item: dict[str, Any], cues: list[dict[str, Any]], audio: Path) -> tuple[Path, str]:
    shot_id = item["title"].split(" · ", 1)[0]
    native = TOPIC / "renders/exports/pilot720p/t01_inside_a_chip.hybrid189.mp4"
    target_duration = duration(native) if shot_id == NATIVE_ID else float(item["end"] - item["t"])
    source = native if shot_id == NATIVE_ID else ROOT / item.get("video", item["image"])
    kind = "native" if shot_id == NATIVE_ID else "vfx" if shot_id == VFX_ID else "storyboard"
    segment = SEGMENTS / f"{index:02d}_{shot_id}.mp4"
    receipt = segment.with_suffix(".json")
    fingerprint = hashlib.sha256(json.dumps({
        "script": sha(Path(__file__)), "source": rel(source), "source_sha256": sha(source),
        "audio_sha256": sha(audio), "start": item["t"], "duration": target_duration,
        "cues": cues, "kind": kind,
    }, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    if segment.is_file() and receipt.is_file() and read(receipt)["fingerprint"] == fingerprint:
        return segment, kind

    label = f"整集故事板粗剪 · 非成片 | {shot_id} · {index + 1}/29"
    if kind == "vfx":
        label = f"本地动态示意 · 未审 | {shot_id} · {index + 1}/29"
    ass = ass_document(label, cues, float(item["t"]), target_duration)
    subtitle = SEGMENTS / f"{index:02d}_{shot_id}.ass"
    temporary = SEGMENTS / f"{index:02d}_{shot_id}.partial.mp4"
    common = ["-c:v", "libx264", "-threads", "2", "-preset", "ultrafast", "-crf", "20",
              "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "160k",
              "-ar", "48000", "-ac", "2", "-movflags", "+faststart"]
    if kind == "native":
        run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-t", str(target_duration),
             "-vf", "fps=24,scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1",
             *common, str(temporary)])
    else:
        subtitle.write_text(ass, encoding="utf-8-sig")
        video_filter = f"scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x111820,setsar=1,ass={subtitle.name}"
        visual = ["-loop", "1", "-framerate", "24", "-i", str(source)] if kind == "storyboard" else ["-i", str(source)]
        run(["ffmpeg", "-v", "error", "-y", *visual, "-ss", str(item["t"]), "-t", str(target_duration),
             "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-t", str(target_duration),
             "-vf", video_filter, *common, str(temporary)], cwd=SEGMENTS)
    temporary.replace(segment)
    write(receipt, {"fingerprint": fingerprint, "duration": duration(segment), "kind": kind})
    return segment, kind


def main() -> None:
    source = read(TOPIC / "audio_preview.json")
    native_timeline = read(TOPIC / "production_timeline.hybrid189.json")
    audio = TOPIC / "audio/preview/preview.wav"
    if len(source["items"]) != 29 or len(source["chapters"]) != 7 or source["duration"] != 256.0:
        raise ValueError("整集输入必须是当前v6中文7场29镜、256秒")
    SEGMENTS.mkdir(parents=True, exist_ok=True)
    segments: list[Path] = []
    kinds: list[str] = []
    for index, item in enumerate(source["items"]):
        cues = [dict(cue) for cue in source["cues"] if float(cue["t"]) < item["end"] and float(cue["end"]) > item["t"]]
        segment, kind = encode_segment(index, item, cues, audio)
        segments.append(segment)
        kinds.append(kind)
        print(f"{index + 1}/29 {item['title']} {duration(segment):.6f}s", flush=True)

    concat = SEGMENTS / "concat.txt"
    concat.write_text("\n".join(f"file '{path.name}'" for path in segments), encoding="utf-8")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(".partial.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
         "-c", "copy", "-movflags", "+faststart", str(temporary)], cwd=SEGMENTS)
    info = probe(temporary)
    if {stream["codec_type"] for stream in info["streams"]} != {"video", "audio"}:
        raise ValueError("整集必须同时包含视频和音轨")
    temporary.replace(OUTPUT)
    total = duration(OUTPUT)

    offsets: list[float] = []
    elapsed = 0.0
    for segment in segments:
        offsets.append(elapsed)
        elapsed += duration(segment)
    items = []
    for index, (item, kind, offset) in enumerate(zip(source["items"], kinds, offsets)):
        end = offsets[index + 1] if index + 1 < len(offsets) else total
        badge = {"storyboard": "故事板", "vfx": "本地动态", "native": "原生试片"}[kind]
        items.append({
            "t": round(offset, 6), "end": round(end, 6), "title": item["title"],
            "subtitle": item["subtitle"], "badge": badge, "chapter": item["chapter"],
            "image": item["image"], "flag": "note" if kind == "native" else "pending",
            "note": "视觉审查通过；真实听感仍待用户确认。" if kind == "native" else "当前为整集故事板粗剪，未生成该镜正式实片。",
        })
    chapters = []
    for chapter in source["chapters"]:
        index = next(i for i, item in enumerate(source["items"]) if item["chapter"] == chapter["id"])
        chapters.append({"id": chapter["id"], "title": chapter["title"].split(" ", 1)[1], "t": round(offsets[index], 6)})
    preview = {
        "title": "探索 · 芯片：开关没有脑子，手机为什么会算 · 中文整集故事板粗剪",
        "tagline": "7场29镜 · 27镜故事板＋2镜动态 · v6_24保留Seedance原生音轨，其余使用整集预览配音 · 720p",
        "lang": "zh", "status": "episode_animatic_not_final_or_locked",
        "video": rel(OUTPUT), "video_sha256": sha(OUTPUT), "duration": total,
        "chapters": chapters, "items": items, "languages": [],
        "links": [
            {"label": "实际整集剪辑时间轴", "path": rel(TOPIC / f"production_timeline.{VERSION}.json")},
            {"label": "v6_24独立视觉审查", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/reviews/native189/actual_review/hybrid189_report.md"},
            {"label": "当前中文整集音频时间轴", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/audio/preview/timeline.json"},
            {"label": "整集播放技术验证", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/reviews/episode204/browser_verification.json"},
        ],
        "notes": [{
            "title": "观看范围与未完成项",
            "items": [
                "这是从头到尾连续播放的中文整集故事板粗剪，不是29个独立视频的连播入口，也不是已锁片成片。",
                "v6_04b为本地动态示意，v6_24接入已通过独立视觉审查的原生试片；其余27镜仍是故事板静帧配完整对白。",
                "v6_24实际片长14.178667秒，取代原计划13秒，后续镜头按实际剪辑顺延；原生音轨未改，未叠加第二份配音。",
                "本轮没有新增付费生成。整集动态制作、实际听感、独立整集审查与锁片均未完成。",
            ],
        }],
    }
    write(PREVIEW_DIR / "preview.json", preview)
    timeline = {
        "version": VERSION, "lang": "zh", "status": "episode_animatic_not_final_or_locked",
        "video": rel(OUTPUT), "sha256": sha(OUTPUT), "duration": total,
        "source_audio": rel(audio), "source_audio_sha256": sha(audio),
        "native_shot": NATIVE_ID, "native_video_sha256": sha(TOPIC / "renders/exports/pilot720p/t01_inside_a_chip.hybrid189.mp4"),
        "native_subtitles": native_timeline["subtitles"], "chapters": chapters,
        "shots": [{**item, "kind": kind} for item, kind in zip(items, kinds)],
        "paid_generation_calls": 0, "locked": False,
    }
    write(TOPIC / f"production_timeline.{VERSION}.json", timeline)
    print(json.dumps({"video": rel(OUTPUT), "duration": total, "sha256": sha(OUTPUT),
                      "preview": rel(PREVIEW_DIR / "preview.json")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
