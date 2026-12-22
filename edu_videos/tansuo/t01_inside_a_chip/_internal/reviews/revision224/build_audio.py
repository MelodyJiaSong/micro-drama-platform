import hashlib
import json
import re
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
OLD = TOPIC / "production_timeline.review222.json"
OUT = TOPIC / "audio/reference224"
WORK = TOPIC / "renders/review224/audio_segments"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def duration(path):
    value = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)
    ], text=True)
    return round(float(value.strip()), 3)


def pcm(path):
    data = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "2", "-ar", "48000", "-"
    ])
    return np.frombuffer(data, dtype=np.int16)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


old = read(OLD)
old_shots = {shot["id"]: shot for shot in old["shots"]}
plan = read(TOPIC / "storyboard/plan_v7.json")
script = (TOPIC / "script.md").read_text(encoding="utf-8-sig")
script_rows = {key: (speaker, text.strip()) for key, speaker, text in re.findall(
    r"^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$", script, re.M
)}
new_jobs = {}
for speaker in ("林", "阿凯"):
    manifest = read(OUT / speaker / "manifest.json")
    for item in manifest["items"]:
        records = read(OUT / speaker / "_internal/records.json")["records"]
        record = records[f"{item['id']}_s1.json"]
        wav = OUT / speaker / record["audio"]
        assert wav.is_file() and sha(wav) == record["sha256"]
        new_jobs[item["id"]] = {
            "id": item["id"], "speaker": speaker, "shot": item["shot"],
            "expected_text": item["expected_text"], "wav": wav.relative_to(TOPIC).as_posix(),
            "sha256": record["sha256"], "request_id": record["request_id"],
            "job_id": record["job_id"], "model": record["model"], "options": record["options"]
        }
expected_new = set(script_rows) - set(read(OUT / "reused.json")["line_ids"])
assert set(new_jobs) == expected_new

shots = []
subtitles = []
items = []
chapters = []
run_jobs = []
offset = 0.0
WORK.mkdir(parents=True, exist_ok=True)
concat = []
segment_index = 0
for scene in plan["scenes"]:
    chapter = None
    for planned in scene["shots"]:
        previous = old_shots[planned["id"]]
        lead = previous["lines"][0]["start"] if previous["lines"] else 0.0
        tail = round(previous["duration"] - previous["lines"][-1]["end"], 3) if previous["lines"] else previous["duration"]
        shot = {
            "id": planned["id"], "scene": scene["id"], "title": planned["title"],
            "offset": round(offset, 3), "lines": [], "image": planned["image"], "kind": previous["kind"]
        }
        cursor = lead
        mixed = None
        for line_id in planned["lines"]:
            speaker, text = script_rows[line_id]
            previous_line = next(row for row in previous["lines"] if row["id"] == line_id) if line_id not in new_jobs else None
            source_rel = new_jobs[line_id]["wav"] if line_id in new_jobs else previous_line["audio"]
            source = TOPIC / source_rel
            audio_duration = duration(source)
            row = {
                "id": line_id, "speaker": "林" if speaker == "林" else "阿凯", "text": text,
                "start": round(cursor, 3), "end": round(cursor + audio_duration, 3),
                "audio": source_rel, "sha256": sha(source)
            }
            shot["lines"].append(row)
            source_pcm = pcm(source)
            if mixed is None:
                mixed = []
            mixed.append((round(cursor * 48000) * 2, source_pcm))
            subtitles.append({
                "shot": shot["id"], "id": line_id, "speaker": row["speaker"], "text": text,
                "start": round(offset + row["start"], 3), "end": round(offset + row["end"], 3),
                "audio": source_rel, "sha256": row["sha256"]
            })
            pause = re.search(r"\[停(\d+(?:\.\d+)?)\]", text)
            cursor = row["end"] + 0.35 + (float(pause.group(1)) if pause else 0)
            original_job = new_jobs.get(line_id)
            if original_job is None:
                original_job = next(job for job in read(TOPIC / "audio/reference222/run.json")["jobs"] if job["id"] == line_id)
                original_job = {**original_job, "reused_from": "audio/reference222"}
            run_jobs.append(original_job)
        shot_duration = tail if not shot["lines"] else round(shot["lines"][-1]["end"] + tail, 3)
        shot["duration"] = shot_duration
        samples = int(np.ceil(shot_duration * 48000)) * 2
        target = np.zeros(samples, dtype=np.int16)
        for start, source_pcm in mixed or []:
            selected = target[start:start + len(source_pcm)].astype(np.int32)
            selected += source_pcm.astype(np.int32)
            target[start:start + len(source_pcm)] = np.clip(selected, -32768, 32767)
        segment = WORK / f"{segment_index:02d}_{shot['id']}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "48000", "-ac", "2",
                        "-i", "pipe:0", str(segment)], input=target.tobytes(), check=True)
        concat.append(segment)
        segment_index += 1
        subtitle_text = " / ".join(f"{row['speaker']}：{row['text']}" for row in shot["lines"]) or "无对白"
        items.append({
            "t": shot["offset"], "end": round(offset + shot_duration, 3),
            "title": f"{shot['id']} · {shot['title']}", "chapter": scene["id"], "subtitle": subtitle_text,
            "badge": "参考配音", "image": f"edu_videos/tansuo/t01_inside_a_chip/storyboard/{shot['image']}"
        })
        if chapter is None:
            chapter = {"id": scene["id"], "title": scene["location"], "t": shot["offset"]}
            chapters.append(chapter)
        shots.append(shot)
        offset = round(offset + shot_duration, 3)

endcard = {
    "id": "endcard", "scene": "c08", "title": "来源与示意说明", "offset": offset,
    "duration": 8.0, "lines": [], "image": None, "kind": "endcard"
}
shots.append(endcard)
segment = WORK / f"{segment_index:02d}_endcard.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                "-t", "8", str(segment)], check=True)
concat.append(segment)
items.append({"t": offset, "end": round(offset + 8, 3), "title": "来源与示意说明", "chapter": "c08",
              "subtitle": "本片含AI生成人物与放大示意；真实夜景处理还有更多步骤。", "badge": "片尾", "image": None})
offset = round(offset + 8, 3)
assert len(shots) == 28 and len(items) == 28 and len(run_jobs) == 49 and len(chapters) == 8

concat_file = WORK / "concat.txt"
concat_file.write_text("".join(f"file '{path.as_posix()}'\n" for path in concat), encoding="utf-8")
preview = OUT / "preview.m4a"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
                "-c:a", "aac", "-b:a", "192k", str(preview)], check=True)
assert abs(duration(preview) - offset) < 0.1

timeline = {
    "version": "review224", "lang": "zh", "status": "audio_ready_for_user_listening",
    "duration": offset, "chapters": chapters, "shots": shots, "subtitles": subtitles
}
write(TOPIC / "production_timeline.review224.json", timeline)
notes = {
    "title": "探索 · 芯片 · 浅显版整集试听",
    "tagline": "电好不好走、一排亮灭、不同接法；林、凯原始中文声样参考配音",
    "audio": preview.relative_to(ROOT).as_posix(), "duration": offset, "chapters": chapters,
    "items": items, "segments": [{"t": row["start"], "end": row["end"], "who": row["speaker"], "text": row["text"]}
                                  for row in subtitles],
    "lang": "zh", "notes": [{"title": "听审范围", "items": [
        "只讲电好不好走、一排亮灭表示数、不同接法得到不同结果，再算一加一并回到照片。",
        "46句按浅显版新台词生成，l01/l02/l61文本未变复用reference222；旧preview TTS未使用。",
        "请确认音色、数字读音、接话、停顿和自然度。远程ASR只用于文本核对，不代替实际听审。"
    ]}]
}
write(TOPIC / "audio_preview.reference224.json", notes)
write(TOPIC / "audio_preview.json", notes)
write(OUT / "run.json", {
    "followup": 220, "lang": "zh", "version": "v8.0-plain-language",
    "script_sha256": sha(TOPIC / "script.md"), "old_preview_tts_allowed": False,
    "new_lines": sorted(new_jobs, key=lambda value: int(value[1:])), "reused_reference222_lines": 3, "jobs": run_jobs,
    "preview": preview.relative_to(TOPIC).as_posix(), "preview_sha256": sha(preview), "duration": offset
})
print(json.dumps({"duration": offset, "intro_seconds": shots[1]["offset"] + shots[1]["duration"],
                  "shots": len(shots) - 1, "lines": len(run_jobs), "audio": str(preview),
                  "sha256": sha(preview)}, ensure_ascii=False, indent=2))
