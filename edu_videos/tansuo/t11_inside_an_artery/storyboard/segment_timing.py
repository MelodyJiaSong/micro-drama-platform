import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from tools.audio_preview import line_id, spoken


def text_parts(text, lang):
    if lang == "zh":
        parts = [part.strip() for part in re.findall(r".+?(?:[。！？][”’\"]?|$)", text) if part.strip()]
    else:
        parts = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part.strip()]
    result = []
    for part in parts:
        if len(part) <= (85 if lang == "zh" else 180):
            result.append(part)
        elif lang == "zh":
            result.extend(piece.strip() for piece in re.findall(r".+?(?:[，；]|$)", part) if piece.strip())
        else:
            result.extend(piece.strip() for piece in re.split(r"(?<=[,;])\s+", part) if piece.strip())
    return result or [text]


def weights(parts, lang):
    if lang == "zh":
        values = [len(re.sub(r"\s+", "", part)) for part in parts]
    else:
        values = [len(re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?", part)) for part in parts]
    return np.maximum(values, 1).astype(float)


def part_times(line, parts, wav_path):
    if len(parts) == 1:
        return [line | {"text": parts[0], "source_text": line["text"]}]
    audio, sample_rate = sf.read(str(wav_path), dtype="float32", always_2d=True)
    mono = audio.mean(axis=1)
    window = int(0.02 * sample_rate)
    envelope = np.sqrt(np.convolve(mono ** 2, np.ones(window) / window, mode="same"))
    loud = np.flatnonzero(envelope > 10 ** (-42 / 20))
    if loud.size == 0:
        raise ValueError(f"音频全是静音：{wav_path}")
    begin = max(loud[0] - int(0.05 * sample_rate), 0)
    finish = min(loud[-1] + int(0.12 * sample_rate), len(mono))
    duration = (finish - begin) / sample_rate
    fractions = np.cumsum(weights(parts, "en" if re.search(r"[A-Za-z]", line["text"]) and not re.search(r"[\u4e00-\u9fff]", line["text"]) else "zh"))
    fractions = fractions[:-1] / fractions[-1]
    boundaries = []
    previous = 0.0
    for index, fraction in enumerate(fractions):
        expected = float(fraction * duration)
        low = max(previous + 0.4, expected - 0.65)
        high = min(duration - 0.4 * (len(parts) - index - 1), expected + 0.65)
        if high <= low:
            boundary = expected
            rms_db = None
        else:
            a = begin + int(low * sample_rate)
            b = begin + int(high * sample_rate)
            hop = max(1, int(0.02 * sample_rate))
            candidates = np.arange(a, b, hop)
            local = np.array([np.sqrt(np.mean(envelope[max(0, t - window):min(len(envelope), t + window)] ** 2)) for t in candidates])
            best = int(candidates[int(np.argmin(local))])
            boundary = (best - begin) / sample_rate
            rms_db = round(float(20 * np.log10(max(local.min(), 1e-9))), 2)
        boundaries.append((boundary, rms_db))
        previous = boundary
    result = []
    start = line["start"]
    for index, part in enumerate(parts):
        end = line["end"] if index == len(parts) - 1 else round(line["start"] + boundaries[index][0], 2)
        piece = line | {"text": part, "source_text": line["text"], "start": round(start, 2), "end": end}
        if index < len(boundaries):
            piece["pause_rms_db"] = boundaries[index][1]
        result.append(piece)
        start = end
    return result


def audio_pieces(shot, timing, takes, root, lang):
    lines = timing.get("lines", [])
    assert len(lines) == len(shot["dialogue"])
    result = []
    for line, source in zip(lines, shot["dialogue"]):
        text = source["text" if lang == "zh" else "text_en"]
        take = takes[line_id(line["speaker"], spoken({}, text))]
        if line["end"] - line["start"] <= 12:
            result.append(line | {"source_text": line["text"]})
            continue
        parts = text_parts(line["text"], lang)
        result.extend(part_times(line, parts, root / take["wav"]))
    return result
