import hashlib
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[5]
TOPIC = ROOT / "ai_videos/edu_videos/tansuo/t01_inside_a_chip"
WORK = TOPIC / "renders/review224/storyboard_cut"
OUTPUT = TOPIC / "renders/exports/review224/t01_inside_a_chip.zh.plain.mp4"
PREVIEW = TOPIC / "previews/review224_zh/preview.json"
TIMELINE = TOPIC / "production_timeline.review224.json"
AUDIO = TOPIC / "audio/reference224/preview.m4a"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rel(path):
    return path.relative_to(ROOT).as_posix()


data = read(TIMELINE)
plan = read(TOPIC / "storyboard/plan_v7.json")
planned = {shot["id"]: (scene, shot) for scene in plan["scenes"] for shot in scene["shots"]}
WORK.mkdir(parents=True, exist_ok=True)
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
endcard = WORK / "endcard.png"
base = Image.open(TOPIC / "storyboard/frames/v7_36.png").convert("RGB").resize((1280, 720))
overlay = Image.new("RGBA", base.size, (8, 14, 22, 190))
base = Image.alpha_composite(base.convert("RGBA"), overlay)
draw = ImageDraw.Draw(base)
font_path = "C:/Windows/Fonts/msyh.ttc"
title_font = ImageFont.truetype(font_path, 48)
body_font = ImageFont.truetype(font_path, 29)
small_font = ImageFont.truetype(font_path, 23)
draw.text((76, 180), "探索 · 芯片", font=title_font, fill="#ffffff")
draw.text((76, 280), "故事板配音剪辑预览｜非动态成片", font=body_font, fill="#f2c77d")
draw.text((76, 360), "人物与纳米结构含 AI 生成及放大示意", font=body_font, fill="#ffffff")
draw.text((76, 414), "真实夜景处理还有更多步骤", font=body_font, fill="#ffffff")
draw.text((76, 520), "v8.0 浅显版 · 8场27镜 · 49句中文参考配音", font=small_font, fill="#c7d0dc")
base.convert("RGB").save(endcard)

concat = []
items = []
image_records = []
for shot in data["shots"]:
    if shot["kind"] == "endcard":
        image = endcard
    else:
        _, source = planned[shot["id"]]
        image = TOPIC / "storyboard" / source["image"]
    assert image.is_file(), image
    duration = float(shot["duration"])
    concat.append((image, duration))
    scene_number = int(shot["scene"][1:])
    scene_id = f"s{scene_number}"
    subtitle = " / ".join(f"{row['speaker']}：{row['text']}" for row in shot["lines"]) or "无对白"
    items.append({
        "t": shot["offset"], "end": round(shot["offset"] + duration, 3),
        "title": f"{shot['id']} · {shot['title']}", "chapter": scene_id,
        "subtitle": subtitle if shot["kind"] != "endcard" else "故事板配音剪辑预览｜非动态成片",
        "badge": "静帧配音" if shot["kind"] != "endcard" else "片尾",
        "image": rel(image), "flag": "note"
    })
    image_records.append({"shot": shot["id"], "scene": scene_id, "t": shot["offset"], "duration": duration,
                          "image": rel(image), "sha256": sha(image)})
assert len(items) == 28
concat_path = WORK / "images_concat.txt"
lines = []
for image, duration in concat:
    lines.append(f"file '{image.as_posix()}'")
    lines.append(f"duration {duration:.3f}")
lines.append(f"file '{concat[-1][0].as_posix()}'")
concat_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
subprocess.run([
    "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_path),
    "-i", str(AUDIO), "-map", "0:v:0", "-map", "1:a:0",
    "-vf", "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,setsar=1,fps=24,format=yuv420p",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "4",
    "-c:a", "copy", "-t", f"{data['duration']:.3f}", "-movflags", "+faststart", str(OUTPUT)
], check=True)
probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(OUTPUT)]))
actual_duration = float(probe["format"]["duration"])
assert abs(actual_duration - data["duration"]) < 0.1, actual_duration
assert any(stream["codec_type"] == "video" and stream["width"] == 1280 and stream["height"] == 720 for stream in probe["streams"])
assert any(stream["codec_type"] == "audio" for stream in probe["streams"])
subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUTPUT), "-f", "null", "-"], check=True)
chapters = [{"id": f"s{int(chapter['id'][1:])}", "title": chapter["title"], "t": chapter["t"]}
            for chapter in data["chapters"]]
preview = {
    "title": "探索 · 芯片：开关没有脑子，手机为什么会算 · v8.0 浅显版",
    "tagline": "8场27镜＋片尾 · 当前故事板图片＋49句参考配音 · 720p静帧剪辑",
    "lang": "zh", "status": "plain_storyboard_audio_review_candidate_not_seedance_not_locked",
    "version": "v8.0-plain-language-review224",
    "video": rel(OUTPUT), "video_sha256": sha(OUTPUT), "duration": actual_duration,
    "source_timeline": rel(TIMELINE), "source_audio": rel(AUDIO), "source_audio_sha256": sha(AUDIO),
    "chapters": chapters, "items": items, "languages": [],
    "links": [
        {"label": "实际分段时间轴", "path": rel(TIMELINE)},
        {"label": "27镜浅显版视觉审查", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/_internal/reviews/revision224/visual.final7.json"},
        {"label": "图片生成与选用记录", "path": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/storyboard/image_prompts/v7/manifest.json"}
    ],
    "notes": [{"title": "当前版本与验收边界", "items": [
        "这是图片与整集配音合成的连续视频，含scene/shot进度条；不是纯图片页，也不是Seedance动态成片。",
        "8.128秒进入芯片世界；27镜复用已审图片，49句使用林、凯各自原始中文声样参考配音。删除静电、复杂接点、重复验证和其他知识支线。",
        "静帧独立视觉与科学审查已通过；真实听感、发音和自然度仍需用户听审，未锁片。"
    ]}],
    "edit_records": image_records
}
write(PREVIEW, preview)
write(WORK / "render_report.json", {"video": rel(OUTPUT), "sha256": sha(OUTPUT), "duration": actual_duration,
                                    "probe": probe, "preview": rel(PREVIEW), "frames": 27, "endcard_seconds": 8})
print(json.dumps({"video": str(OUTPUT), "duration": actual_duration, "sha256": sha(OUTPUT),
                  "preview": str(PREVIEW), "items": len(items), "chapters": len(chapters)}, ensure_ascii=False, indent=2))
