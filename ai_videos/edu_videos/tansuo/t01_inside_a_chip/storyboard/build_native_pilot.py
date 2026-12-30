"""从当前v6分镜与试听时间轴编译v6_24原生试片资料包，不提交视频。"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[3]
PILOT = "v6_24"
VERSION = "v7-native-pilot189"
ALIASES = {"林工": "林", "林": "林", "Lin": "林", "凯": "阿凯", "阿凯": "阿凯", "Kai": "阿凯"}
CAST_SLUGS = {"林": "lin", "阿凯": "kai"}


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def script_lines(lang: str) -> dict[str, dict[str, str]]:
    suffix = ".en" if lang == "en" else ""
    text = (TOPIC / f"script{suffix}.md").read_text(encoding="utf-8-sig")
    rows = re.findall(r"^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$", text, re.M)
    return {key: {"speaker": ALIASES[speaker], "text": value.strip()} for key, speaker, value in rows}


def timelines() -> dict[str, dict[str, Any]]:
    result = {}
    for lang in ("zh", "en"):
        path = TOPIC / "audio/preview" / ("en" if lang == "en" else "") / "timeline.json"
        data = read(path)
        result[lang] = {shot["id"]: shot for shot in data["shots"]}
    return result


def normalized_lines(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "speaker": ALIASES[row["speaker"]],
            "text": row["text"],
            "start": float(row["start"]),
            "end": float(row["end"]),
        }
        for row in rows
    ]


def build_shot_plan(plan: dict[str, Any], times: dict[str, dict[str, Any]], direction: dict[str, Any]) -> dict[str, Any]:
    scripts = {lang: script_lines(lang) for lang in ("zh", "en")}
    scenes = []
    ordered = [shot for scene in plan["scenes"] for shot in scene["shots"]]
    for scene in plan["scenes"]:
        shots = []
        for source in scene["shots"]:
            shot_id = source["id"]
            specific = direction["shots"].get(shot_id, {})
            index = ordered.index(source)
            transition = f"承接至{ordered[index + 1]['id']}。" if index + 1 < len(ordered) else "本期结束。"
            zh = times["zh"][shot_id]
            en = times["en"][shot_id]
            duration = float(zh["duration"])
            cues = [
                {"start": 0, "end": round(duration * 0.2, 3), "action": "建立本镜对象、人物视线与所在空间。"},
                {"start": round(duration * 0.2, 3), "end": round(duration * 0.85, 3), "action": specific.get("motion", source["action"])},
                {"start": round(duration * 0.85, 3), "end": duration, "action": "保留结果并衔接下一镜。"},
            ]
            dialogue = []
            for line_id in source["lines"]:
                dialogue.append({
                    "speaker": scripts["zh"][line_id]["speaker"],
                    "text": scripts["zh"][line_id]["text"],
                    "text_en": scripts["en"][line_id]["text"],
                    "direction": "",
                })
            shots.append({
                "id": shot_id,
                "panel": source["image"],
                "duration_estimate": zh["duration"],
                "duration_estimate_en": en["duration"],
                "title": source["title"],
                "dialogue": dialogue,
                "camera": source["camera"],
                "blocking": specific.get("blocking", source.get("blocking", "讲机制时人物退到边上，保持结构不动。")),
                "cast": [ALIASES[name] for name in source.get("cast", ["林", "阿凯"])],
                "action": specific.get("motion", source["action"]),
                "cues": cues,
                "graphic": source.get("note", "") + "；所有文字、数字和尺标后期叠加。",
                "transition": transition,
                "min": source.get("min", 4),
                "timing_source": "audio/preview/timeline.json",
                "timing_source_en": "audio/preview/en/timeline.json",
                "audio_preview_start": zh["start"],
                "audio_preview_start_en": en["start"],
                "reference_image": rel(SB / source["image"]),
                "scientific_guardrails": specific.get("scientific_guardrails", []),
            })
        scenes.append({
            "id": scene["id"],
            "location": scene["location"],
            "time": scene["scale"],
            "purpose": scene["purpose"],
            "shots": shots,
        })
    return {
        "version": VERSION,
        "followup": 189,
        "stage": "全片镜号与试听时间轴交接；当前仅v6_24进入原生试片",
        "timing_basis": "当前v6双语试听时间轴；不是已生成视频实测时长",
        "board_title": plan["titles"]["zh"],
        "scenes": scenes,
    }


def segment_plan(shot: dict[str, Any]) -> list[dict[str, Any]]:
    lines = normalized_lines(shot["lines"])
    if len(lines) < 2:
        return [{"start": 0.0, "end": float(shot["duration"]), "lines": lines}]
    split = lines[0]["end"]
    return [
        {"start": 0.0, "end": split, "lines": lines[:1]},
        {"start": split, "end": float(shot["duration"]), "lines": lines[1:]},
    ]


def voice_references(times: dict[str, dict[str, Any]], lang: str) -> dict[str, str]:
    speakers = []
    for row in times[lang][PILOT]["lines"]:
        speaker = ALIASES[row["speaker"]]
        if speaker not in speakers:
            speakers.append(speaker)
    result = {}
    for speaker in speakers:
        voice_path = TOPIC.parent / "_shared/cast" / CAST_SLUGS[speaker] / "voice.json"
        result[speaker] = read(voice_path)["voices"][lang]["reference"]
    return result


def write_video_prompt(direction: dict[str, Any], shot: dict[str, Any], times: dict[str, dict[str, Any]], lang: str) -> Path:
    specific = direction["shots"][PILOT]
    duration = times[lang][PILOT]["duration"]
    other = times["en" if lang == "zh" else "zh"][PILOT]["duration"]
    path = SB / "video_prompts/v7" / lang / f"{PILOT}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    style = direction["video_style" if lang == "zh" else "video_style_en"]
    lines = [
        f"{VERSION} {PILOT} 量同一薄片；原生试片候选，未提交。",
        style,
        f"设计时长：本语言{duration}秒，另一语言{other}秒；按台词分两段，正式以原生音轨验收为准。",
        f"首帧：{specific['preview_image']}",
        f"画面动作：{specific['motion']}",
        f"摄影：{shot['camera']}",
        f"调度：{shot['blocking']}",
        "分拍：" + "；".join(f"{cue['start']:g}–{cue['end']:g}秒：{cue['action']}" for cue in shot["cues"]),
        "本镜特效与运动约束：只强调同一片硅的上下表面和厚度，镜头停在可继续放大的侧面剖口。",
        "科学边界：" + "；".join(specific["scientific_guardrails"]),
        f"转场：{shot['transition']}",
        f"科学与后期图形边界：{shot['graphic']}",
        "分段生成安排：第一段只生成凯的提问，第二段承接上一段末帧，只生成林的回答，不重复上一段台词。",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main() -> None:
    plan = read(SB / "plan_v6.json")
    direction = read(SB / "visual_direction.json")
    times = timelines()
    keyframe = SB / direction["shots"][PILOT]["preview_image"]
    if not keyframe.is_file():
        raise ValueError(f"试片首帧不存在：{keyframe}")
    shot_plan = build_shot_plan(plan, times, direction)
    pilot_shot = next(shot for scene in shot_plan["scenes"] for shot in scene["shots"] if shot["id"] == PILOT)
    segments = {lang: segment_plan(times[lang][PILOT]) for lang in ("zh", "en")}
    for lang in ("zh", "en"):
        expected = normalized_lines(times[lang][PILOT]["lines"])
        actual = [line for part in segments[lang] for line in part["lines"]]
        if actual != expected or len(segments[lang]) != 2:
            raise ValueError(f"{lang}试片分段未完整覆盖原对白")
    prompts = {lang: write_video_prompt(direction, pilot_shot, times, lang) for lang in ("zh", "en")}
    write(SB / "shot_plan.json", shot_plan)
    write(SB / "native_audio_manifest.json", {
        "version": VERSION,
        "followup": 189,
        "provider": "seedance",
        "external_tts_in_final": False,
        "preview_only_audio": "既有v6整集音频只用于出片前听审，不进入成片，也不作为正片声音reference。",
        "voice_reference_policy": "只用主角自己建立视频提取的对应语言原始声样。",
        "source_videos": {
            "林": "ai_videos/edu_videos/tansuo/_shared/cast/lin/turntable.mp4",
            "阿凯": "ai_videos/edu_videos/tansuo/_shared/cast/kai/turntable.mp4",
        },
        "generation_authorization": "用户选择“给我中文版先”，随后确认“已试听，授权生成”；仅中文v6_24两段720p，英文暂缓。",
        "submission_languages": direction["submission_languages"],
        "shots": [{
            "id": PILOT,
            "visual_route": "seedance",
            "audio_use": "native_video_audio_with_original_cast_references",
            "video_prompt": rel(prompts["zh"]),
            "video_prompt_en": rel(prompts["en"]),
            "voice_references": {lang: voice_references(times, lang) for lang in ("zh", "en")},
            "segment_timings_status": "每语言两段；第一段凯提问，第二段林回答并承接末帧",
            "video_submitted": False,
            "audio_timeline": "audio/preview/timeline.json",
            "audio_timeline_en": "audio/preview/en/timeline.json",
            "segment_timings": segments,
            "segment_actions": direction["shots"][PILOT]["segment_actions"],
            "visual_treatment": "photoreal_live_action_plus_spatial_vfx",
            "style_reference": rel(keyframe),
            "no_full_screen_slides": True,
            "external_tts_in_final": False,
        }],
    })
    print(json.dumps({"pilot": PILOT, "segment_counts": {lang: len(parts) for lang, parts in segments.items()}, "submission_languages": direction["submission_languages"], "keyframe": rel(keyframe)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
