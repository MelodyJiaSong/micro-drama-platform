from __future__ import annotations

import json
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import edu_video as ev
import media


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def build(lang: str) -> None:
    topic = ev.Topic(TOPIC, lang)
    rows = media.plan()
    voice = ev.voice_config(topic)
    scenes = []
    for segment in topic.segments():
        shots = []
        for line in segment.lines:
            row = rows[line.id]
            shots.append({
                "id": line.id,
                "title": row[lang] or line.id,
                "image": rel(TOPIC / f"renders/media/{lang}/{line.id}_preview.jpg"),
                "note": row["source"],
                "lines": [{"speaker": "旁白" if lang == "zh" else "Narrator", "text": line.raw, "pause": line.pause}],
            })
        scenes.append({"id": segment.id, "title": segment.title, "shots": shots})
    spec = {
        "title": "三个人能决定世界吗" if lang == "zh" else "Can three leaders decide everything?",
        "path": rel(TOPIC),
        "lang": lang,
        "voices": {"*": {"voice_id": voice["voice_id"], "review_voice_id": voice.get("review_voice_id")}},
        "defaults": {"lead": 0.35, "gap": 0.35, "tail": 0.6, "min": 4, "max": 30},
        "scenes": scenes,
        "links": [{"label": "讲稿" if lang == "zh" else "Script", "path": rel(topic.script_path)}],
    }
    if voice.get("generation"):
        spec["generation"] = voice["generation"]
    out = TOPIC / f"scenes/audio_preview.{lang}.json"
    out.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
