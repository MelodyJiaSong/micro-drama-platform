from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

REPO = Path(__file__).resolve().parents[5]
EPISODE = Path(__file__).resolve().parents[1]
SR = 48000


def build(lang: str) -> None:
    suffix = "" if lang == "zh" else ".en"
    timeline_path = EPISODE / f"timeline{suffix}.json"
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    script_path = EPISODE / ("script.md" if lang == "zh" else "script.en.md")
    audio_dir = EPISODE / "audio" / ("en" if lang == "en" else "")
    out_dir = EPISODE / "audio" / "preview" / "socratic_v1" / ("en" if lang == "en" else "")
    out_dir.mkdir(parents=True, exist_ok=True)
    mix = np.zeros(int(np.ceil(timeline["total"] * SR)) + SR // 10, dtype=np.float32)
    scenes = []
    current = None
    for raw in script_path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("## "):
            parts = raw[3:].split(" ", 1)
            chapter = re.search(r"\[章:([^\]]+)\]", raw)
            current = {"id": parts[0], "title": parts[1].split("[")[0].strip(), "chapter": chapter.group(1) if chapter else "", "lines": []}
            scenes.append(current)
        elif raw.startswith("- l") and current:
            line_id, text = raw[2:].split(": ", 1)
            current["lines"].append({"id": line_id, "text": text})
    chapters = []
    items = []
    cues = []
    for scene in scenes:
        segment = timeline["segments"][scene["id"]]
        chapter_id = f"c_{scene['chapter']}" if scene["chapter"] else scene["id"]
        chapter_start = timeline["segments"].get(chapter_id, {}).get("offset", segment["offset"])
        chapters.append({"id": scene["id"], "title": scene["title"], "t": round(chapter_start, 2)})
        audio_path = audio_dir / f"{scene['id']}.wav"
        audio, rate = sf.read(str(audio_path), dtype="float32")
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        if rate != SR:
            raise ValueError(f"{audio_path}: expected {SR}, got {rate}")
        start = int(round(segment["offset"] * SR))
        mix[start:start + len(audio)] += audio[:max(0, len(mix) - start)]
        for line in scene["lines"]:
            first, last = segment["lines"][line["id"]]
            t = segment["offset"] + first
            end = segment["offset"] + last
            image = EPISODE / "renders" / ("en" if lang == "en" else "") / "web_check" / f"{scene['id']}_{line['id']}.png"
            items.append({
                "t": round(t, 2),
                "end": round(end, 2),
                "title": f"{line['id']} · {scene['title']}",
                "chapter": scene["id"],
                "image": image.relative_to(REPO).as_posix(),
                "subtitle": line["text"],
                "badge": f"{last - first:.1f}s",
            })
            cues.append({"t": round(t, 2), "end": round(end, 2), "who": "旁白" if lang == "zh" else "Narrator", "text": line["text"]})
    wav_path = out_dir / "preview.wav"
    sf.write(str(wav_path), mix, SR, subtype="PCM_16")
    m4a_path = out_dir / "preview.m4a"
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y", "-i", str(wav_path),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR),
        "-c:a", "aac", "-b:a", "160k", str(m4a_path),
    ], check=True)
    preview = {
        "version": "socratic_v1",
        "title": "大模型当裁判 · 音频预览" if lang == "zh" else "LLM as a Judge · audio preview",
        "tagline": "正式配音与真实时间轴的整集听审；本地拼接，不重复生成语音。",
        "audio": m4a_path.relative_to(REPO).as_posix(),
        "duration": round(timeline["total"], 2),
        "chapters": chapters,
        "items": items,
        "cues": cues,
        "lang": lang,
        "notes": [{"title": "听审范围", "items": [
            "这是后续成片使用的正式配音，仅在本机拼接和响度归一。",
            "远程 ASR 与实际用户听审状态分别记录；未做的不冒充通过。",
        ]}],
        "links": [
            {"label": "讲稿", "path": script_path.relative_to(REPO).as_posix()},
            {"label": "真实时间轴", "path": timeline_path.relative_to(REPO).as_posix()},
            {"label": "证据", "path": "ai_videos/edu_videos/ai_terms/t41_llm_as_a_judge/research.md"},
        ],
    }
    output = EPISODE / f"audio_preview{suffix}.json"
    output.write_text(json.dumps(preview, ensure_ascii=False, indent=2), encoding="utf-8")
    print(output.relative_to(REPO))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=("zh", "en"), default="zh")
    args = parser.parse_args()
    build(args.lang)
