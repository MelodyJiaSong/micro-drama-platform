"""Build t21 final 720p cuts with each video's original native audio."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
from array import array
from pathlib import Path

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(SB))
from build_av_preview import ass_text, ass_time
from edu_native_assemble import NativeAssembly
from edu_native_review import NativeMediaReview
from edu_native_video import NativeVideoProduction
from edu_video import SUB_FONT, SUB_FONTS_DIR, chunks

MUSIC = ROOT / "ai_videos/edu_videos/tansuo/t11_inside_an_artery/previews/en210/audio/music_bed.m4a"


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def overlay(path: Path, production: NativeVideoProduction, timeline: dict, lang: str, notice_start: float) -> None:
    package = read(TOPIC / "package.json")
    notice = package["medical_notice"][lang]
    if lang == "zh":
        notice = notice.replace("。", "。" + r"\N", 1)
    else:
        words = notice.split()
        cut = math.ceil(len(words) / 2)
        notice = " ".join(words[:cut]) + r"\N" + " ".join(words[cut:])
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
Style: Headline,{SUB_FONT},{headline_size},&H00FFFFFF,&H00FFFFFF,&H00101418,&H88000000,-1,0,0,0,100,100,0,0,3,10,0,8,120,120,24,1
Style: Beat,{SUB_FONT},{beat_size},&H00FFFFFF,&H00FFFFFF,&H00101418,&H88000000,0,0,0,0,100,100,0,0,3,8,0,8,160,160,86,1
Style: Badge,{SUB_FONT},20,&H00FFFFFF,&H00FFFFFF,&H00101418,&H88000000,0,0,0,0,100,100,0,0,3,6,0,3,20,28,26,1
Style: Notice,{SUB_FONT},32,&H00FFFFFF,&H00FFFFFF,&H00101418,&H90000000,-1,0,0,0,100,100,0,0,3,14,0,5,180,180,30,1
Style: Subtitle,{SUB_FONT},20,&H00FFFFFF,&H00FFFFFF,&H001F1D1D,&H00000000,0,0,0,0,100,100,0,0,1,1.2,0,2,40,40,22,1
Style: SubtitleTop,{SUB_FONT},20,&H00FFFFFF,&H00FFFFFF,&H001F1D1D,&H00000000,0,0,0,0,100,100,0,0,1,1.2,0,8,80,80,24,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    planned = {shot["id"]: shot for scene in production.plan["scenes"] for shot in scene["shots"]}
    designs = read(SB / "screen_text.json")
    events = []
    for shot in timeline["shots"]:
        shot_id = shot["id"]
        start = float(shot["offset"])
        end = start + float(shot["duration"])
        if shot_id not in {"V01", "V02", "V27"}:
            badge = "示意" if lang == "zh" else "Schematic"
            events.append(f"Dialogue: 2,{ass_time(start)},{ass_time(end)},Badge,,0,0,0,,{badge}")
        cues = [cue for cue in timeline["subtitles"] if cue["shot"] == shot_id]
        lines = planned[shot_id]["dialogue"]
        if len(cues) != len(lines):
            raise ValueError(f"{shot_id}原生字幕与故事板句号数量不一致")
        design = designs[shot_id]
        headline = design[f"headline_{lang}"]
        rows = []
        for index, (line, cue) in enumerate(zip(lines, cues, strict=True)):
            text = line["text"] if lang == "zh" else line["text_en"]
            speaker = line["speaker"] if lang == "zh" else ("Lin" if line["speaker"] == "林" else "Kai")
            if text != cue["text"] or speaker != cue["speaker"]:
                raise ValueError(f"{shot_id}原生字幕与故事板文本不一致")
            beats = [beat for beat in design["beats"] if beat["line"] == line["id"]]
            headline = next((beat[f"headline_{lang}"] for beat in beats if f"headline_{lang}" in beat), headline)
            rows.append((cue, beats, headline))
        for index, (cue, beats, headline) in enumerate(rows):
            parts = chunks(cue["text"], lang)
            weights = [max(len(part), 1) for part in parts]
            cursor = float(cue["start"])
            for part, weight in zip(parts, weights, strict=True):
                part_end = cursor + (float(cue["end"]) - float(cue["start"])) * weight / sum(weights)
                style = "SubtitleTop" if shot_id == "V10" else "Subtitle"
                events.append(f"Dialogue: 4,{ass_time(cursor)},{ass_time(part_end)},{style},,0,0,0,,{ass_text(part)}")
                cursor = part_end
            if shot_id not in {"V10", "V26", "V27"}:
                cue_start = start if index == 0 else float(cue["start"])
                cue_end = float(rows[index + 1][0]["start"]) if index + 1 < len(rows) else end
                events.append(f"Dialogue: 2,{ass_time(cue_start)},{ass_time(cue_end)},Headline,,0,0,0,,{ass_text(headline)}")
            if shot_id == "V26":
                continue
            for beat_index, beat in enumerate(beats):
                beat_start = float(cue["start"]) + (float(cue["end"]) - float(cue["start"])) * beat_index / len(beats)
                beat_end = float(cue["start"]) + (float(cue["end"]) - float(cue["start"])) * (beat_index + 1) / len(beats)
                events.append(f"Dialogue: 1,{ass_time(beat_start)},{ass_time(beat_end)},Beat,,0,0,0,,{ass_text(beat[lang])}")
    events.append(f"Dialogue: 3,{ass_time(notice_start)},{ass_time(timeline['duration'])},Notice,,0,0,0,,{notice}")
    path.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")


def finish(lang: str) -> dict:
    production = NativeVideoProduction(TOPIC)
    assembly = NativeAssembly(production)
    suffix = ".en" if lang == "en" else ""
    timeline_path = TOPIC / f"production_timeline{suffix}.json"
    timeline = read(timeline_path)
    source = TOPIC / "renders/assembled720p" / lang / "joined.mp4"
    if not source.is_file():
        raise FileNotFoundError(f"缺少保留视频原音、尚未叠加字幕与纲要的母版：{source}")
    if timeline.get("audio_repair"):
        raise RuntimeError("最终合成必须使用视频原音时间线，不能读取preview配音母版")
    if source.is_relative_to(TOPIC / "final") or source.parent.name == "final720p":
        raise RuntimeError("最终合成必须读取视频原音母版，不能重复叠加已完成版本")
    notice_start = next(float(shot["offset"]) for shot in timeline["shots"] if shot["id"] == "V27")
    work = TOPIC / "renders/assembled720p" / lang / "finish"
    work.mkdir(parents=True, exist_ok=True)
    captions = work / "overlay.ass"
    overlay(captions, production, timeline, lang, notice_start)
    output = TOPIC / "renders/exports/final720p" / f"t21_h_pylori{suffix}.final720p.mp4"
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.stem}.finish.tmp.mp4")
    fonts = Path(os.path.relpath(SUB_FONTS_DIR, work)).as_posix()
    cmd = ["ffmpeg", "-y", "-loglevel", "warning", "-i", str(source)]
    if MUSIC.is_file():
        cmd += ["-stream_loop", "-1", "-i", str(MUSIC)]
    total = float(timeline["duration"])
    silence_start = max(0.0, notice_start - 0.25)
    silence_duration = total - silence_start
    notice_duration = total - notice_start
    fade = max(0.0, notice_start - 1.0)
    processed = (
        f"[0:a]aresample=48000,asplit=2[voice][key];"
        f"[1:a]aresample=48000,atrim=0:{total},volume=-26dB,afade=t=in:d=2,"
        f"afade=t=out:st={fade}:d=1,volume=0:enable='gte(t,{notice_start})'[music];"
        f"[music][key]sidechaincompress=threshold=0.03:ratio=8:attack=30:release=500[ducked];"
        f"[voice][ducked]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[processed]"
        if MUSIC.is_file() else
        "[0:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11[processed]"
    )
    audio = (
        f"{processed};[processed]atrim=0:{silence_start},asetpts=PTS-STARTPTS[keep];"
        f"anullsrc=r=48000:cl=mono,atrim=0:{silence_duration},asetpts=PTS-STARTPTS[silence];"
        f"[keep][silence]concat=n=2:v=0:a=1[a]"
    )
    cmd += ["-filter_complex", f"[0:v]ass=overlay.ass:fontsdir={fonts}[v];{audio}",
            "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "libx264", "-crf", "18",
            "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart", str(temporary)]
    subprocess.run(cmd, cwd=work, check=True)
    decoded = subprocess.run(["ffmpeg", "-v", "error", "-i", str(temporary), "-f", "null", "-"],
                             capture_output=True, text=True, check=False)
    if decoded.returncode or decoded.stderr.strip():
        raise RuntimeError(f"{lang}完成版解码失败：{decoded.stderr[:300]}")
    temporary.replace(output)
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                       "format=duration,size:stream=codec_name,codec_type,width,height,r_frame_rate,sample_rate,channels,duration",
                                       "-of", "json", str(output)], capture_output=True, text=True, check=True).stdout)
    audio_streams = [stream for stream in probe["streams"] if stream.get("codec_type") == "audio"]
    if not audio_streams or float(audio_streams[0].get("duration", 0)) < total - 0.1:
        raise RuntimeError(f"{lang}音轨未覆盖完整片尾：{audio_streams}")
    tail_pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{notice_start:.3f}", "-i", str(output),
                               "-vn", "-ac", "1", "-ar", "48000", "-f", "s16le", "-"],
                              capture_output=True, check=True).stdout
    if not tail_pcm or any(array("h", tail_pcm)):
        raise RuntimeError(f"{lang}片尾{notice_duration:.3f}秒必须包含实际静音样本")
    timeline.update({
        "final": output.relative_to(TOPIC).as_posix(),
        "final_duration": float(probe["format"]["duration"]),
        "final_sha256": sha(output),
        "media": probe,
        "presentation": "native_video + original_native_audio + bilingual_dialogue_subtitles + t21_screen_guidance + reused_music + 8s_medical_notice",
        "audio_source": "Seedance original audio retained from each source video; preview dub not used",
        "finish_source": source.relative_to(TOPIC).as_posix(),
        "finish_source_sha256": sha(source),
        "music": rel(MUSIC) if MUSIC.is_file() else None,
        "music_sha256": sha(MUSIC) if MUSIC.is_file() else None,
        "notice_start": notice_start,
        "notice_duration": notice_duration,
        "notice_silence_pcm_verified": True,
    })
    write(timeline_path, timeline)
    srt = TOPIC / "renders/exports/final720p" / f"t21_h_pylori{suffix}.srt"
    assembly.write_srt(timeline, srt)
    preview_path = TOPIC / "previews" / f"native_{lang}" / f"preview{'.en' if lang == 'en' else ''}.json"
    assembly.preview(lang, timeline, timeline_path, srt, preview_path)
    preview = read(preview_path)
    preview["title"] = ('探索 · 胃 t21《胃里的长期住客》 · 中文 720p 最终剪辑版' if lang == "zh" else
                        'Explore · Stomach t21 “The Long-Term Guest” · English 720p Final Cut')
    preview["tagline"] = ("28镜动态视频 · 视频原音与原生口型 · 双语字幕与纲要 · 720p" if lang == "zh" else
                          "28 dynamic shots · Original video audio and native lip sync · Subtitles and visual guidance · 720p")
    preview["status"] = "final_cut_ready_for_user_confirmation"
    preview["languages"] = [
        {"lang": code, "label": "中文" if code == "zh" else "English",
         "preview": rel(TOPIC / "previews" / f"native_{code}" / f"preview{'.en' if code == 'en' else ''}.json")}
        for code in ("zh", "en")
    ]
    preview["timing_note"] = "镜头按最终视频真实时长拼接；字幕按各段视频原生对白时间排列，不使用preview配音时间。"
    preview["notes"] = [{"title": "最终剪辑", "items": [
        "28镜按真实时长剪辑，V02已针对电子界面问题局部处理，其余画面不整批重做。",
        "正式版保留各段视频自带原音，使声音对应原生口型；固定角色配音只用于preview。",
        "保留纲要、配乐和片尾至少8秒医疗提醒；片尾显式静音。",
        "最终编码的远程ASR、完整解码、浏览器播放与独立视觉审查证据见检查包。",
    ]}]
    write(preview_path, preview)
    review = NativeMediaReview(TOPIC)
    package = f'reviews/native_media/{lang}-{timeline["final_sha256"][:12]}'
    timeline["native_media_review"] = {"package": package, "status": "awaiting_actual_audio_and_visual_review"}
    write(timeline_path, timeline)
    if not (review.path(package) / "package.json").exists():
        review.prepare(timeline["final"], timeline_path.relative_to(TOPIC).as_posix(), lang, package, [])
    else:
        review.current(review.path(package))
    print(json.dumps({"lang": lang, "video": timeline["final"], "duration": timeline["final_duration"],
                      "sha256": timeline["final_sha256"], "preview": rel(preview_path), "review": package}, ensure_ascii=False))
    return timeline


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("languages", nargs="*", choices=["zh", "en"], default=["zh", "en"])
    args = parser.parse_args()
    for lang in dict.fromkeys(args.languages):
        finish(lang)


if __name__ == "__main__":
    main()
