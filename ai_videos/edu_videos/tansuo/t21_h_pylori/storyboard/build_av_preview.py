from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from edu_video import SUB_FONT, SUB_FONTS_DIR, chunks, normalize

VERSION = "storyboard-av-v5"
MUSIC = ROOT / "ai_videos/edu_videos/tansuo/t11_inside_an_artery/previews/en210/audio/music_bed.m4a"
LANGUAGES = ("zh", "en")


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ass_time(seconds: float) -> str:
    centiseconds = max(0, round(seconds * 100))
    return f"{centiseconds // 360000}:{centiseconds // 6000 % 60:02d}:{centiseconds // 100 % 60:02d}.{centiseconds % 100:02d}"


def ass_text(text: str) -> str:
    return text.replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}").replace("\n", r"\N")


def caption_events(preview: dict, lang: str) -> list[str]:
    events = []
    for cue in preview["cues"]:
        speaker = f"{cue['who']}：" if lang == "zh" else f"{cue['who']}: "
        parts = chunks(speaker + cue["text"], lang)
        size = (lambda value: len(normalize(value))) if lang == "zh" else len
        weights = np.cumsum([0] + [size(part) for part in parts]) / max(sum(size(part) for part in parts), 1)
        for index, part in enumerate(parts):
            start = cue["t"] + (cue["end"] - cue["t"]) * float(weights[index])
            end = cue["t"] + (cue["end"] - cue["t"]) * float(weights[index + 1])
            events.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Default,,0,0,0,,{ass_text(part)}")
    return events


def write_captions(path: Path, preview: dict, manifest: dict, lang: str, notice_start: float) -> None:
    package = read(TOPIC / "package.json")
    notice = package["medical_notice"][lang]
    if lang == "zh":
        notice = notice.replace("。", "。" + r"\N", 1)
    else:
        words = notice.split()
        cut = math.ceil(len(words) / 2)
        notice = " ".join(words[:cut]) + r"\N" + " ".join(words[cut:])
    font_size = 38 if lang == "zh" else 34
    headline_size = 32 if lang == "zh" else 29
    beat_size = 24 if lang == "zh" else 22
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Default,{SUB_FONT},{font_size},&H00FFFFFF,&H00FFFFFF,&H00101418,&H80000000,-1,0,0,0,100,100,0,0,1,3,0,2,70,70,36,1
Style: Headline,{SUB_FONT},{headline_size},&H00FFFFFF,&H00FFFFFF,&H00101418,&H88000000,-1,0,0,0,100,100,0,0,3,10,0,8,120,120,24,1
Style: Beat,{SUB_FONT},{beat_size},&H00FFFFFF,&H00FFFFFF,&H00101418,&H88000000,0,0,0,0,100,100,0,0,3,8,0,8,160,160,86,1
Style: Badge,{SUB_FONT},20,&H00FFFFFF,&H00FFFFFF,&H00101418,&H88000000,0,0,0,0,100,100,0,0,3,6,0,3,20,28,26,1
Style: Notice,{SUB_FONT},32,&H00FFFFFF,&H00FFFFFF,&H00101418,&H90000000,-1,0,0,0,100,100,0,0,3,14,0,5,180,180,30,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    notice_duration = max(0.0, float(preview["duration"]) - notice_start)
    events = caption_events(preview, lang)
    screen_text = read(SB / "screen_text.json")
    cues = iter(preview["cues"])
    items = {item["title"].split(" ·", 1)[0]: item for item in preview["items"]}
    for scene in manifest["scenes"]:
        for shot in scene["shots"]:
            shot_id = shot["id"]
            item = items[shot_id]
            design = screen_text[shot_id]
            if shot_id not in {"V01", "V02", "V27"}:
                badge = "示意" if lang == "zh" else "Schematic"
                events.append(f"Dialogue: 2,{ass_time(item['t'])},{ass_time(item['end'])},Badge,,0,0,0,,{badge}")
            rows = []
            headline = design[f"headline_{lang}"]
            for line in shot["lines"]:
                cue = next(cues)
                if cue["text"] != line["text"] or cue["who"] != line["speaker"]:
                    raise ValueError(f"屏幕文字与配音 cue 不一致：{shot_id} {line['id']}")
                beats = [beat for beat in design["beats"] if beat["line"] == line["id"]]
                headline = next((beat[f"headline_{lang}"] for beat in beats if f"headline_{lang}" in beat), headline)
                rows.append((cue, beats, headline))
            for index, (cue, beats, headline) in enumerate(rows):
                if shot_id != "V27":
                    start = item["t"] if index == 0 else cue["t"]
                    end = rows[index + 1][0]["t"] if index + 1 < len(rows) else item["end"]
                    events.append(f"Dialogue: 2,{ass_time(start)},{ass_time(end)},Headline,,0,0,0,,{ass_text(headline)}")
                for beat_index, beat in enumerate(beats):
                    start = cue["t"] + (cue["end"] - cue["t"]) * beat_index / len(beats)
                    end = cue["t"] + (cue["end"] - cue["t"]) * (beat_index + 1) / len(beats)
                    events.append(f"Dialogue: 1,{ass_time(start)},{ass_time(end)},Beat,,0,0,0,,{ass_text(beat[lang])}")
    events.append(f"Dialogue: 3,{ass_time(notice_start)},{ass_time(notice_start + notice_duration)},Notice,,0,0,0,,{notice}")
    path.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")


def validate_inputs(manifest: dict, audio_preview: dict) -> None:
    sizes = set()
    for scene in manifest["scenes"]:
        for shot in scene["shots"]:
            path = ROOT / shot["image"]
            if not path.is_file():
                raise FileNotFoundError(shot["image"])
            with path.open("rb") as image:
                header = image.read(24)
            if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
                raise ValueError(f"关键帧不是PNG：{shot['id']}")
            sizes.add((int.from_bytes(header[16:20], "big"), int.from_bytes(header[20:24], "big")))
    if len(sizes) != 1:
        raise ValueError(f"关键帧尺寸不一致，concat静帧会丢镜：{sorted(sizes)}")
    frames = read(SB / "keyframe_manifest.json")
    for frame in frames["frames"]:
        path = ROOT / frame["path"]
        if sha(path) != frame["sha256"]:
            raise ValueError(f"关键帧指纹已变化：{frame['shot']}")
    if len(audio_preview["items"]) != frames["count"]:
        raise ValueError("音频时间轴与关键帧数量不一致")
    if audio_preview["duration"] <= 0 or not (ROOT / audio_preview["audio"]).is_file():
        raise ValueError("音频预览尚未生成")


def sync_review_timeline(lang: str, manifest: dict, audio_version: str) -> None:
    suffix = ".en" if lang == "en" else ""
    source = read(TOPIC / "audio/preview" / audio_version / ("en" if lang == "en" else "") / "timeline.json")
    planned = {shot["id"]: (scene, shot) for scene in manifest["scenes"] for shot in scene["shots"]}
    segments = {}
    for shot in source["shots"]:
        scene, plan = planned[shot["id"]]
        segment = segments.setdefault(scene["id"], {"title": scene["title"], "offset": shot["start"], "duration": 0, "lines": {}})
        segment["duration"] += shot["duration"]
        for actual, line in zip(shot["lines"], plan["lines"], strict=True):
            start = shot["start"] + actual["start"] - segment["offset"]
            end = shot["start"] + actual["end"] - segment["offset"]
            segment["lines"][line["id"]] = [round(start, 3), round(end, 3)]
    write(TOPIC / f"timeline{suffix}.json", {
        "fps": 30, "lang": lang, "total": source["total"],
        "timing_basis": f"actual_{audio_version}_remote_character_audio",
        "estimated": False, "segments": segments,
    })


def build_language(lang: str, music: Path | None) -> dict:
    suffix = ".en" if lang == "en" else ""
    manifest = read(TOPIC / f"audio/preview_manifest{suffix}.json")
    audio_preview = read(TOPIC / f"audio_preview{suffix}.json")
    validate_inputs(manifest, audio_preview)
    work = TOPIC / "renders/previews" / VERSION / lang
    work.mkdir(parents=True, exist_ok=True)
    concat = work / "images.ffconcat"
    entries = []
    for scene in manifest["scenes"]:
        for shot in scene["shots"]:
            entries.append({"image": ROOT / shot["image"], "duration": next(
                item["end"] - item["t"] for item in audio_preview["items"] if item["title"].startswith(shot["id"] + " ·"))})
    concat.write_text("".join(
        f"file '{entry['image'].as_posix()}'\nduration {entry['duration']:.3f}\n" for entry in entries
    ) + f"file '{entries[-1]['image'].as_posix()}'\n", encoding="utf-8")
    notice_start = next(item["t"] for item in audio_preview["items"] if item["title"].startswith("V27 ·"))
    captions = work / "captions.ass"
    write_captions(captions, audio_preview, manifest, lang, notice_start)
    output = work / f"t21_h_pylori.{lang}.{VERSION}.mp4"
    total = float(audio_preview["duration"])
    fonts = Path(os.path.relpath(SUB_FONTS_DIR, work)).as_posix()
    video_filter = (f"[0:v]scale=1280:720:force_original_aspect_ratio=decrease,"
                    f"pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x101418,fps=24,"
                    f"subtitles=captions.ass:fontsdir={fonts}[v]")
    cmd = ["ffmpeg", "-y", "-loglevel", "warning", "-f", "concat", "-safe", "0", "-i", str(concat),
           "-i", str(ROOT / audio_preview["audio"])]
    voice = "[1:a]aresample=48000"
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(music)]
        fade = max(0.0, notice_start - 1.0)
        audio_filter = (f"{voice},asplit=2[voice][key];"
                        f"[2:a]aresample=48000,atrim=0:{total},volume=-26dB,afade=t=in:d=2,"
                        f"afade=t=out:st={fade}:d=1,volume=0:enable='gte(t,{notice_start})'[music];"
                        f"[music][key]sidechaincompress=threshold=0.03:ratio=8:attack=30:release=500[ducked];"
                        f"[voice][ducked]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    else:
        audio_filter = f"{voice},loudnorm=I=-16:TP=-1.5:LRA=11[a]"
    cmd += ["-filter_complex", video_filter + ";" + audio_filter, "-map", "[v]", "-map", "[a]",
            "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-tune", "stillimage",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", str(output)]
    subprocess.run(cmd, cwd=work, check=True)
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                       "format=duration,size:stream=index,codec_name,codec_type,width,height,r_frame_rate,sample_rate,channels",
                                       "-of", "json", str(output)], capture_output=True, text=True, check=True).stdout)
    actual_duration = float(probe["format"]["duration"])
    if abs(actual_duration - total) > 0.15:
        raise ValueError(f"{lang} 视频时长 {actual_duration} 与音频时间轴 {total} 不一致")
    page_dir = TOPIC / "previews" / VERSION
    audio_version = manifest.get("audio_version", "")
    timeline = TOPIC / "audio/preview" / audio_version / ("en" if lang == "en" else "") / "timeline.json"
    sync_review_timeline(lang, manifest, audio_version)
    page = {
        "title": ("探索 · 胃 t21《胃里的长期住客》" if lang == "zh" else "Explore · Stomach t21: The Long-Term Guest in Your Stomach")
                 + f" · {'中文' if lang == 'zh' else 'English'}静帧音画粗剪 v5",
        "tagline": "28张故事板关键帧＋远程AI配音＋复用配乐；无Seedance动态镜头，仅用于整期听审、字幕与节奏检查。",
        "video": rel(output),
        "duration": actual_duration,
        "chapters": audio_preview["chapters"],
        "items": audio_preview["items"],
        "lang": lang,
        "languages": [{"lang": "zh", "label": "中文", "preview": rel(page_dir / "preview.json")},
                      {"lang": "en", "label": "English", "preview": rel(page_dir / "preview.en.json")}],
        "notes": [{"title": "候选边界", "items": [
            "这是静帧音画粗剪，不是动态成片；未提交Seedance视频生成。",
            "配乐复用血脂期已生成的music_bed.m4a，本候选未新增音乐生成；对白使用林和凯建立视频原声创建的长期角色音色，由media_generation_service生成。",
            "远程ASR未做；音色、发音、接话与实际听感仍需用户整期听审。",
            "v5仅重出V06（Scene 3 / Shot 1），按林的三视图、V01及已通过的V05恢复同一颈后低发髻；其余27镜和全部配音沿用v4。",
            "v4已改讲慢性胃炎与慢性萎缩性胃炎，并修复V05人物发型连戏；中文黏液/黏膜以同音字约束TTS发音，字幕保留规范字。",
            "片尾V27科普非医疗建议提示至少8秒且无配乐；当前版本未锁片、未发布。",
        ]}],
        "links": [{"label": "中文讲稿" if lang == "zh" else "English script", "path": rel(TOPIC / f"script{suffix}.md")},
                  {"label": "实际配音时间轴", "path": rel(timeline)},
                  {"label": "合成与技术信息", "path": rel(work / "build.json")}],
        "status": "static_storyboard_av_rough_cut_not_locked",
    }
    write(page_dir / f"preview{suffix}.json", page)
    build = {
        "version": VERSION, "lang": lang, "video": rel(output), "video_sha256": sha(output),
        "duration": actual_duration, "timeline_duration": total, "shots": len(entries), "scenes": len(manifest["scenes"]),
        "audio": audio_preview["audio"], "audio_sha256": sha(ROOT / audio_preview["audio"]),
        "voices": manifest["voices"],
        "screen_text": rel(SB / "screen_text.json"), "screen_text_sha256": sha(SB / "screen_text.json"),
        "music": rel(music) if music else None, "music_sha256": sha(music) if music else None,
        "notice_start": notice_start, "notice_duration": total - notice_start,
        "seedance_video_generation_calls": 0, "new_music_generation_calls": 0,
        "remote_asr": "not_run_unavailable", "user_listening": "pending", "locked": False, "probe": probe,
    }
    write(work / "build.json", build)
    print(f"{lang}: {actual_duration:.3f}s → {rel(output)}")
    return build


def main() -> None:
    music = MUSIC if MUSIC.is_file() else None
    if music is None:
        print("未找到复用配乐，改用纯配音", flush=True)
    builds = {lang: build_language(lang, music) for lang in LANGUAGES}
    write(TOPIC / "previews" / VERSION / "build.json", {"version": VERSION, "languages": builds})
    for lang in LANGUAGES:
        suffix = "" if lang == "zh" else "&lang=en"
        print(f"页面：/episode-preview?path=ai_videos/edu_videos/tansuo/t21_h_pylori/previews/{VERSION}{suffix}")


if __name__ == "__main__":
    main()
