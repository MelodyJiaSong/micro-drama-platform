"""用角色原始中文声样经媒体服务生成正式候选配音；不使用试听TTS。"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[2]
VERSION = 'v7' if (SB / 'plan_v7.json').is_file() else 'v6'
PLAN_PATH = SB / f'plan_{VERSION}.json'
PLAN_VERSION = json.loads(PLAN_PATH.read_text(encoding='utf-8-sig'))['version']
FOLLOWUP = 250 if PLAN_VERSION.startswith('v9.0') else (220 if VERSION == 'v7' else 208)
OUT = TOPIC / "audio" / f"reference{FOLLOWUP}"
NATIVE_LINES = set() if VERSION == 'v7' else {"l29", "l30"}
REUSED_LINES = {"l01", "l02", "l03", "l04"} if FOLLOWUP == 250 else set()
ALIASES = {"林工": "林", "林": "林", "凯": "阿凯", "阿凯": "阿凯"}
CAST = {"林": "lin", "阿凯": "kai"}
AUTHORIZATION = ("用户follow-up250要求精简开关、删除1+1并增加芯片分层与分区内容；先完成新版中文创作三审与整集音频试听，试听批准后才提交新增视频。旧preview TTS不作为正片或视频声音参考。"
                 if FOLLOWUP == 250 else
                 "用户follow-up220要求扩充开关与计算解释并增加Seedance实景特效；先完成新版中文创作三审与整集音频试听，试听批准后才提交新增视频。旧preview TTS不作为正片或视频声音参考。"
                 if VERSION == 'v7' else
                 "用户follow-up208指出“btw你的配音也用错了”，要求应用血脂经验并全部修复；本轮按血脂局部同参考修复方式重制中文候选声音，不使用旧preview TTS，不新增Seedance视频。")
sys.path.insert(0, str(ROOT))
from tools.character_dialogue import CharacterDialogueReview
from tools.media_audio import LineRecords, run_manifest
from tools.media_client import MediaClient
from tools.service_request import RequestLog


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lines() -> tuple[list[dict[str, str]], dict[str, str], dict[str, Any]]:
    plan = read(PLAN_PATH)
    line_shots = {line: shot["id"] for scene in plan["scenes"] for shot in scene["shots"] for line in shot["lines"]}
    text = (TOPIC / "script.md").read_text(encoding="utf-8-sig")
    rows = re.findall(r"^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$", text, re.M)
    return [{"id": key, "speaker": ALIASES[speaker], "text": value.strip(), "shot": line_shots[key]}
            for key, speaker, value in rows], line_shots, read(TOPIC / "pronunciation.json")


def prepare() -> None:
    CharacterDialogueReview(TOPIC).require_pass()
    rows, _, pronunciation = lines()
    client = MediaClient()
    log = RequestLog(OUT)
    assets_path = OUT / "assets.json"
    assets = read(assets_path) if assets_path.is_file() else {}
    for speaker, slug in CAST.items():
        voice = read(TOPIC.parent / "_shared/cast" / slug / "voice.json")["voices"]["zh"]
        reference = ROOT / voice["reference"]
        expected = assets.get(speaker, {})
        if expected.get("sha256") != sha(reference) or not expected.get("id"):
            asset = log.invoke("media_generation_service", "POST /v1/assets", {"file": reference, "speaker": speaker},
                               lambda reference=reference: client.upload(reference))
            assets[speaker] = {"id": asset["id"], "path": voice["reference"], "sha256": sha(reference)}
    write(assets_path, assets)
    write(OUT / "authorization.json", {"quote": "所谓的开关降一点就行了，1+1的例子可以直接去掉，我们可以加上的是芯片里面有几层" if FOLLOWUP == 250 else "我需要多seedance video，多特效，少给我ppt" if VERSION == 'v7' else "btw你的配音也用错了", "authorization": AUTHORIZATION,
        "old_preview_tts_allowed": False, "new_seedance_video": "pending_new_audio_listening" if VERSION == 'v7' else False, "native_lines_preserved": sorted(NATIVE_LINES), "reused_reference225_lines": sorted(REUSED_LINES)})
    for speaker in CAST:
        items = []
        for row in rows:
            if row["speaker"] != speaker or row["id"] in NATIVE_LINES or row["id"] in REUSED_LINES:
                continue
            terms = [term for term in pronunciation["terms"] if term["lang"] == "zh"
                     and row["shot"] in term["shots"] and speaker in term["speakers"]]
            prompt = ("严格使用参考音频中说话人的音色、性别和声线，像面对面交流一样自然，保持正常语速和完整词尾。"
                      "不要音乐、音效、解释或额外的话。只朗读以下台词：\n" + row["text"])
            if terms:
                prompt += "\n\n读音提示只用于发声，不要读出来：" + "；".join(f"{term['display']}：{term['spoken']}" for term in terms)
            items.append({"id": row["id"], "text": prompt, "attempts": [1], "expected_text": row["text"], "shot": row["shot"]})
        manifest = OUT / speaker / "manifest.json"
        previous_manifest = read(manifest) if manifest.is_file() else {}
        write(manifest, {
            "path": str(TOPIC.relative_to(ROOT).as_posix()), "lang": "zh",
            "voice": {"voice_id": ""},
            "generation": {"options": {"reference_asset_ids": [assets[speaker]["id"]]}},
            "items": items, "authorization": AUTHORIZATION,
            **{key: previous_manifest[key] for key in ("retry_of", "retry_lines", "retry_reason") if key in previous_manifest},
        })
        print(f"准备 {speaker}: {len(items)}句，参考 {assets[speaker]['id']}")


def generate() -> None:
    prepare()
    result = {"followup": FOLLOWUP, "lang": "zh", "authorization": AUTHORIZATION,
              "old_preview_tts_allowed": False, "native_lines_preserved": sorted(NATIVE_LINES), "reused_reference225_lines": sorted(REUSED_LINES), "jobs": []}
    for speaker in CAST:
        manifest = OUT / speaker / "manifest.json"
        run_manifest(manifest, [])
        spec = read(manifest)
        records = LineRecords(manifest.parent)
        for item in spec["items"]:
            wav_path = OUT / speaker / f"{item['id']}_s1.wav"
            record = records.get(f"{item['id']}_s1.json")
            if record["text"] != item["text"] or record["sha256"] != sha(wav_path):
                raise ValueError(f"声音回执不符：{speaker}/{item['id']}")
            result["jobs"].append({"id": item["id"], "speaker": speaker, "shot": item["shot"],
                "expected_text": item["expected_text"], "wav": wav_path.relative_to(TOPIC).as_posix(),
                "sha256": record["sha256"], "request_id": record["request_id"], "job_id": record["job_id"],
                "model": record["model"], "options": record["options"],
                "retry_of": record.get("retry_of"), "retry_reason": record.get("retry_reason")})
    write(OUT / "run.json", result)
    print(json.dumps({"generated": len(result["jobs"]), "preserved_native": sorted(NATIVE_LINES)}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    prepare() if args.prepare else generate()
