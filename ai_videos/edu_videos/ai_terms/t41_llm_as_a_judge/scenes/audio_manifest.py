from __future__ import annotations

import json
import re
from pathlib import Path

EPISODE = Path(__file__).resolve().parents[1]
REPO = EPISODE.parents[3]
OUT = EPISODE / "_internal" / "socratic_from_scratch"


def parse(path: Path) -> list[dict]:
    scenes = []
    current = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        heading = re.match(r"## (s\d+) (.+)", raw)
        if heading:
            current = {"id": heading.group(1), "title": re.sub(r"\s*\[.*", "", heading.group(2)), "shots": []}
            scenes.append(current)
            continue
        line = re.match(r"- (l\d+): (.+)", raw)
        if line and current:
            current["shots"].append({"id": line.group(1), "title": line.group(1), "text": line.group(2)})
    return scenes


def build(lang: str) -> Path:
    script = EPISODE / ("script.md" if lang == "zh" else "script.en.md")
    voice = json.loads((REPO / "ai_videos/edu_videos/_shared/voice.json").read_text(encoding="utf-8"))
    speaker = "旁白" if lang == "zh" else "Narrator"
    scenes = []
    for scene in parse(script):
        shots = []
        for shot in scene["shots"]:
            image = EPISODE / "renders" / ("en/" if lang == "en" else "") / "web_check" / f"{scene['id']}_{shot['id']}.png"
            shots.append({
                "id": shot["id"],
                "title": scene["title"],
                "image": image.relative_to(REPO).as_posix(),
                "lead": 0.25,
                "tail": 0.35,
                "min": 4,
                "lines": [{"speaker": speaker, "text": shot["text"]}],
            })
        scenes.append({"id": scene["id"], "title": scene["title"], "shots": shots})
    spec = {
        "title": "大模型当裁判 · LLM as a Judge",
        "path": EPISODE.relative_to(REPO).as_posix(),
        "lang": lang,
        "audio_version": "socratic_v1",
        "voices": {"*": {"voice_id": voice["voice_id"], "review_voice_id": voice["review_voice_id"]}},
        "defaults": {"lead": 0.25, "gap": 0.25, "tail": 0.35, "min": 4, "max": 15, "split": True},
        "scenes": scenes,
        "notes": [{"title": "审计范围", "items": ["MT-Bench 官方历史 GPT-4 判决；pair-v2、第一轮；不重跑模型。"]}],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"audio_{lang}.json"
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


if __name__ == "__main__":
    for language in ("zh", "en"):
        print(build(language))
