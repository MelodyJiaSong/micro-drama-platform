import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.edu_video import SR, trimmed

TOPIC = ROOT / "ai_videos/edu_videos/tansuo/t01_inside_a_chip"
REVISION = "review225"
AUDIO_ROOT = TOPIC / "audio/reference225"
WORK = TOPIC / f"renders/{REVISION}/storyboard_cut"
OUTPUT = TOPIC / f"renders/exports/{REVISION}/t01_inside_a_chip.zh.phone_intro.mp4"
PREVIEW = TOPIC / f"previews/{REVISION}_zh/preview.json"
TIMELINE = TOPIC / f"production_timeline.{REVISION}.json"
AUDIO = AUDIO_ROOT / "preview.m4a"
CHANGED = {"l01", "l02", "l03", "l04", "l10", "l37", "l44", "l52"}
CHAPTER_TITLES = {
    "c01": "手机为什么什么都能跑",
    "c02": "先看一个小开关",
    "c03": "开关到底在开关什么",
    "c04": "一排亮灭表示数",
    "c05": "规则来自接法",
    "c06": "真的算出1＋1",
    "c07": "回到手机照片",
    "c08": "下次看怎么做出来",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rel(path):
    return path.relative_to(ROOT).as_posix()


plan = read(TOPIC / "storyboard/plan_v7.json")
script_rows = re.findall(r"^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$", (TOPIC / "script.md").read_text(encoding="utf-8-sig"), re.M)
aliases = {"林": "林", "凯": "阿凯"}
script = {key: {"id": key, "speaker": aliases[speaker], "text": text.strip()} for key, speaker, text in script_rows}
assert len(script) == 51
old_run = read(TOPIC / "audio/reference224/run.json")
old_jobs = {job["id"]: job for job in old_run["jobs"]}
new_records = {}
new_manifest_items = {}
for speaker in ("林", "阿凯"):
    folder = AUDIO_ROOT / speaker
    records = read(folder / "_internal/records.json")["records"]
    new_records.update(records)
    manifest = read(folder / "manifest.json")
    for item in manifest["items"]:
        new_manifest_items[item["id"]] = item

jobs = []
for scene in plan["scenes"]:
    for shot in scene["shots"]:
        for line_id in shot["lines"]:
            current = script[line_id]
            if line_id in CHANGED:
                item = new_manifest_items[line_id]
                record = new_records[f"{line_id}_s1.json"]
                assert record["text"] == item["text"], line_id
                assert item["expected_text"] == current["text"], line_id
                wav = AUDIO_ROOT / current["speaker"] / f"{line_id}_s1.wav"
                digest = sha(wav)
                assert record["sha256"] == digest, line_id
                job = {
                    "id": line_id, "speaker": current["speaker"], "shot": shot["id"],
                    "expected_text": current["text"], "wav": wav.relative_to(TOPIC).as_posix(), "sha256": digest,
                    "request_id": record["request_id"], "job_id": record["job_id"],
                    "model": record["model"], "options": record["options"],
                }
            else:
                job = dict(old_jobs[line_id])
                assert job["expected_text"] == current["text"], line_id
                assert job["speaker"] == current["speaker"], line_id
                wav = TOPIC / job["wav"]
                assert sha(wav) == job["sha256"], line_id
                job["reused_from"] = "audio/reference224"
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
        lead = 0.25 if opening else 0.6
        gap = 0.15 if opening else 0.35
        tail = 0.35 if opening else 0.8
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
              "subtitle": "本片含AI生成人物与放大示意；真实夜景处理还有更多步骤。", "badge": "片尾", "image": None})
assert len(shots) == 28 and len(subtitles) == 51

timeline = {
    "version": REVISION, "lang": "zh", "status": "audio_ready_for_user_listening",
    "duration": offset, "chapters": chapters, "shots": shots, "subtitles": subtitles,
    "opening": {
        "sequence": ["手机为什么强大、各种App都能跑", "芯片运行程序", "芯片是什么", "硅片上装满小开关", "进入芯片世界"],
        "main_chip_scene_seconds": shots[2]["offset"],
        "note": "v7_02画面已处于同一手机到同一硅片的连续转换；c02从完整进入芯片后开始。",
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
        pcm_checks.append({"shot": shot["id"], "line": row["id"], "kind": "new_reference225" if row["id"] in CHANGED else "reused_reference224",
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

run = {
    "followup": 220, "lang": "zh", "version": "v8.1-phone-intro",
    "script_sha256": sha(TOPIC / "script.md"), "old_preview_tts_allowed": False,
    "new_lines": sorted(CHANGED), "reused_reference224_lines": 43, "jobs": jobs,
    "preview": rel(AUDIO), "preview_sha256": sha(AUDIO), "duration": audio_duration,
}
write(AUDIO_ROOT / "run.json", run)
write(TOPIC / f"reviews/revision225/audio_source_verification.json", {
    "audio": rel(AUDIO), "audio_sha256": sha(AUDIO), "duration": audio_duration,
    "reference_lines": 51, "new_lines": sorted(CHANGED), "reused_reference224_lines": 43,
    "old_preview_tts_seconds": 0, "pcm_source_checks": pcm_checks,
    "scope": "51句当前参考声样配音与混音源PCM一致；尚未表示远程ASR、真实听感或最终视频音轨通过。",
})

audio_preview = {
    "version": "v8.1-phone-intro-review225",
    "title": "探索 · 芯片：开关没有脑子，手机为什么会算 · 音频预览",
    "tagline": "8场27镜＋片尾，51句当前参考配音；手机能力→芯片作用→芯片定义→进入芯片世界。",
    "audio": rel(AUDIO), "duration": audio_duration, "chapters": chapters, "items": items,
    "cues": [{"t": row["start"], "end": row["end"], "who": row["speaker"], "text": row["text"]} for row in subtitles],
    "segments": [{"t": row["start"], "end": row["end"], "who": row["speaker"], "text": row["text"]} for row in subtitles],
    "lang": "zh", "status": "reference225_user_listening_pending",
    "notes": [{"title": "当前版本与验收边界", "items": [
        "开场先问手机为什么什么App都能跑，再回答芯片运行程序、解释硅片上装满小开关并进入芯片世界。",
        "只重配l01、l02、l03、l04、l10、l37、l44、l52八句，其余43句复用reference224；没有使用旧preview TTS。",
        "这是整集参考配音，不是用户听审通过；未获批准前不提交新的Seedance视频。",
    ]}],
    "links": [{"label": "实际分段时间轴", "path": rel(TIMELINE)},
              {"label": "当前中文讲稿", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/script.md"},
              {"label": "逐角色审查", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/dialogue_review.json"}],
    "languages": [],
}
write(TOPIC / "audio_preview.reference225.json", audio_preview)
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
draw.text((76, 414), "真实夜景处理还有更多步骤", font=body_font, fill="#ffffff")
draw.text((76, 520), "v8.1 手机问题开场 · 8场27镜 · 51句中文参考配音", font=small_font, fill="#c7d0dc")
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
concat_path = WORK / "images_concat.txt"
concat_lines = []
for image, duration in concat:
    concat_lines.append(f"file '{image.as_posix()}'")
    concat_lines.append(f"duration {duration:.3f}")
concat_lines.append(f"file '{concat[-1][0].as_posix()}'")
concat_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
subprocess.run([
    "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_path),
    "-i", str(AUDIO), "-map", "0:v:0", "-map", "1:a:0",
    "-vf", "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,setsar=1,fps=24,format=yuv420p",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "4",
    "-c:a", "copy", "-t", f"{offset:.3f}", "-movflags", "+faststart", str(OUTPUT),
], check=True)
probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(OUTPUT)]))
actual_duration = float(probe["format"]["duration"])
assert abs(actual_duration - offset) < 0.1, actual_duration
assert any(stream["codec_type"] == "video" and stream["width"] == 1280 and stream["height"] == 720 for stream in probe["streams"])
assert any(stream["codec_type"] == "audio" for stream in probe["streams"])
subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUTPUT), "-f", "null", "-"], check=True)
video_chapters = [{"id": f"s{int(chapter['id'][1:])}", "title": chapter["title"], "t": chapter["t"]} for chapter in chapters]
preview = {
    "title": "探索 · 芯片：开关没有脑子，手机为什么会算 · v8.1 手机问题开场",
    "tagline": "8场27镜＋片尾 · 当前故事板图片＋51句参考配音 · 720p静帧剪辑",
    "lang": "zh", "status": "phone_intro_storyboard_audio_review_candidate_not_seedance_not_locked",
    "version": "v8.1-phone-intro-review225", "video": rel(OUTPUT), "video_sha256": sha(OUTPUT),
    "duration": actual_duration, "source_timeline": rel(TIMELINE), "source_audio": rel(AUDIO),
    "source_audio_sha256": sha(AUDIO), "chapters": video_chapters, "items": video_items, "languages": [],
    "links": [{"label": "实际分段时间轴", "path": rel(TIMELINE)},
              {"label": "概念与科学三审", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision225/concept.final4.json"},
              {"label": "视觉三审", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision225/visual.final3.json"},
              {"label": "逐角色审查", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/dialogue_review.json"}],
    "notes": [{"title": "当前版本与验收边界", "items": [
        "开场按手机为什么强大、各种App都能跑→芯片运行程序→芯片是什么→硅片上装满小开关→进入芯片世界。",
        f"完整进入芯片后的c02从{shots[2]['offset']:.3f}秒开始；v7_02在此之前已展示同一手机到同一硅片的连续转换。",
        "这是图片与整集配音合成的连续视频，含Scene/st进度条；不是Seedance动态成片，真实听感仍待用户确认。",
    ]}],
    "edit_records": image_records,
}
write(PREVIEW, preview)
write(WORK / "render_report.json", {"video": rel(OUTPUT), "sha256": sha(OUTPUT), "duration": actual_duration,
                                    "probe": probe, "preview": rel(PREVIEW), "frames": 27, "endcard_seconds": 8})
print(json.dumps({"video": str(OUTPUT), "duration": actual_duration, "sha256": sha(OUTPUT),
                  "preview": str(PREVIEW), "items": len(video_items), "chapters": len(video_chapters),
                  "main_chip_scene_seconds": shots[2]["offset"]}, ensure_ascii=False, indent=2))
