import hashlib
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
from tools.edu_video import SR, trimmed
from tools.character_dialogue import CharacterDialogueReview
CharacterDialogueReview(ROOT / "edu_videos/tansuo/t01_inside_a_chip").require_pass()

TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
REVISION = os.environ.get("CHIP_REVISION", "review262")
REVIEW_NUMBER = REVISION.removeprefix("review")
REVIEW_DIR = f"revision{REVIEW_NUMBER}"
AUDIO_ROOT = TOPIC / f"audio/reference{os.environ.get('CHIP_AUDIO_REVISION', REVIEW_NUMBER)}"
PREVIOUS_AUDIO_ROOT = TOPIC / f"audio/reference{os.environ.get('CHIP_PREVIOUS_REVISION', '257')}"
VERSION_LABEL = os.environ.get("CHIP_VERSION_LABEL", "v9.3-single-chip-review262")
CARD_LABEL = os.environ.get("CHIP_CARD_LABEL", "v9.3 单颗芯片探索")
OUTPUT_LABEL = os.environ.get("CHIP_OUTPUT_LABEL", "single_chip262")
WORK = TOPIC / f"renders/{REVISION}/storyboard_cut"
OUTPUT = TOPIC / f"renders/exports/{REVISION}/t01_inside_a_chip.zh.{OUTPUT_LABEL}.mp4"
PREVIEW = TOPIC / f"previews/{REVISION}_zh/preview.json"
TIMELINE = TOPIC / f"production_timeline.{REVISION}.json"
AUDIO = AUDIO_ROOT / "preview.m4a"
CHAPTER_TITLES = {
    "c01": "这么小的芯片怎样处理不同任务",
    "c02": "别只盯着一个开关",
    "c03": "把芯片从侧面剖开",
    "c04": "层数不是三层，区域也有分工",
    "c05": "不同区域各管一件事",
    "c06": "跟着程序看它们合作",
    "c07": "快，也靠大家一起配合",
    "c08": "下次看怎么做出来",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rel(path):
    return path.relative_to(ROOT).as_posix()


plan = read(TOPIC / "storyboard/plan_v7.json")
script_rows = re.findall(r"^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$", (TOPIC / "script.md").read_text(encoding="utf-8-sig"), re.M)
aliases = {"林": "林", "凯": "阿凯"}
script = {key: {"id": key, "speaker": aliases[speaker], "text": text.strip()} for key, speaker, text in script_rows}
assert len(script) == 51
old_run = read(PREVIOUS_AUDIO_ROOT / "run.json")
new_run = read(AUDIO_ROOT / "run.json")
old_jobs = {job["id"]: job for job in old_run["jobs"]}
new_jobs = {job["id"]: job for job in new_run["jobs"]}
REUSED = {line_id for line_id, row in script.items()
          if line_id in old_jobs and old_jobs[line_id]["expected_text"] == row["text"]}
assert set(new_jobs) == set(script) - REUSED or set(new_jobs) == set(script)
jobs = []
for scene in plan["scenes"]:
    for shot in scene["shots"]:
        for line_id in shot["lines"]:
            current = script[line_id]
            source = old_jobs if line_id in REUSED else new_jobs
            job = dict(source[line_id])
            assert job["expected_text"] == current["text"], line_id
            assert job["speaker"] == current["speaker"], line_id
            wav = TOPIC / job["wav"]
            assert sha(wav) == job["sha256"], line_id
            job["reused_from"] = job.get("reused_from", rel(PREVIOUS_AUDIO_ROOT)) if line_id in REUSED else rel(AUDIO_ROOT)
            jobs.append(job)

job_by_id = {job["id"]: job for job in jobs}
shots = []
subtitles = []
chapters = []
items = []
image_records = []
offset = 0.0
for scene in plan["scenes"]:
    chapters.append({"id": scene["id"], "title": CHAPTER_TITLES[scene["id"]], "t": round(offset, 3)})
    for shot in scene["shots"]:
        opening = shot["id"] in {"v7_01", "v7_02"}
        lead = 0.1 if opening else 0.6
        gap = 0.05 if opening else 0.35
        tail = 0.1 if opening else 0.8
        line_rows = []
        cursor = lead
        if shot["lines"]:
            for index, line_id in enumerate(shot["lines"]):
                job = job_by_id[line_id]
                wav = TOPIC / job["wav"]
                seconds = round(len(trimmed(wav)) / SR, 3)
                row = {
                    "id": line_id, "speaker": job["speaker"], "text": job["expected_text"],
                    "start": round(cursor, 3), "end": round(cursor + seconds, 3),
                    "audio": job["wav"], "sha256": job["sha256"],
                }
                line_rows.append(row)
                subtitles.append({"shot": shot["id"], **row,
                                  "start": round(offset + row["start"], 3),
                                  "end": round(offset + row["end"], 3)})
                cursor = row["end"] + (gap if index < len(shot["lines"]) - 1 else 0)
            duration = round(cursor + tail, 3)
        else:
            duration = 4.0
        shot_row = {
            "id": shot["id"], "scene": scene["id"], "title": shot["title"],
            "offset": round(offset, 3), "lines": line_rows, "image": shot["image"],
            "kind": "dynamic", "duration": duration,
        }
        shots.append(shot_row)
        subtitle = " / ".join(f"{row['speaker']}：{row['text']}" for row in line_rows) or "无对白"
        image = TOPIC / "storyboard" / shot["image"]
        assert image.is_file(), image
        items.append({
            "t": round(offset, 3), "end": round(offset + duration, 3),
            "title": f"{shot['id']} · {shot['title']}", "chapter": scene["id"],
            "subtitle": subtitle, "badge": "参考配音", "image": rel(image),
        })
        image_records.append({"shot": shot["id"], "scene": scene["id"], "t": round(offset, 3),
                              "duration": duration, "image": rel(image), "sha256": sha(image)})
        offset = round(offset + duration, 3)

endcard_offset = offset
offset = round(offset + 8.0, 3)
shots.append({"id": "endcard", "scene": "c08", "title": "来源与示意说明", "offset": endcard_offset,
              "duration": 8.0, "lines": [], "image": None, "kind": "endcard"})
items.append({"t": endcard_offset, "end": offset, "title": "来源与示意说明", "chapter": "c08",
              "subtitle": "本片含AI生成人物与放大示意；功能分区与任务路径为简化演示。", "badge": "片尾", "image": None})
assert len(shots) == 28 and len(subtitles) == 51

timeline = {
    "version": REVISION, "lang": "zh", "status": "audio_ready_for_user_listening",
    "duration": offset, "chapters": chapters, "shots": shots, "subtitles": subtitles,
    "opening": {
        "sequence": ["小芯片怎样处理不同任务", "内部电路各有分工", "芯片是什么", "布满小开关的硅片", "进入芯片世界"],
        "chip_entry_seconds": shots[2]["offset"],
        "note": "保留四句短开场；v7_02连续进入芯片，c02从进入后开始。",
    },
}
write(TIMELINE, timeline)

AUDIO_ROOT.mkdir(parents=True, exist_ok=True)
y = np.zeros(int(math.ceil(offset * SR)) + SR // 10, dtype=np.float32)
pcm_checks = []
for shot in shots:
    for row in shot["lines"]:
        x = trimmed(TOPIC / row["audio"])
        start = int(round((shot["offset"] + row["start"]) * SR))
        y[start:start + len(x)] += x[:len(y) - start]
        pcm_checks.append({"shot": shot["id"], "line": row["id"], "kind": "reused_previous" if row["id"] in REUSED else f"new_reference{REVIEW_NUMBER}",
                           "pcm_identical": bool(np.array_equal(y[start:start + len(x)], x[:len(y) - start]))})
assert all(row["pcm_identical"] for row in pcm_checks)
wav_preview = AUDIO_ROOT / "preview.wav"
sf.write(str(wav_preview), y, SR, subtype="PCM_16")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav_preview),
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR),
                "-c:a", "aac", "-b:a", "160k", str(AUDIO)], check=True)
probe_audio = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_format", "-of", "json", str(AUDIO)]))
audio_duration = float(probe_audio["format"]["duration"])
assert abs(audio_duration - offset) < 0.25, (audio_duration, offset)

new_run.update({
    "script_sha256": sha(TOPIC / "script.md"), "preview": rel(AUDIO),
    "preview_sha256": sha(AUDIO), "duration": audio_duration,
    "jobs": jobs, "reused_previous_lines": sorted(REUSED),
    "previous_audio_root": rel(PREVIOUS_AUDIO_ROOT),
})
write(AUDIO_ROOT / "run.json", new_run)
write(TOPIC / f"reviews/{REVIEW_DIR}/audio_source_verification.json", {
    "audio": rel(AUDIO), "audio_sha256": sha(AUDIO), "duration": audio_duration,
    "reference_lines": 51, "new_lines": sorted(set(script) - REUSED), "reused_previous_lines": sorted(REUSED),
    "previous_audio_root": rel(PREVIOUS_AUDIO_ROOT),
    "old_preview_tts_seconds": 0, "pcm_source_checks": pcm_checks,
    "scope": f"{len(script) - len(REUSED)}句当前参考声样配音与{len(REUSED)}句未变台词组成；混音源PCM一致，尚未表示远程ASR、真实听感或最终视频音轨通过。",
})

audio_preview = {
    "version": VERSION_LABEL,
    "title": "探索 · 芯片：手机芯片里到底有什么 · 音频预览",
    "tagline": "8场27镜＋片尾，51句当前参考配音；物理分层→功能分区→程序协作。",
    "audio": rel(AUDIO), "duration": audio_duration, "chapters": chapters, "items": items,
    "cues": [{"t": row["start"], "end": row["end"], "who": row["speaker"], "text": row["text"]} for row in subtitles],
    "segments": [{"t": row["start"], "end": row["end"], "who": row["speaker"], "text": row["text"]} for row in subtitles],
    "lang": "zh", "status": f"reference{REVIEW_NUMBER}_user_listening_pending",
    "notes": [{"title": "当前版本与验收边界", "items": [
        "全片只探索同一颗芯片内部；拍照从图像数据送入后讲起，临时记忆只讲就近取用。",
        f"{len(script) - len(REUSED)}句重配，{len(REUSED)}句未变台词复用上一版角色参考音频；没有使用旧preview TTS。",
        "这是整集参考配音，不是用户听审通过；未获批准前不提交新的Seedance视频。",
    ]}],
    "links": [{"label": "实际分段时间轴", "path": rel(TIMELINE)},
              {"label": "当前中文讲稿", "path": "edu_videos/tansuo/t01_inside_a_chip/script.md"},
              {"label": "逐角色审查", "path": "edu_videos/tansuo/t01_inside_a_chip/dialogue_review.json"}],
    "languages": [],
}
write(TOPIC / f"audio_preview.reference{REVIEW_NUMBER}.json", audio_preview)
write(TOPIC / "audio_preview.json", audio_preview)

WORK.mkdir(parents=True, exist_ok=True)
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
endcard = WORK / "endcard.png"
base = Image.open(TOPIC / "storyboard/frames/v7_36.png").convert("RGB").resize((1280, 720))
overlay = Image.new("RGBA", base.size, (8, 14, 22, 190))
base = Image.alpha_composite(base.convert("RGBA"), overlay)
draw = ImageDraw.Draw(base)
font_dir = ROOT / ".cache/fonts/misans"
title_font = ImageFont.truetype(str(font_dir / "MiSans-Semibold.ttf"), 48)
body_font = ImageFont.truetype(str(font_dir / "MiSans-Regular.ttf"), 29)
small_font = ImageFont.truetype(str(font_dir / "MiSans-Regular.ttf"), 23)
draw.text((76, 180), "探索 · 芯片", font=title_font, fill="#ffffff")
draw.text((76, 280), "故事板配音剪辑预览｜非动态成片", font=body_font, fill="#f2c77d")
draw.text((76, 360), "人物与纳米结构含 AI 生成及放大示意", font=body_font, fill="#ffffff")
draw.text((76, 414), "功能分区与任务路径为简化演示", font=body_font, fill="#ffffff")
draw.text((76, 520), f"{CARD_LABEL} · 8场27镜 · 51句中文参考配音", font=small_font, fill="#c7d0dc")
base.convert("RGB").save(endcard)

concat = []
video_items = []
for shot in shots:
    image = endcard if shot["kind"] == "endcard" else TOPIC / "storyboard" / shot["image"]
    assert image.is_file(), image
    duration = float(shot["duration"])
    concat.append((image, duration))
    scene_number = int(shot["scene"][1:])
    subtitle = " / ".join(f"{row['speaker']}：{row['text']}" for row in shot["lines"]) or "无对白"
    video_items.append({
        "t": shot["offset"], "end": round(shot["offset"] + duration, 3),
        "title": f"{shot['id']} · {shot['title']}", "chapter": f"s{scene_number}",
        "subtitle": subtitle if shot["kind"] != "endcard" else "故事板配音剪辑预览｜非动态成片",
        "badge": "静帧配音" if shot["kind"] != "endcard" else "片尾",
        "image": rel(image), "flag": "note",
    })
segments_dir = WORK / "segments"
segments_dir.mkdir(parents=True, exist_ok=True)
segment_paths = []
for shot, (image, duration) in zip(shots, concat):
    segment = segments_dir / f"{shot['id']}.mp4"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(image),
        "-t", f"{duration:.3f}",
        "-vf", "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,setsar=1,fps=24,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "2",
        "-video_track_timescale", "24000", "-an", "-movflags", "+faststart", str(segment),
    ], check=True)
    segment_paths.append(segment)
concat_path = WORK / "segments_concat.txt"
concat_path.write_text("\n".join(f"file '{path.as_posix()}'" for path in segment_paths) + "\n", encoding="utf-8")
subprocess.run([
    "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_path),
    "-i", str(AUDIO), "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "copy", "-c:a", "copy", "-t", f"{offset:.3f}", "-movflags", "+faststart", str(OUTPUT),
], check=True)
probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(OUTPUT)]))
actual_duration = float(probe["format"]["duration"])
assert abs(actual_duration - offset) < 0.2, actual_duration
assert any(stream["codec_type"] == "video" and stream["width"] == 1280 and stream["height"] == 720 for stream in probe["streams"])
assert any(stream["codec_type"] == "audio" for stream in probe["streams"])
subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUTPUT), "-f", "null", "-"], check=True)
frame_check_dir = WORK / "frame_checks"
frame_check_dir.mkdir(parents=True, exist_ok=True)
frame_checks = []
for shot in shots:
    expected_image = endcard if shot["kind"] == "endcard" else TOPIC / "storyboard" / shot["image"]
    midpoint = float(shot["offset"]) + float(shot["duration"]) / 2
    actual_image = frame_check_dir / f"{shot['id']}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{midpoint:.3f}", "-i", str(OUTPUT),
                    "-frames:v", "1", str(actual_image)], check=True)
    actual_pixels = np.asarray(Image.open(actual_image).convert("RGB").resize((320, 180)), dtype=np.float32)
    expected_pixels = np.asarray(Image.open(expected_image).convert("RGB").resize((320, 180)), dtype=np.float32)
    mae = float(np.abs(actual_pixels - expected_pixels).mean())
    frame_checks.append({"shot": shot["id"], "midpoint": round(midpoint, 3), "mae": mae, "match": mae < 8.0})
assert all(row["match"] for row in frame_checks), [row for row in frame_checks if not row["match"]]
write(WORK / "frame_verification.json", {"video": rel(OUTPUT), "video_sha256": sha(OUTPUT), "shots": frame_checks})
video_chapters = [{"id": f"s{int(chapter['id'][1:])}", "title": chapter["title"], "t": chapter["t"]} for chapter in chapters]
preview = {
    "title": f"探索 · 芯片：手机芯片里到底有什么 · {CARD_LABEL}",
    "tagline": "8场27镜＋片尾 · 当前故事板图片＋51句参考配音 · 720p静帧剪辑",
    "lang": "zh", "status": f"{OUTPUT_LABEL}_storyboard_audio_review_candidate_not_seedance_not_locked",
    "version": VERSION_LABEL, "video": rel(OUTPUT), "video_sha256": sha(OUTPUT),
    "duration": actual_duration, "source_timeline": rel(TIMELINE), "source_audio": rel(AUDIO),
    "source_audio_sha256": sha(AUDIO), "chapters": video_chapters, "items": video_items, "languages": [],
    "links": [{"label": "实际分段时间轴", "path": rel(TIMELINE)},
              {"label": "概念与科学三审", "path": f"edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/{REVIEW_DIR}/concept.final.json"},
              {"label": "视觉三审", "path": f"edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/{REVIEW_DIR}/visual.final.json"},
              {"label": "逐角色审查", "path": "edu_videos/tansuo/t01_inside_a_chip/dialogue_review.json"}],
    "notes": [{"title": "当前版本与验收边界", "items": [
        "全片只探索同一颗芯片的物理分层、功能分区和内部协作。",
        f"完整进入芯片后的c02从{shots[2]['offset']:.3f}秒开始；四句短开场已按当前版本重审和配音。",
        "这是图片与整集配音合成的连续视频；网页播放器下方有Scene/st进度条和当前镜文字，MP4本身不烧录进度条或字幕。不是Seedance动态成片，真实听感仍待用户确认。",
    ]}],
    "edit_records": image_records,
}
write(PREVIEW, preview)
write(WORK / "render_report.json", {"video": rel(OUTPUT), "sha256": sha(OUTPUT), "duration": actual_duration,
                                    "probe": probe, "preview": rel(PREVIEW), "frames": 27, "endcard_seconds": 8,
                                    "frame_verification": rel(WORK / "frame_verification.json")})
print(json.dumps({"video": str(OUTPUT), "duration": actual_duration, "sha256": sha(OUTPUT),
                  "preview": str(PREVIEW), "items": len(video_items), "chapters": len(video_chapters),
                  "chip_entry_seconds": shots[2]["offset"]}, ensure_ascii=False, indent=2))
