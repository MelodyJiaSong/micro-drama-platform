from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]

for lang in ("zh", "en"):
    preview = ROOT / "audio/preview/concept_r02_language_r02" / ("en" if lang == "en" else "")
    source = preview / "preview.m4a"
    data = json.loads((preview / "timeline.json").read_text(encoding="utf-8"))
    segments = {}
    for shot in data["shots"]:
        key = shot["scene"]
        start = float(shot["start"])
        duration = float(shot["duration"])
        audio_out = ROOT / ("audio/en" if lang == "en" else "audio") / f"{key}.wav"
        audio_out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-ss", str(start), "-t", str(duration), "-i", str(source), "-c:a", "pcm_s16le", str(audio_out)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        segments[key] = {
            "title": shot["title"],
            "offset": start,
            "duration": duration,
            "lines": {f"l{int(key[1:]):02d}": [float(shot["lines"][0]["start"]), float(shot["lines"][0]["end"])]},
        }
    out = {"fps": 30, "lang": lang, "total": float(data["total"]), "segments": segments}
    (ROOT / ("timeline.en.json" if lang == "en" else "timeline.json")).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(lang, out["total"], len(segments))
