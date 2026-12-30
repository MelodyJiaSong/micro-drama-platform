"""Build t21 storyboard artifacts and optionally generate Codex keyframes."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[5]
TOPIC = ROOT / "ai_videos/edu_videos/tansuo/t21_h_pylori"
SB = TOPIC / "storyboard"
SOURCE = SB / "shots.source.json"
LINE = re.compile(r"^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$", re.M)
HEAD = (
    "Cinematic film still, storyboard keyframe for a live-action-style educational science documentary about the stomach and Helicobacter pylori. "
    "Photorealistic fictional human presenters when present, natural skin texture, scientifically plausible tissue and microbial materials, soft cinematic key light, gentle rim light and subtle atmospheric depth. "
    "Spectacular but scientifically accountable effects only where they explain scale, local chemistry, tissue defense or treatment mechanism. "
    "Not cartoon, not fantasy, not medical horror. Molecular colors are explanatory coding, not literal visible colors. Leave room for post-production labels."
)
CHARS = (
    "Exactly two fictional presenters, not resembling any real public figure. Match the supplied identity sheets for faces, hair and clothing. "
    "Lin: East Asian Chinese woman in her early thirties, black hair in a neat low bun, no glasses, light grey work jacket with thin amber cuff stripes, white tee, dark trousers, grey sneakers, one round exploration watch on her LEFT wrist. "
    "Kai: young adult man of mixed Chinese and European heritage, wavy dark-brown hair, hazel eyes, tall and lanky, navy hoodie, khaki cargo pants, white sneakers, sand-colored crossbody bag. "
    "No additional person anywhere in the image."
)
TAIL = "No text, no letters, no numbers, no labels, no logos, no UI, no watermark. 16:9 landscape."


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lines(path: Path) -> tuple[dict[str, dict[str, str]], list[str]]:
    rows = LINE.findall(path.read_text(encoding="utf-8-sig"))
    return {key: {"speaker": who, "text": text} for key, who, text in rows}, [key for key, _, _ in rows]


def duration(shot: dict[str, Any], zh: dict[str, dict[str, str]], en: dict[str, dict[str, str]]) -> int:
    if not shot["lines"]:
        return int(shot.get("duration_min", 8))
    seconds: dict[str, float] = {}
    for lang, source in (("zh", zh), ("en", en)):
        total = 0.0
        for key in shot["lines"]:
            text = source[key]["text"]
            if lang == "zh":
                total += len(re.sub(r"[\s，。！？、：“”‘’；—…,.!?;:\-]", "", text)) / 4.2 + 0.8
            else:
                total += len(re.findall(r"\b[\w’'-]+\b", text)) / 2.5 + 0.8
        seconds[lang] = total + 2.4
    return max(4, math.ceil(max(seconds.values())))


def prompt_text(shot: dict[str, Any]) -> str:
    parts = [HEAD, shot["prompt"]]
    if shot["cast"]:
        parts.append(CHARS)
    parts.append(TAIL)
    return "\n\n".join(parts)


def build() -> dict[str, Any]:
    spec = json.loads(SOURCE.read_text(encoding="utf-8"))
    zh, zh_order = lines(TOPIC / "script.md")
    en, en_order = lines(TOPIC / "script.en.md")
    if zh_order != en_order:
        raise ValueError("中英文句号不一致")
    shot_lines = [key for scene in spec["scenes"] for shot in scene["shots"] for key in shot["lines"]]
    if shot_lines != zh_order:
        raise ValueError("故事板未按讲稿顺序完整覆盖全部句号")
    ids = [shot["id"] for scene in spec["scenes"] for shot in scene["shots"]]
    if len(ids) != len(set(ids)):
        raise ValueError("镜号重复")
    (SB / "prompts").mkdir(parents=True, exist_ok=True)
    (SB / "keyframes").mkdir(parents=True, exist_ok=True)
    output_scenes = []
    total = 0
    for scene in spec["scenes"]:
        out_shots = []
        for shot in scene["shots"]:
            length = duration(shot, zh, en)
            if length > 30:
                raise ValueError(f"{shot['id']}估算{length}秒，超过30秒，需拆镜")
            total += length
            image = SB / "keyframes" / shot.get("image_file", f"{shot['id']}_v1.png")
            prompt_path = SB / "prompts" / f"{shot['id']}.txt"
            prompt_path.write_text(prompt_text(shot), encoding="utf-8")
            dialogue = [
                {
                    "speaker": zh[key]["speaker"],
                    "text": zh[key]["text"],
                    "text_en": en[key]["text"],
                    "id": key,
                    "direction": "",
                }
                for key in shot["lines"]
            ]
            out = dict(shot)
            out.update(
                key=shot["id"],
                panel=shot["id"],
                duration=length,
                duration_estimate=length,
                duration_estimate_en=length,
                durationBasis="bilingual_script_estimate_before_audio",
                min=int(shot.get("duration_min", 4)),
                dialogue=dialogue,
                blocking=shot["action"],
                beats=f"0–1.2秒：建立空间与对象。；1.2–{max(1.2, length - 1)}秒：{shot['action']}；末尾1秒：保留状态并接下一镜。",
                image={"path": image.relative_to(ROOT).as_posix()},
                framePrompt=prompt_path.relative_to(ROOT).as_posix(),
                previewVideo="",
                sourceLinks=[],
                note="故事板候选；静帧、动态、声音和成片分别验收，未通过前不提交视频。",
            )
            out_shots.append(out)
        output_scenes.append({k: v for k, v in scene.items() if k != "shots"} | {"shots": out_shots})
    fingerprints = {"script.md": sha(TOPIC / "script.md"), "script.en.md": sha(TOPIC / "script.en.md")}
    shot_plan = {
        "version": spec["version"],
        "date": spec["date"],
        "followup": spec["followup"],
        "stage": "故事板候选，用户review与静帧验收待做",
        "timing_basis": "双语讲稿估算；配音后由实际音频时间轴替换",
        "board_title": spec["title"],
        "review_status": "not_reviewed",
        "estimated_seconds": total,
        "source": SOURCE.relative_to(ROOT).as_posix(),
        "source_sha256": fingerprints,
        "scenes": output_scenes,
    }
    board = {
        "title": spec["title"],
        "eyebrow": "教学视频 · 探索 · t21 幽门螺杆菌",
        "lang": "zh",
        "version": spec["version"],
        "updated": spec["date"],
        "source_sha256": fingerprints,
        "notes": [
            "七场二十八镜故事板候选；正式生成方式在用户review后确定。",
            "所有微观结构、人物缩小、颜色和分子路径均为示意，文字与数值由后期叠加。",
            "逐角色双语审查已通过；整段会话复核、屏幕文字审和用户听审不由此替代。",
            "片尾V27至少8秒科普非医疗建议提示。",
        ],
        "links": [
            {"label": "镜头设计源", "path": SOURCE.relative_to(ROOT).as_posix()},
            {"label": "事实台账", "path": "ai_videos/edu_videos/tansuo/t21_h_pylori/claims.json"},
            {"label": "中文讲稿", "path": "ai_videos/edu_videos/tansuo/t21_h_pylori/script.md"},
            {"label": "英文讲稿", "path": "ai_videos/edu_videos/tansuo/t21_h_pylori/script.en.md"},
            {"label": "研究档案", "path": "ai_videos/edu_videos/tansuo/t21_h_pylori/research/dossier.md"},
            {"label": "最终静帧指纹", "path": "ai_videos/edu_videos/tansuo/t21_h_pylori/storyboard/keyframe_manifest.json"},
        ],
        "scenes": output_scenes,
    }
    (SB / "shot_plan.json").write_text(json.dumps(shot_plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (SB / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    script_shots = {
        "version": spec["version"],
        "status": "当前脚本与稳定镜号对应；音频、画面和成片验收另记",
        "shots": [
            {
                "shot": shot["id"],
                "scene": scene["id"],
                "script_segment": scene["id"],
                "lines": shot["lines"],
                "claims": shot["claims"],
                "silent": not bool(shot["lines"]),
            }
            for scene in output_scenes
            for shot in scene["shots"]
        ],
    }
    (TOPIC / "script_shots.json").write_text(json.dumps(script_shots, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    frame_rows = [
        {
            "shot": shot["id"],
            "path": shot["image"]["path"],
            "sha256": sha(ROOT / shot["image"]["path"]),
        }
        for scene in output_scenes
        for shot in scene["shots"]
        if (ROOT / shot["image"]["path"]).is_file()
    ]
    keyframe_manifest = {
        "version": spec["version"],
        "source_sha256": fingerprints,
        "status": "28_final_static_frames" if len(frame_rows) == len(ids) else "incomplete",
        "count": len(frame_rows),
        "frames": frame_rows,
    }
    (SB / "keyframe_manifest.json").write_text(json.dumps(keyframe_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for lang in ("zh", "en"):
        voices: dict[str, dict[str, str]] = {}
        for character, asset in (("林", "lin"), ("凯", "kai")):
            voice_spec = json.loads((ROOT / f"ai_videos/edu_videos/tansuo/_shared/cast/{asset}/voice.json").read_text(encoding="utf-8"))
            speaker = character if lang == "zh" else asset.capitalize()
            voices[speaker] = {"voice_id": voice_spec["voices"][lang]["voice_id"]}
        audio_scenes = []
        for scene in output_scenes:
            audio_shots = []
            for shot in scene["shots"]:
                audio_shots.append({
                    "id": shot["id"],
                    "title": shot["title"],
                    "image": shot["image"]["path"],
                    "min": shot["min"],
                    "lines": [
                        {
                            "id": line["id"],
                            "speaker": line["speaker"] if lang == "zh" else ("Lin" if line["speaker"] == "林" else "Kai"),
                            "text": line["text"] if lang == "zh" else line["text_en"],
                        }
                        for line in shot["dialogue"]
                    ],
                })
            audio_scenes.append({"id": scene["id"], "title": scene["location"], "subtitle": scene["time"], "shots": audio_shots})
        manifest = {
            "title": f"{spec['title']} · {'中文' if lang == 'zh' else 'English'}试听",
            "path": TOPIC.relative_to(ROOT).as_posix(),
            "lang": lang,
            "voices": voices,
            "say": {"黏液": "年液", "黏膜": "年膜"} if lang == "zh" else {},
            "defaults": {"lead": 0.6, "gap": 0.35, "tail": 0.8, "min": 4, "max": 30},
            "source_sha256": fingerprints,
            "preview_audio_only": True,
            "audio_version": "storyboard-av-v4",
            "review_status": "not_generated_or_listened",
            "notes": [{"title": "预览边界", "items": ["远程声音服务生成，仅用于整期听审，不进成片。", "林和凯使用各自建立视频原声创建的长期角色音色，不用通用播客音色。", "V27保留至少8秒科普非医疗建议提示。", "远程ASR未做时不以本地模型代替。"]}],
            "scenes": audio_scenes,
        }
        audio_dir = TOPIC / "audio"
        audio_dir.mkdir(parents=True, exist_ok=True)
        name = "preview_manifest.json" if lang == "zh" else "preview_manifest.en.json"
        (audio_dir / name).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"shots": len(ids), "scenes": len(output_scenes), "estimated_seconds": total, "source_sha256": fingerprints}


def generate(only: set[str], jobs: int) -> list[tuple[str, str]]:
    spec = json.loads(SOURCE.read_text(encoding="utf-8"))
    shots = [shot for scene in spec["scenes"] for shot in scene["shots"] if not only or shot["id"] in only]

    def job(shot: dict[str, Any]) -> tuple[str, str]:
        out = SB / "keyframes" / shot.get("image_file", f"{shot['id']}_v1.png")
        if out.exists():
            return shot["id"], "exists"
        prompt_path = SB / "prompts" / f"{shot['id']}.txt"
        if not prompt_path.exists():
            prompt_path.parent.mkdir(parents=True, exist_ok=True)
            prompt_path.write_text(prompt_text(shot), encoding="utf-8")
        cmd = [sys.executable, str(ROOT / "tools/codex_image.py"), "--out", str(out), "--prompt-file", str(prompt_path)]
        refs = [ROOT / ref for ref in spec["char_refs"]] if shot["cast"] else []
        refs.append(ROOT / shot.get("style_ref", spec["style_ref"]))
        for ref in refs:
            cmd += ["--ref", str(ref)]
        try:
            result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=960)
            log = result.stdout + "\n" + result.stderr
        except subprocess.TimeoutExpired as exc:
            log = (exc.stdout or "") + "\n" + (exc.stderr or "") + "\nTIMEOUT"
        (SB / "prompts" / f"{shot['id']}.log").write_text(log, encoding="utf-8")
        status = "ok" if out.exists() else "FAIL: " + (log.strip().splitlines() or ["unknown"])[-1][:300]
        return shot["id"], status

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        return list(pool.map(job, shots))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    print(json.dumps(build(), ensure_ascii=False), flush=True)
    if args.generate:
        for key, status in generate(set(args.ids), max(1, min(args.jobs, 6))):
            print(key, status, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
