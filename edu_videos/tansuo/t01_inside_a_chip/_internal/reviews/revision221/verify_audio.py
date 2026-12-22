import difflib
import hashlib
import json
import re
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
WORK = TOPIC / "renders/review221/audio_segments"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def pcm(path):
    data = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "2", "-ar", "48000", "-"])
    return np.frombuffer(data, dtype=np.int16)


timeline = read(TOPIC / "production_timeline.review221.json")
transcript_path = TOPIC / "audio/reference221/asr/transcript.json"
transcript = read(transcript_path)
expected = "".join(row["text"] for row in timeline["subtitles"])
actual = transcript["actual_transcription"]["text"]
normalize = lambda value: re.sub(r"[^\w]", "", value, flags=re.UNICODE)
similarity = difflib.SequenceMatcher(None, normalize(expected), normalize(actual)).ratio()
source_sha = hashlib.sha256((TOPIC / "audio/reference221/preview.m4a").read_bytes()).hexdigest()
assert transcript["http_status"] == 200 and transcript["source_sha256"] == source_sha

pcm_checks = []
for index, shot in enumerate(timeline["shots"]):
    if shot["kind"] == "endcard":
        continue
    mixed = pcm(WORK / f"{index:02d}_{shot['id']}.wav")
    for row in shot["lines"]:
        source = pcm(TOPIC / row["audio"])
        start = round(row["start"] * 48000) * 2
        selected = mixed[start:start + len(source)]
        matched = np.array_equal(selected, source)
        pcm_checks.append({"shot": shot["id"], "line": row["id"], "kind": "reference", "pcm_identical": matched})
        assert matched, (shot["id"], row["id"])

terms = []
for term in read(TOPIC / "pronunciation.json")["terms"]:
    if term["lang"] != "zh":
        continue
    found = any(form in actual for form in term["asr_forms"])
    terms.append({
        "id": term["id"], "display": term["display"], "found_in_final_asr": found,
        "status": "asr_text_matched" if found else "needs_user_listening",
        "note": None if found else "ASR未匹配对应写法，不据此判定配音读错；需用户实际听辨"
    })

result = {
    "audio": "audio/reference221/preview.m4a", "audio_sha256": source_sha,
    "duration": timeline["duration"], "reference_lines": 62, "native_lines": 0,
    "new_lines": ["l01", "l02", "l10", "l11"], "reused_reference220_lines": 58, "old_preview_tts_seconds": 0,
    "pcm_source_checks": pcm_checks, "all_62_line_sources_exact": True,
    "remote_asr": {
        "status": "completed", "provider_model": f"{transcript['provider']}/{transcript['model']}",
        "source_sha256": transcript["source_sha256"], "full_text_similarity": similarity,
        "transcript": "audio/reference221/asr/transcript.json",
        "note": "ASR文本匹配不证明声调、音色、自然度、口型或接缝；实际听感仍由用户确认"
    },
    "terms": terms,
    "asr_flags": [row["id"] for row in terms if not row["found_in_final_asr"]],
    "technical_result": "technical_pass_with_asr_flags" if any(not row["found_in_final_asr"] for row in terms) else "technical_pass_asr_only",
    "actual_listening": "not_reviewed_by_user"
}
assert len(pcm_checks) == 62 and all(row["pcm_identical"] for row in pcm_checks)
assert similarity > 0.97, similarity
out = TOPIC / "reviews/revision221/audio_verification.json"
out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"pcm_checks": len(pcm_checks), "similarity": similarity, "terms": terms,
                  "old_preview_tts_seconds": 0, "actual_listening": result["actual_listening"]}, ensure_ascii=False, indent=2))
