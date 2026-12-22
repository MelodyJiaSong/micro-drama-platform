from pathlib import Path
import hashlib
import json
import re
import subprocess

import numpy as np
import soundfile as sf

from tools.audio_preview import SR, trimmed

ROOT = Path(__file__).resolve().parents[1]
BACKUP = ROOT / "_internal/versions/r05"
REPAIR = ROOT / "audio/repair/l04_r06"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seconds(value: str) -> float:
    hours, minutes, rest = value.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(rest.replace(",", "."))


def timestamp(value: float) -> str:
    milliseconds = round(value * 1000)
    hours, milliseconds = divmod(milliseconds, 3600000)
    minutes, milliseconds = divmod(milliseconds, 60000)
    secs, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def main() -> None:
    source = REPAIR / "lines/l04_s2.wav"
    samples = trimmed(source)
    speech_seconds = len(samples) / SR
    timeline = json.loads((BACKUP / "timeline.json").read_text(encoding="utf-8"))
    timeline["total"] = 86.0
    for index, (key, segment) in enumerate(timeline["segments"].items()):
        segment["offset"] = float(sum(item["duration"] for item in list(timeline["segments"].values())[:index]))
        if key == "s4":
            segment["duration"] = 12.0
            segment["lines"]["l04"] = [0.35, round(0.35 + speech_seconds, 3)]
    (ROOT / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (REPAIR / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    scene_audio = np.zeros(12 * SR, dtype=np.float32)
    start = round(0.35 * SR)
    scene_audio[start:start + len(samples)] = samples
    REPAIR.mkdir(parents=True, exist_ok=True)
    sf.write(str(REPAIR / "s4.wav"), scene_audio, SR, subtype="PCM_24")
    mix = []
    for key, segment in timeline["segments"].items():
        path = REPAIR / "s4.wav" if key == "s4" else ROOT / "audio" / f"{key}.wav"
        audio, rate = sf.read(str(path), dtype="float32")
        expected = round(float(segment["duration"]) * SR)
        assert rate == SR and len(audio) == expected, (key, rate, len(audio), expected)
        mix.append(audio)
    raw = REPAIR / "zh_voice_86.pre_loudnorm.wav"
    output = REPAIR / "zh_voice_86.wav"
    sf.write(str(raw), np.concatenate(mix), SR, subtype="PCM_24")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000",
        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", "-t", "86", str(output),
    ], check=True)

    blocks = re.split(r"\n\s*\n", (BACKUP / "final/t07_shenzhou23_return.srt").read_text(encoding="utf-8-sig").strip())
    cues = []
    for block in blocks:
        lines = block.strip().splitlines()
        match = re.match(r"(.+)\s+-->\s+(.+)", lines[1])
        cues.append({"start": seconds(match.group(1)), "end": seconds(match.group(2)), "text": lines[2:]})
    raw_start = 0.471146
    boundaries = [0.0, 3.431667 - raw_start, 7.157687 - raw_start, 9.624625 - raw_start, speech_seconds]
    for offset, index in enumerate(range(14, 18)):
        cues[index]["start"] = 38.35 + boundaries[offset]
        cues[index]["end"] = 38.35 + boundaries[offset + 1]
    for cue in cues[18:]:
        cue["start"] += 2.0
        cue["end"] += 2.0
    srt = ROOT / "final/t07_shenzhou23_return.srt"
    srt.write_text("\n\n".join(
        f"{index}\n{timestamp(cue['start'])} --> {timestamp(cue['end'])}\n" + "\n".join(cue["text"])
        for index, cue in enumerate(cues, 1)
    ) + "\n", encoding="utf-8")
    subtitles_path = ROOT / "production/subtitles.json"
    subtitles = json.loads(subtitles_path.read_text(encoding="utf-8"))
    for entry in subtitles["files"]:
        entry["sha256"] = sha(ROOT.parents[4] / entry["path"])
    subtitles_path.write_text(json.dumps(subtitles, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    record = {
        "schema_version": 1,
        "scope": "zh_l04_only",
        "source_take": "audio/repair/l04_r06/lines/l04_s2.wav",
        "source_sha256": sha(source),
        "request_id": "d288672b-4280-506a-b33c-c00d0424b0c4",
        "model": "seed_audio",
        "voice_id": "7200262470802346557",
        "source_duration_seconds": 11.064,
        "trimmed_speech_seconds": speech_seconds,
        "atempo": 1.0,
        "noise_repair": "使用新媒体服务take替换原take，不叠加降噪滤镜",
        "s4_duration_seconds": 12.0,
        "total_duration_seconds": 86.0,
        "subtitle_method": "按新take句间静音边界对齐l04四个字幕组，后续字幕整体顺延2秒；未做远程ASR",
        "silence_boundaries_raw_seconds": [0.471146, 3.431667, 7.157687, 9.624625],
        "audio": "audio/repair/l04_r06/zh_voice_86.wav",
        "audio_sha256": sha(output),
        "srt_sha256": sha(srt),
    }
    (REPAIR / "repair.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"duration": 86, "speech_seconds": speech_seconds, "audio": str(output), "srt": str(srt)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
