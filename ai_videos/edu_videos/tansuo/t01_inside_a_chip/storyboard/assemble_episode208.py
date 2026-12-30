"""按真实参考录音与原生片段建立整集时间轴、试听和最终合成。"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[3]
VERSION = "review220" if (SB / "plan_v7.json").is_file() else "review208"
FOLLOWUP = 220 if VERSION == "review220" else 208
PLAN_PATH = SB / ("plan_v7.json" if VERSION == "review220" else "plan_v6.json")
AUDIO_ROOT = TOPIC / "audio" / f"reference{FOLLOWUP}"
WORK = TOPIC / "renders" / VERSION
OUTPUT = TOPIC / "renders" / "exports" / VERSION / f"t01_inside_a_chip.zh.{VERSION}.mp4"
PREVIEW_DIR = TOPIC / "previews" / f"{VERSION}_zh"
NATIVE_ID = None if VERSION == "review220" else "v6_24"
NATIVE_LINES = set() if VERSION == "review220" else {"l29", "l30"}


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
    return json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]))


def seconds(path: Path) -> float:
    return float(probe(path)["format"]["duration"])


def run(command: list[str], cwd: Path | None = None) -> None:
    subprocess.run(command, cwd=cwd, check=True)


def timeline() -> dict[str, Any]:
    plan = read(PLAN_PATH)
    takes = {job["id"]: job for job in read(AUDIO_ROOT / "run.json")["jobs"]}
    native = read(TOPIC / "production_timeline.hybrid189.json") if NATIVE_ID else {"subtitles": []}
    shots = []
    subtitles = []
    elapsed = 0.0
    for scene in plan["scenes"]:
        for source in scene["shots"]:
            shot_id = source["id"]
            duration = float(native["final_duration"]) if shot_id == NATIVE_ID else 0.0
            lines = []
            if shot_id == NATIVE_ID:
                for index, source_row in enumerate(native["subtitles"]):
                    lines.append({"id": ["l29", "l30"][index], "speaker": source_row["speaker"], "text": source_row["text"],
                                  "start": float(source_row["start"]), "end": float(source_row["end"])})
            else:
                cursor = 0.6
                for line_id in source["lines"]:
                    job = takes[line_id]
                    wav = TOPIC / job["wav"]
                    length = seconds(wav)
                    row = {"id": line_id, "speaker": "林" if job["speaker"] == "林" else "阿凯", "text": job["expected_text"],
                           "start": round(cursor, 6), "end": round(cursor + length, 6), "audio": job["wav"], "sha256": job["sha256"]}
                    lines.append(row)
                    cursor += length + 0.35
                duration = max(float(source.get("min", 4)), cursor - 0.35 + 0.8 if lines else 0.0)
            shots.append({"id": shot_id, "scene": scene["id"], "title": source["title"], "offset": round(elapsed, 6),
                          "duration": round(duration, 6), "lines": lines, "image": source["image"],
                          "kind": "native" if shot_id == NATIVE_ID else "dynamic"})
            for row in lines:
                subtitles.append({"shot": shot_id, **row, "start": round(elapsed + row["start"], 6), "end": round(elapsed + row["end"], 6)})
            elapsed += duration
    chapters = []
    for scene in plan["scenes"]:
        first = next(shot for shot in shots if shot["scene"] == scene["id"])
        chapters.append({"id": scene["id"], "title": scene["location"], "t": first["offset"]})
    endcard = {"id": "endcard", "scene": "c07", "title": "来源与示意说明", "offset": round(elapsed, 6),
               "duration": 8.0, "lines": [], "image": None, "kind": "endcard"}
    shots.append(endcard)
    voice_policy = f"{len(takes)}句使用角色原始中文声样经媒体服务生成的参考配音；旧preview TTS为0秒"
    if NATIVE_ID:
        voice_policy += "；l29/l30保留v6_24原生音轨"
    return {"version": VERSION, "lang": "zh", "status": "audio_ready_for_user_listening",
            "duration": round(elapsed + 8.0, 6), "chapters": chapters, "shots": shots, "subtitles": subtitles,
            "voice_policy": voice_policy, "old_preview_tts_seconds": 0, "endcard_seconds": 8}


def audio_segments(data: dict[str, Any]) -> list[Path]:
    directory = WORK / "audio_segments"
    directory.mkdir(parents=True, exist_ok=True)
    outputs = []
    for index, shot in enumerate(data["shots"]):
        target = directory / f"{index:02d}_{shot['id']}.wav"
        outputs.append(target)
        if target.is_file() and abs(seconds(target) - shot["duration"]) < 0.05:
            continue
        if shot["kind"] == "native":
            source = TOPIC / "renders/exports/pilot720p/t01_inside_a_chip.hybrid189.mp4"
            run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-map", "0:a:0", "-t", str(shot["duration"]),
                 "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(target)])
            continue
        if not shot["lines"]:
            run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                 "-t", str(shot["duration"]), "-c:a", "pcm_s16le", str(target)])
            continue
        command = ["ffmpeg", "-v", "error", "-y"]
        filters = []
        labels = []
        for index2, row in enumerate(shot["lines"]):
            source = TOPIC / row["audio"]
            command += ["-i", str(source)]
            delay = round(row["start"] * 1000)
            filters.append(f"[{index2}:a]adelay={delay}|{delay},apad[a{index2}]")
            labels.append(f"[a{index2}]")
        filters.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad,atrim=0:{shot['duration']}[out]")
        command += ["-filter_complex", ";".join(filters), "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(target)]
        run(command)
    return outputs


def build_audio(data: dict[str, Any]) -> Path:
    segments = audio_segments(data)
    concat = segments[0].parent / "audio_concat.txt"
    concat.write_text("\n".join(f"file '{path.name}'" for path in segments), encoding="utf-8")
    target = AUDIO_ROOT / "preview.m4a"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(target)], cwd=segments[0].parent)
    return target


def audio_preview(data: dict[str, Any], audio: Path) -> None:
    items = []
    for shot in data["shots"]:
        items.append({"t": shot["offset"], "end": round(shot["offset"] + shot["duration"], 6),
                      "title": f"{shot['id']} · {shot['title']}", "chapter": shot["scene"],
                      "subtitle": " / ".join(f"{row['speaker']}：{row['text']}" for row in shot["lines"]) or "无对白",
                      "badge": "原生" if shot["kind"] == "native" else "参考配音" if shot["kind"] == "dynamic" else "片尾",
                      "image": f"ai_videos/edu_videos/tansuo/t01_inside_a_chip/storyboard/{shot['image']}" if shot["image"] else None})
    cues = [{"t": row["start"], "end": row["end"], "who": row["speaker"], "text": row["text"]} for row in data["subtitles"]]
    native_note = "；l29/l30保留原生表演" if NATIVE_ID else ""
    generated_count = sum(len(shot["lines"]) for shot in data["shots"] if shot["kind"] != "native")
    preview = {"title": "探索 · 芯片 · 新版中文整集试听", "tagline": "角色原始声样参考配音；旧preview TTS已移除",
               "audio": rel(audio), "duration": data["duration"], "chapters": data["chapters"], "items": items, "cues": cues,
               "lang": "zh", "notes": [{"title": "听审范围", "items": [
                   f"这是新版整集音频，不是旧TTS试听。林、凯分别使用各自原始中文声样经media_generation_service生成{generated_count}句{native_note}。",
                   "请确认说话人、音色、硅/六纳米/电压与二进制数字读音、接话、停顿和自然度。远程ASR只用于文本核对，不代替你的实际听审。"]}]}
    write(TOPIC / "previews" / f"reference{FOLLOWUP}_audio" / "audio_preview.json", preview)
    write(TOPIC / f"audio_preview.reference{FOLLOWUP}.json", preview)


LIVE_SOURCES = {
    "v6_01": ["renders/seedance_720p/c01/s1/take03/video.mp4", "renders/seedance_720p/c01/s2-2/take01/video.mp4", "renders/seedance_720p/c01/s3-2/take01/video.mp4"],
    "v6_02": ["renders/seedance_720p/c01/s2-2/take01/video.mp4", "renders/seedance_720p/c01/s1/take03/video.mp4"],
    "v6_03": ["renders/seedance_720p/c01/s3-2/take01/video.mp4"],
    "v6_28": ["renders/seedance_720p/c01/s2-2/take01/video.mp4", "renders/seedance_720p/c01/s3-2/take01/video.mp4"],
}
LIVE_CROPS = {
    "renders/seedance_720p/c01/s2-2/take01/video.mp4": "crop=280:600:600:60",
    "renders/seedance_720p/c01/s3-2/take01/video.mp4": "crop=640:360:320:300",
}
LIVE_DURATIONS = {"renders/seedance_720p/c01/s1/take03/video.mp4": 3.0}


def video_segment(shot: dict[str, Any], audio: Path) -> Path:
    target = WORK / "mux_segments" / f"{shot['id']}.mp4"
    target.parent.mkdir(parents=True, exist_ok=True)
    duration = shot["duration"]
    common = ["-map", "0:v:0", "-map", "1:a:0", "-t", str(duration), "-c:v", "libx264", "-threads", "2",
              "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "160k",
              "-ar", "48000", "-ac", "2", "-movflags", "+faststart"]
    if shot["kind"] == "native":
        source = TOPIC / "renders/exports/pilot720p/t01_inside_a_chip.hybrid189.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-i", str(audio), *common, str(target)])
        return target
    if shot["id"] in LIVE_SOURCES:
        inputs = [TOPIC / path for path in LIVE_SOURCES[shot["id"]]]
        command = ["ffmpeg", "-v", "error", "-y"]
        for source in inputs:
            command += ["-i", str(source)]
        video_filter = ""
        for index, source_id in enumerate(LIVE_SOURCES[shot["id"]]):
            crop = f"{LIVE_CROPS[source_id]}," if source_id in LIVE_CROPS else ""
            trim = f"trim=duration={LIVE_DURATIONS[source_id]},setpts=PTS-STARTPTS," if source_id in LIVE_DURATIONS else ""
            video_filter += f"[{index}:v]{trim}{crop}fps=24,scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,setsar=1[v{index}];"
        video_filter += "".join(f"[v{index}]" for index in range(len(inputs))) + f"concat=n={len(inputs)}:v=1:a=0[v]"
        command += ["-i", str(audio), "-filter_complex", video_filter, "-map", "[v]", "-map", f"{len(inputs)}:a:0", *common[2:], str(target)]
        run(command)
        return target
    import episode_vfx208
    source = episode_vfx208.build(shot["id"], duration)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-i", str(audio), *common, str(target)])
    return target


def stamp(value: float) -> str:
    centiseconds = round(value * 100)
    return f"{centiseconds // 360000}:{centiseconds // 6000 % 60:02}:{centiseconds // 100 % 60:02}.{centiseconds % 100:02}"


def caption_chunks(row: dict[str, Any]) -> list[str]:
    speaker = row["speaker"]
    text = f"{speaker}：{row['text']}"
    sentences = re.findall(r"[^。！？]+[。！？]|[^。！？]+$", text)
    chunks = []
    for sentence in sentences:
        if len(sentence) <= 48:
            chunks.append(sentence)
            continue
        parts = re.findall(r"[^，；：]+[，；：]|[^，；：]+$", sentence)
        current = ""
        for part in parts:
            if current and len(current + part) > 48:
                chunks.append(current)
                current = part
            else:
                current += part
        if current:
            chunks.append(current)
    return [chunk for chunk in chunks if chunk.strip()]


def wrap_caption(text: str) -> str:
    if len(text) <= 24:
        return text
    midpoint = len(text) // 2
    candidates = [index for index, char in enumerate(text) if char in "，、；： "] 
    split = min(candidates, key=lambda index: abs(index - midpoint)) if candidates else midpoint
    return text[:split + 1].strip() + r"\N" + text[split + 1:].strip()


def subtitles_ass(data: dict[str, Any]) -> Path:
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,MiSans,32,&H00FFFFFF,&H00FFFFFF,&H00101820,&H00101820,-1,0,0,0,100,100,0,0,1,2,0,2,55,55,20,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for row in data["subtitles"]:
        chunks = caption_chunks(row)
        total_chars = sum(len(chunk) for chunk in chunks)
        cursor = row["start"]
        for index, chunk in enumerate(chunks):
            end = row["end"] if index + 1 == len(chunks) else cursor + (row["end"] - row["start"]) * len(chunk) / total_chars
            events.append(f"Dialogue: 0,{stamp(cursor)},{stamp(end)},Caption,,0,0,0,,{wrap_caption(chunk)}")
            cursor = end
    path = WORK / "episode.ass"
    path.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")
    return path


def write_preview(data: dict[str, Any], video: Path) -> None:
    items = []
    for shot in data["shots"]:
        items.append({"t": shot["offset"], "end": round(shot["offset"] + shot["duration"], 6),
                      "title": f"{shot['id']} · {shot['title']}", "chapter": shot["scene"],
                      "subtitle": " / ".join(f"{row['speaker']}：{row['text']}" for row in shot["lines"]) or "无对白",
                      "badge": "原生" if shot["kind"] == "native" else "动态" if shot["kind"] == "dynamic" else "片尾",
                      "image": f"ai_videos/edu_videos/tansuo/t01_inside_a_chip/storyboard/{shot['image']}" if shot["image"] else None,
                      "flag": "note"})
    preview = {"title": "探索 · 芯片：开关没有脑子，手机为什么会算 · 三审修复中文版",
               "tagline": "7场29镜＋来源片尾 · 全动态机制与真人素材 · 正确角色参考配音＋原生音轨 · 720p",
               "lang": "zh", "status": "review_candidate_not_locked", "video": rel(video), "video_sha256": sha(video),
               "duration": data["duration"], "chapters": data["chapters"], "items": items, "languages": [],
               "links": [{"label": "实际整集时间轴", "path": rel(TOPIC / f"production_timeline.{VERSION}.json")},
                         {"label": "血脂经验映射", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/reviews/three_review208/t11_lessons.md"},
                         {"label": "概念终审", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/reviews/three_review208/concept.final3.md"},
                         {"label": "口语终审", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/reviews/three_review208/spoken.final3.md"},
                         {"label": "视觉终审", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/reviews/three_review208/visual.final3.md"},
                         {"label": "科学动态复核", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/reviews/three_review208/science.final3.md"},
                         {"label": "最终音轨核对", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/reviews/three_review208/final_audio_verification.json"},
                         {"label": "浏览器验证", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/reviews/three_review208/browser_verification/browser_verification.json"}],
               "notes": [{"title": "本版修复与验收边界", "items": [
                   "旧episode_animatic204已因错误preview TTS撤回；本版33句改用角色原始声样，l29/l30保留原生音轨，旧试听TTS为0秒。",
                   "核心开关、改接法、照片处理、尺度转场与原子层均为动态；统一字幕安全区和来源片尾，不再以27镜静帧冒充正式整集。",
                   "概念、口语、视觉与科学动态终审均为0 blocker；真实音色、发音、口型、接缝和锁片仍由用户实际听看确认。"]}]}
    write(PREVIEW_DIR / "preview.json", preview)


def write_ledger(data: dict[str, Any]) -> None:
    rows = []
    for shot in data["shots"]:
        if shot["kind"] == "native":
            rows.append({"shot": shot["id"], "path": "renders/exports/pilot720p/t01_inside_a_chip.hybrid189.mp4",
                         "in": 0.0, "out": seconds(TOPIC / "renders/exports/pilot720p/t01_inside_a_chip.hybrid189.mp4"),
                         "note": "保留原生画面与音轨；底部100像素不透明底板覆盖旧字幕后烧入统一ASS"})
            continue
        if shot["id"] not in LIVE_SOURCES:
            rows.append({"shot": shot["id"], "path": f"renders/{VERSION}/segments/{shot['id']}.mp4",
                         "in": 0.0, "out": shot["duration"], "note": "本地程序化动态机制或片尾，无新增付费视频"})
            continue
        cursor = 0.0
        for source_id in LIVE_SOURCES[shot["id"]]:
            available = LIVE_DURATIONS.get(source_id, seconds(TOPIC / source_id))
            used = min(available, shot["duration"] - cursor)
            if used <= 0:
                break
            if source_id in LIVE_CROPS:
                use = "中心镊子与芯片裁切" if "s2-2" in source_id else "手表特写裁切"
                note = f"已有素材；{use}（{LIVE_CROPS[source_id]}），排除可辨口型，不冒充新台词原生口型"
            else:
                note = "已有电路／城市素材；仅保留前三秒，无可辨口型，不冒充新台词原生口型"
            rows.append({"shot": shot["id"], "path": source_id, "in": 0.0, "out": round(used, 6), "note": note})
            cursor += used
    write(TOPIC / "reviews" / "three_review208" / "ledger.json", rows)


def actualize_timeline(data: dict[str, Any], segments: list[Path], output: Path) -> dict[str, Any]:
    elapsed = 0.0
    subtitles = []
    for shot, segment in zip(data["shots"], segments):
        shot["offset"] = round(elapsed, 6)
        shot["duration"] = seconds(segment)
        for row in shot["lines"]:
            subtitles.append({"shot": shot["id"], **row, "start": round(elapsed + row["start"], 6),
                              "end": round(elapsed + row["end"], 6)})
        elapsed += shot["duration"]
    for chapter in data["chapters"]:
        chapter["t"] = next(shot["offset"] for shot in data["shots"] if shot["scene"] == chapter["id"])
    data["subtitles"] = subtitles
    data["duration"] = seconds(output)
    data["video"] = rel(output)
    data["sha256"] = sha(output)
    data["media"] = probe(output)
    data["timing_basis"] = "actual_encoded_segment_durations_and_final_container"
    return data


def main_video() -> None:
    run(["python", "tools/production_checklist.py", "gate", str(TOPIC)], cwd=ROOT)
    data = read(TOPIC / f"production_timeline.{VERSION}.json")
    audio = audio_segments(data)
    segments = []
    for shot, audio_path in zip(data["shots"], audio):
        segments.append(video_segment(shot, audio_path))
        print(f"视频 {shot['id']} {shot['duration']:.3f}s", flush=True)
    concat = segments[0].parent / "video_concat.txt"
    concat.write_text("\n".join(f"file '{path.name}'" for path in segments), encoding="utf-8")
    joined = WORK / "joined.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(joined)], cwd=segments[0].parent)
    ass = subtitles_ass(data)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(".partial.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(joined), "-vf", f"drawbox=x=0:y=620:w=iw:h=100:color=0x07111c@1.0:t=fill,ass={ass.name}",
         "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "copy", "-movflags", "+faststart", str(temporary)], cwd=WORK)
    temporary.replace(OUTPUT)
    data = actualize_timeline(data, segments, OUTPUT)
    data["status"] = "review_candidate_not_locked"
    data["old_preview_tts_seconds"] = 0
    write(TOPIC / f"production_timeline.{VERSION}.json", data)
    write_ledger(data)
    write_preview(data, OUTPUT)
    print(json.dumps({"video": rel(OUTPUT), "duration": data["duration"], "sha256": data["sha256"],
                      "old_preview_tts_seconds": 0}, ensure_ascii=False, indent=2))


def main_audio() -> None:
    data = timeline()
    write(TOPIC / f"production_timeline.{VERSION}.json", data)
    generated_count = sum(len(shot["lines"]) for shot in data["shots"] if shot["kind"] != "native")
    plan = read(PLAN_PATH)
    kinds = {shot["id"]: shot["kind"] for shot in data["shots"]}
    routes = {shot["id"]: shot.get("route", "existing_native" if kinds[shot["id"]] == "native" else "existing_live_action" if shot["id"] in LIVE_SOURCES else "local_dynamic")
              for scene in plan["scenes"] for shot in scene["shots"]}
    routes.setdefault("endcard", "local_composite")
    write(SB / f"native_audio_manifest.{VERSION}.json", {
        "version": VERSION, "provider": "media_generation_service SeedAudio + existing Seedance native",
        "external_tts_in_final": "only_user_requested_scoped_reference_voice_repairs",
        "preview_only_audio": f"旧audio/preview TTS禁止进入新候选；reference{FOLLOWUP}为本次正式候选声源，须经用户实际听审",
        "voice_reference_policy": "林、凯各自对应语言建立视频的原始声样；不使用旧preview音色或克隆ID",
        "source_videos": {"林": "ai_videos/edu_videos/tansuo/_shared/cast/lin/turntable.mp4", "阿凯": "ai_videos/edu_videos/tansuo/_shared/cast/kai/turntable.mp4"},
        "generation_authorization": "用户follow-up220要求更多Seedance实景特效；先审新版整集音频，试听批准后再提交视频" if VERSION == "review220" else "用户follow-up208指出配音用错并要求应用血脂经验全部修复；不新增Seedance视频",
        "submission_languages": ["zh"], "new_seedance_video": "pending_new_audio_listening" if VERSION == "review220" else False,
        "shots": [{"id": shot["id"], "visual_route": routes[shot["id"]],
                   "audio_use": "native_original" if shot["kind"] == "native" else "reference_voice_repair" if shot["lines"] else "silent",
                   "duration": shot["duration"], "lines": shot["lines"]} for shot in data["shots"]],
    })
    audio = build_audio(data)
    audio_preview(data, audio)
    print(json.dumps({"audio": rel(audio), "duration": data["duration"], "shots": len(data["shots"]),
                      "correct_reference_lines": generated_count, "native_lines": len(NATIVE_LINES), "old_preview_tts_seconds": 0}, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio-only", action="store_true")
    parser.add_argument("--video", action="store_true")
    args = parser.parse_args()
    if args.video:
        main_video()
    else:
        main_audio()


if __name__ == "__main__":
    main()
