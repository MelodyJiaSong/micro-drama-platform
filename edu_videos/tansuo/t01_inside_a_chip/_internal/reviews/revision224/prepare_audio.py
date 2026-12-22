import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
OUT = TOPIC / "audio/reference224"
OUT.mkdir(parents=True, exist_ok=True)
script = (TOPIC / "script.md").read_text(encoding="utf-8")
rows = {key: (speaker, text.strip()) for key, speaker, text in re.findall(r"^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$", script, re.M)}
plan = json.loads((TOPIC / "storyboard/plan_v7.json").read_text(encoding="utf-8"))
ordered = [(shot["id"], line) for scene in plan["scenes"] for shot in scene["shots"] for line in shot["lines"]]
previous = {job["id"]: job for job in json.loads((TOPIC / "audio/reference222/run.json").read_text(encoding="utf-8"))["jobs"]}
references = {"林": "3b51c4c8-2a5c-5e59-b050-3696f8ea073c", "阿凯": "fec62e2f-b3d4-5331-91a1-3e658c26315f"}
items = {"林": [], "阿凯": []}
reused = []
for shot, line_id in ordered:
    speaker, text = rows[line_id]
    speaker = "林" if speaker == "林" else "阿凯"
    if previous.get(line_id, {}).get("expected_text") == text:
        reused.append(line_id)
        continue
    prompt = "严格使用参考音频中说话人的音色、性别和声线，像面对面交流一样自然，保持正常语速和完整词尾。不要音乐、音效、解释或额外的话。只朗读以下台词：\n" + text
    if line_id == "l34":
        prompt += "\n\n读音提示只用于发声，不要读出来：180读作一百八十。"
    if line_id in {"l47", "l48", "l49", "l50", "l51", "l52", "l55", "l56"}:
        prompt += "\n\n读音提示只用于发声，不要读出来：数字和算式都用日常中文自然读，0读零，1读一，加号读加，等号读等于。"
    if line_id == "l66":
        prompt += "\n\n读音提示只用于发声，不要读出来：硅片读guī piàn。"
    items[speaker].append({"id": line_id, "text": prompt, "attempts": [1], "expected_text": text, "shot": shot})
for speaker in ("林", "阿凯"):
    folder = OUT / speaker
    folder.mkdir(parents=True, exist_ok=True)
    manifest = {"path": "edu_videos/tansuo/t01_inside_a_chip", "lang": "zh", "voice": {"voice_id": ""},
                "generation": {"options": {"reference_asset_ids": [references[speaker]]}}, "items": items[speaker]}
    (folder / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
shutil.copy2(TOPIC / "audio/reference222/assets.json", OUT / "assets.json")
(OUT / "authorization.json").write_text(json.dumps({
    "quote": "还是太多implementation detial和terms了比如，二进制，电子，通路，我们要用浅显的语言来科普，不然观众不爱看，可以简化下",
    "authorization": "按follow-up 220继续修改当前中文制作；配音经media_generation_service默认远程能力生成。",
    "scope": f"v8.0浅显版共{len(ordered)}句，{len(reused)}句文本未变复用reference222，其余{len(ordered)-len(reused)}句新生成。",
    "old_preview_tts_allowed": False, "new_seedance_video": "pending_new_audio_listening"
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(OUT / "reused.json").write_text(json.dumps({"reused_from": "audio/reference222", "line_ids": reused}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print({"lines": len(ordered), "new": len(ordered)-len(reused), "reused": reused, "林_new": len(items["林"]), "阿凯_new": len(items["阿凯"])})
