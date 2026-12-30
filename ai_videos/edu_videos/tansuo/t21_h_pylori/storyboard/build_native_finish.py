"""Build t21 final 720p cuts with each video's original native audio."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from array import array
from pathlib import Path
from PIL import ImageFont

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(SB))
from build_av_preview import ass_text, ass_time
from edu_native_assemble import NativeAssembly
from edu_native_review import NativeMediaReview
from edu_native_video import NativeVideoProduction
from edu_video import SUB_FONT, SUB_FONTS_DIR, chunks, srt_time

MUSIC = ROOT / "ai_videos/edu_videos/tansuo/t11_inside_an_artery/previews/en210/audio/music_bed.m4a"
SUBTITLE_SIZE = 20 * 3


def caption_parts(text: str, lang: str) -> list[str]:
    font = ImageFont.truetype(str(SUB_FONTS_DIR / 'MiSans-Regular.ttf'), SUBTITLE_SIZE)
    result = []
    for part in chunks(text, lang):
        while font.getlength(part) > 1120:
            end = max(index for index in range(1, len(part)) if font.getlength(part[:index]) <= 1120)
            if lang == 'en':
                end = part.rfind(' ', 0, end + 1)
                if end <= 0:
                    raise ValueError(f'英文字幕存在无法容纳的单词：{part}')
            else:
                boundary = max((part.rfind(mark, 0, end + 1) for mark in '，、：；'), default=-1)
                if boundary >= end // 2:
                    end = boundary + 1
            result.append(part[:end].strip().rstrip('，。；：'))
            part = part[end:].strip()
        if part:
            result.append(part)
    return result


def write_captions(timeline: dict, path: Path) -> None:
    rows = []
    for cue in timeline['subtitles']:
        for part, start, end in caption_events(cue, timeline['lang']):
            rows.append(f'{len(rows) + 1}\n{srt_time(start)} --> {srt_time(end)}\n{part}\n')
    path.write_text('\n'.join(rows), encoding='utf-8')


def caption_events(cue: dict, lang: str):
    parts = caption_parts(cue['text'], lang)
    total = sum(len(part) for part in parts)
    cursor = float(cue['start'])
    position = 0
    for part in parts:
        if 'character_timings' in cue:
            count = len(re.sub(r'[^\w]', '', part))
            selected = cue['character_timings'][position:position + count]
            if len(selected) != count:
                raise ValueError('字幕与真实ASR字级时间戳数量不符')
            start, end = selected[0]['start'], selected[-1]['end']
            position += count
        else:
            start = cursor
            end = cursor + (float(cue['end']) - float(cue['start'])) * len(part) / total
        yield part, float(start), float(end)
        cursor = float(end)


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
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Badge,{SUB_FONT},20,&H00FFFFFF,&H00FFFFFF,&H00101418,&H88000000,0,0,0,0,100,100,0,0,3,6,0,3,20,28,26,1
Style: Notice,{SUB_FONT},32,&H00FFFFFF,&H00FFFFFF,&H00101418,&H90000000,-1,0,0,0,100,100,0,0,3,14,0,5,180,180,30,1
Style: Subtitle,{SUB_FONT},{SUBTITLE_SIZE},&H00FFFFFF,&H00FFFFFF,&H001F1D1D,&H00000000,0,0,0,0,100,100,0,0,1,2.5,0,2,60,60,26,1
Style: SubtitleRaised,{SUB_FONT},{SUBTITLE_SIZE},&H00FFFFFF,&H00FFFFFF,&H001F1D1D,&H00000000,0,0,0,0,100,100,0,0,1,2.5,0,2,60,60,160,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    planned = {shot["id"]: shot for scene in production.plan["scenes"] for shot in scene["shots"]}
    events = []
    if lang == 'zh' and timeline.get('v26_text_repair'):
        shot = next(row for row in timeline['shots'] if row['id'] == 'V26')
        start, end = float(shot['offset']) + 3.4, float(shot['offset']) + 9.95
        events.extend([
            f'Dialogue: 0,{ass_time(start)},{ass_time(end)},Badge,,0,0,0,,{{\\an7\\pos(438,355)\\p1\\bord0\\shad0\\1c&H232B32&\\fad(120,300)}}m 0 0 l 372 0 372 50 0 50',
            f'Dialogue: 1,{ass_time(start)},{ass_time(end)},Badge,,0,0,0,,{{\\an5\\pos(624,380)\\fs28\\bord0.6\\shad0\\fad(120,300)}}按医嘱复查确认根除',
        ])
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
        rows = []
        for index, (line, cue) in enumerate(zip(lines, cues, strict=True)):
            text = line["text"] if lang == "zh" else line["text_en"]
            speaker = line["speaker"] if lang == "zh" else ("Lin" if line["speaker"] == "林" else "Kai")
            if text != cue["text"] or speaker != cue["speaker"]:
                raise ValueError(f"{shot_id}原生字幕与故事板文本不一致")
            rows.append(cue)
        for cue in rows:
            for part, cursor, part_end in caption_events(cue, lang):
                style = "SubtitleRaised" if shot_id == "V10" else "Subtitle"
                events.append(f"Dialogue: 4,{ass_time(cursor)},{ass_time(part_end)},{style},,0,0,0,,{ass_text(part)}")
    events.append(f"Dialogue: 3,{ass_time(notice_start)},{ass_time(timeline['duration'])},Notice,,0,0,0,,{notice}")
    path.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")


def finish(lang: str, version: str = 'final720p') -> dict:
    production = NativeVideoProduction(TOPIC)
    assembly = NativeAssembly(production)
    suffix = ".en" if lang == "en" else ""
    timeline_path = (TOPIC / f"production_timeline{suffix}.json" if version == 'final720p' else
                     TOPIC / f'_internal/{version}/production_timeline{suffix}.json')
    timeline = read(timeline_path)
    source = (TOPIC / timeline.get('finish_source', f'renders/assembled720p/{lang}/joined.mp4') if version == 'final720p' else
              TOPIC / f'renders/{version}/assembled/{lang}/joined.mp4')
    if not source.is_file():
        raise FileNotFoundError(f"缺少保留视频原音、尚未叠加字幕与纲要的母版：{source}")
    if timeline.get("audio_repair"):
        raise RuntimeError("最终合成必须使用视频原音时间线，不能读取preview配音母版")
    if source.is_relative_to(TOPIC / "final") or source.parent.name == "final720p":
        raise RuntimeError("最终合成必须读取视频原音母版，不能重复叠加已完成版本")
    notice_start = next(float(shot["offset"]) for shot in timeline["shots"] if shot["id"] == "V27")
    work = source.parent / 'finish'
    work.mkdir(parents=True, exist_ok=True)
    captions = work / "overlay.ass"
    overlay(captions, production, timeline, lang, notice_start)
    output = TOPIC / f"renders/exports/{version}" / f"t21_h_pylori{suffix}.{version}.mp4"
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
        f"[0:a]aresample=48000,asetpts=N/SR/TB,asplit=2[voice][key];"
        f"[1:a]aresample=48000,atrim=0:{total},volume=-26dB,afade=t=in:d=2,"
        f"afade=t=out:st={fade}:d=1,volume=0:enable='gte(t,{notice_start})'[music];"
        f"[music][key]sidechaincompress=threshold=0.03:ratio=8:attack=30:release=500[ducked];"
        f"[voice][ducked]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[processed]"
        if MUSIC.is_file() else
        "[0:a]aresample=48000,asetpts=N/SR/TB,loudnorm=I=-16:TP=-1.5:LRA=11[processed]"
    )
    audio = (
        f"{processed};[processed]atrim=0:{silence_start},asetpts=PTS-STARTPTS[keep];"
        f"anullsrc=r=48000:cl=mono,atrim=0:{silence_duration},asetpts=PTS-STARTPTS[silence];"
        f"[keep][silence]concat=n=2:v=0:a=1[a]"
    )
    cmd += ["-filter_complex", f"[0:v]fps=30,ass=overlay.ass:fontsdir={fonts}[v];{audio}",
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
        "presentation": "native_video + original_native_audio + 60px_dialogue_subtitles + no_upper_headlines_or_beats + reused_music + 8s_medical_notice",
        "subtitle_size": SUBTITLE_SIZE,
        "upper_guidance": False,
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
    srt = output.with_suffix('.srt')
    write_captions(timeline, srt)
    preview_name = f'native_{lang}' if version == 'final720p' else f'{version}_{lang}'
    preview_path = TOPIC / "previews" / preview_name / f'preview{suffix}.json'
    assembly.preview(lang, timeline, timeline_path, srt, preview_path)
    preview = read(preview_path)
    preview["title"] = ('探索 · 胃 t21《胃里的长期住客》 · 中文 720p 最终剪辑版' if lang == "zh" else
                        'Explore · Stomach t21 “The Long-Term Guest” · English 720p Final Cut')
    preview["tagline"] = "720p · 视频原音 · 3倍对白字幕 · 无上方标题与提示"
    preview["status"] = f"{version}_pending_listening_and_visual_review"
    preview["languages"] = [
        {"lang": code, "label": "中文" if code == "zh" else "English",
         "preview": rel(TOPIC / "previews" / (f'native_{code}' if version == 'final720p' else f'{version}_{code}') / f'preview{".en" if code == "en" else ""}.json')}
        for code in ("zh", "en")
    ]
    preview["timing_note"] = "镜头按最终视频真实时长拼接；字幕按各段视频原生对白时间排列，不使用preview配音时间。"
    preview["notes"] = [{"title": "最终剪辑", "items": [
        "28镜按真实时长剪辑，V02已针对电子界面问题局部处理，其余画面不整批重做。",
        "正式版保留各段视频自带原音，使声音对应原生口型；固定角色配音只用于preview。",
        "已撤去上方标题与提示，字幕从20放大至60并重新断句；保留示意标记和片尾8秒医疗提醒。",
        "本次修订的远程ASR、独立视觉及实际听感分别记录，旧版通过不代表本版通过。",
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
    parser.add_argument('--version', default='final720p')
    args = parser.parse_args()
    for lang in dict.fromkeys(args.languages):
        finish(lang, args.version)


if __name__ == "__main__":
    main()
