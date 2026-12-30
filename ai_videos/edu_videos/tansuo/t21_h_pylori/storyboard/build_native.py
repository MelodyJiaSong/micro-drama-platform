"""Compile t21 v5 keyframes and actual bilingual timings into native 720p production inputs."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
TOPIC = ROOT / "ai_videos/edu_videos/tansuo/t21_h_pylori"
SB = TOPIC / "storyboard"
VOICES = {
    "林": "lin", "凯": "kai", "Lin": "lin", "Kai": "kai",
}


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build() -> dict[str, int]:
    source = read(SB / "shots.source.json")
    manifest = read(TOPIC / "audio/preview_manifest.json")
    images = {shot["id"]: shot["image"] for scene in manifest["scenes"] for shot in scene["shots"]}
    timelines = {
        lang: read(TOPIC / "audio/preview/storyboard-av-v4" / ("en" if lang == "en" else "") / "timeline.json")
        for lang in ("zh", "en")
    }
    timings = {
        lang: {shot["id"]: shot for shot in timeline["shots"]}
        for lang, timeline in timelines.items()
    }
    rows = []
    count = 0
    for scene in source["scenes"]:
        for shot in scene["shots"]:
            shot_id = shot["id"]
            count += 1
            durations = {lang: timings[lang][shot_id]["duration"] for lang in ("zh", "en")}
            if any(not 4 <= duration <= 30 for duration in durations.values()):
                raise ValueError(f"{shot_id}时长超出单段范围：{durations}")
            image = ROOT / images[shot_id]
            if not image.is_file():
                raise FileNotFoundError(image)
            prompts = {}
            for lang in ("zh", "en"):
                path = SB / "video_prompts" / ("zh" if lang == "zh" else "en") / f"{shot_id}.txt"
                path.parent.mkdir(parents=True, exist_ok=True)
                style = (
                    "v5 720p真人写实胃部科学纪录片；保持首帧人物、胃组织与微生物材质，动作自然克制，所有说明文字后期叠加。"
                    if lang == "zh" else
                    "V5 720p live-action-style stomach science documentary. Preserve the approved first-frame identities, organic tissue and microbial materials; restrained natural motion, all typography added in post."
                )
                identity = (
                    "林必须保持同一女性、黑色中分和颈后低圆发髻，不得变成短发、披发、马尾或高发髻；凯保持同一卷发男性。"
                    if "林" in shot["cast"] and "凯" in shot["cast"] else ""
                )
                motion = (
                    "只添加呼吸、眨眼、视线、手势、微生物或分子的自然小幅运动和克制运镜；保持首帧人物身份、服装、场景、器官与微生物数量及结构，不新增人物、文字、芯片、电路或电子展厅。"
                    if shot_id != "V27" else
                    "画面保持稳定，仅有极轻微光线变化；不新增人物、细菌、分子、文字或声音，不制作额外片尾卡。"
                )
                action = shot["action"] if lang == "zh" else shot["prompt"]
                dialogue = " / ".join(
                    f'{line["speaker"]}：{line["text"]}' for line in timings[lang][shot_id]["lines"]
                ) or "无对白"
                lines = [
                    style,
                    f'镜头：{shot_id} {shot["title"]}｜{scene["location"]}｜{scene["time"]}',
                    f'设计时长：中文{durations["zh"]}秒，英文{durations["en"]}秒；每语言一段，使用当前实际试听时间轴。',
                    f'首帧：keyframes/{image.name}',
                    f"画面动作：{action}",
                    f'摄影：{shot["camera"]}',
                    f'调度：{shot["action"]}',
                    "分拍：开头建立首帧状态，中段完成本镜动作与对白，末尾一秒稳定以便直接切换下一镜。",
                    f"本镜特效与运动约束：{motion}{identity}",
                    f'静帧审查保留的动态与标注边界：{shot["graphic"]}；所有微观颜色与尺度均为示意，不生成可读文字。',
                    "转场：保持同一故事镜号，最后一秒稳定；下一镜直接切换，不生成叠化文字或黑场。",
                    f'科学与后期图形边界：{shot["graphic"]}',
                    "分段生成安排：本镜每语言只生成一段，只说本段台词，不重复其他镜头。",
                    "原生配音声样：仅使用对应角色建立视频的同一语言原声参考音色，不使用preview配音作参考，不把参考录音拼入成片。",
                    f"台词（{'中文' if lang == 'zh' else 'English'}；由Seedance原生生成并保留）：{dialogue}",
                ]
                path.write_text("\n".join(lines) + "\n", encoding="utf-8")
                prompts[lang] = path
            rows.append({
                "id": shot_id,
                "visual_route": "seedance",
                "audio_use": "retain_native_video_audio",
                "video_prompt": rel(prompts["zh"]),
                "video_prompt_en": rel(prompts["en"]),
                "voice_references": {
                    lang: {
                        speaker: f"ai_videos/edu_videos/tansuo/_shared/cast/{VOICES[speaker]}/voice_{lang}.wav"
                        for speaker in dict.fromkeys(line["speaker"] for line in timings[lang][shot_id]["lines"])
                    }
                    for lang in ("zh", "en")
                },
                "estimated_segments": 1,
                "segment_timings_status": "one_segment_per_language_actual_v4_preview_timing_4_30s",
                "video_submitted": False,
                "audio_timeline": rel(TOPIC / "audio/preview/storyboard-av-v4/timeline.json"),
                "audio_timeline_en": rel(TOPIC / "audio/preview/storyboard-av-v4/en/timeline.json"),
                "segment_timings": {
                    lang: [{
                        "start": 0,
                        "end": timings[lang][shot_id]["duration"],
                        "lines": timings[lang][shot_id]["lines"],
                    }]
                    for lang in ("zh", "en")
                },
                "external_tts_in_final": False,
            })
    if count != 28:
        raise ValueError(f"镜头数不是28：{count}")
    output = {
        "version": "native720p-v5",
        "followup": 437,
        "provider": "seedance",
        "external_tts_in_final": False,
        "preview_only_audio": "既有整集音频只用于出片前听审和镜头时长，不进入成片，也不作为正片声音reference。",
        "voice_reference_policy": "仅林和凯各自建立视频提取的对应语言原始声样；不使用通用音色或其他角色声样。",
        "source_videos": {
            "林": "ai_videos/edu_videos/tansuo/_shared/cast/lin/turntable.mp4",
            "凯": "ai_videos/edu_videos/tansuo/_shared/cast/kai/turntable.mp4",
        },
        "generation_authorization": "follow-up437：用户在v5之后明确说“好了，开始出720p正片吧，出完了剪辑好了给我url”。Seedance 2.5，720p，16:9，28镜中英各一段；先完成代表镜头验收再提交其余镜头。",
        "shots": rows,
    }
    write_json(SB / "native_audio_manifest.json", output)
    return {"shots": count, "segments": count * 2, "prompts": count * 2}


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False))
