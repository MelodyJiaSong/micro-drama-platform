import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
from tools.edu_video import syllables

TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
REVISION = os.environ.get("CHIP_REVISION", "review250")
REVIEW_NUMBER = REVISION.removeprefix("review")
AUDIO_REVISION = os.environ.get("CHIP_AUDIO_REVISION", REVIEW_NUMBER)
REVIEW_DIR = f"revision{REVIEW_NUMBER}"
OUTPUT_LABEL = os.environ.get("CHIP_OUTPUT_LABEL", "layers250")
AUDIO = TOPIC / f"audio/reference{AUDIO_REVISION}/preview.m4a"
VIDEO = TOPIC / f"renders/exports/{REVISION}/t01_inside_a_chip.zh.{OUTPUT_LABEL}.mp4"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def pcm(path):
    data = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "2", "-ar", "48000", "-"])
    return np.frombuffer(data, dtype=np.int16)


def distance(left, right):
    previous = list(range(len(right) + 1))
    for i, a in enumerate(left, 1):
        current = [i]
        for j, b in enumerate(right, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (a != b)))
        previous = current
    return previous[-1]


timeline = read(TOPIC / f"production_timeline.{REVISION}.json")
run = read(TOPIC / f"audio/reference{AUDIO_REVISION}/run.json")
transcript_path = TOPIC / f"audio/reference{AUDIO_REVISION}/asr/transcript.json"
transcript = read(transcript_path) if transcript_path.is_file() else None
expected = "".join(row["text"] for row in timeline["subtitles"])
actual = transcript["actual_transcription"]["text"] if transcript else ""
normalize = lambda value: re.sub(r"[^\w]", "", value, flags=re.UNICODE)
raw_similarity = difflib.SequenceMatcher(None, normalize(expected), normalize(actual)).ratio() if transcript else None
source_sha = sha(AUDIO)
if transcript:
    assert transcript["http_status"] == 200 and transcript["source_sha256"] == source_sha
expected_syllables = syllables(expected)
actual_syllables = syllables(actual)
pinyin_cer = distance(expected_syllables, actual_syllables) / len(expected_syllables) if transcript else None

terms = []
for term in read(TOPIC / "pronunciation.json")["terms"]:
    if term["lang"] != "zh":
        continue
    found = any(form in actual for form in term["asr_forms"]) if transcript else None
    terms.append({
        "id": term["id"], "display": term["display"], "found_in_final_asr": found,
        "status": "asr_text_matched" if found else ("needs_user_listening" if transcript else "not_checked_current_mix"),
        "note": None if found else "ASR未匹配对应写法，不据此判定配音读错；需用户实际听辨",
    })
source_verification = read(TOPIC / f"reviews/{REVIEW_DIR}/audio_source_verification.json")
reused_lines = run.get("reused_previous_lines", run.get("reused_reference225_lines", []))
result = {
    "audio": f"audio/reference{AUDIO_REVISION}/preview.m4a", "audio_sha256": source_sha,
    "duration": timeline["duration"], "reference_lines": 51,
    "new_lines": sorted(set(row["id"] for row in timeline["subtitles"]) - set(reused_lines)),
    "reused_previous_lines": reused_lines, "old_preview_tts_seconds": 0,
    "all_51_line_sources_exact": len(source_verification["pcm_source_checks"]) == 51 and all(row["pcm_identical"] for row in source_verification["pcm_source_checks"]),
    "remote_asr": {
        "status": "completed" if transcript else "not_run",
        "provider_model": f"{transcript['provider']}/{transcript['model']}" if transcript else None,
        "source_sha256": transcript["source_sha256"] if transcript else source_sha,
        "raw_text_similarity": raw_similarity,
        "pinyin_cer": pinyin_cer,
        "normalization": "原文相似度只做文本归一；拼音CER比较无声调读音，不替换识别错误",
        "transcript": f"audio/reference{AUDIO_REVISION}/asr/transcript.json" if transcript else None,
        "note": "ASR文本与拼音匹配不证明真实声调、音色、自然度、口型或接缝；实际听感仍由用户确认",
    },
    "terms": terms,
    "asr_flags": [row["id"] for row in terms if row["status"] != "asr_text_matched"],
    "technical_result": "technical_pass_asr_only" if transcript and not any(row["found_in_final_asr"] is False for row in terms) else "technical_pass_with_asr_flags" if transcript else "technical_pass_audio_only_asr_not_run",
    "actual_listening": "not_reviewed_by_user",
}
write(TOPIC / f"reviews/{REVIEW_DIR}/audio_verification.json", result)

reference_pcm = pcm(AUDIO)
video_pcm = pcm(VIDEO)
count = min(len(reference_pcm), len(video_pcm))
identical = bool(np.array_equal(reference_pcm[:count], video_pcm[:count]))
stream = {
    "reference_audio": f"audio/reference{AUDIO_REVISION}/preview.m4a", "reference_audio_sha256": source_sha,
    "video": f"renders/exports/{REVISION}/t01_inside_a_chip.zh.{OUTPUT_LABEL}.mp4", "video_sha256": sha(VIDEO),
    "reference_pcm_sha256": hashlib.sha256(reference_pcm.tobytes()).hexdigest(),
    "video_pcm_sha256": hashlib.sha256(video_pcm.tobytes()).hexdigest(),
    "compared_samples": count, "decoded_audio_identical": identical,
    "reference_samples": len(reference_pcm), "video_samples": len(video_pcm),
    "scope": "当前时间轴内双声道48kHz解码PCM逐样本比对；不证明真实听感、音色或自然度",
}
write(TOPIC / f"reviews/{REVIEW_DIR}/audio_stream_verification.json", stream)
assert result["all_51_line_sources_exact"]
assert identical
if transcript:
    assert raw_similarity > 0.95, raw_similarity
    assert pinyin_cer < 0.05, pinyin_cer
print(json.dumps({"raw_text_similarity": raw_similarity, "pinyin_cer": pinyin_cer,
                  "decoded_audio_identical": identical, "asr_flags": result["asr_flags"],
                  "technical_result": result["technical_result"]}, ensure_ascii=False, indent=2))
