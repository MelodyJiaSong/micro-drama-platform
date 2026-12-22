import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
MANIFEST = TOPIC / "storyboard/video_prompts/v7/manifest.json"
manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
script = (TOPIC / "script.md").read_text(encoding="utf-8")
rows = {key: (speaker, text.strip()) for key, speaker, text in re.findall(
    r"^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$", script, re.M)}
header = "台词必须使用当前中文内容并由对应角色原生表演，不能改成别的台词，不能套用旧口型："
for entry in manifest["shots"]:
    path = TOPIC / entry["prompt"]
    text = path.read_text(encoding="utf-8")
    prefix = text.split(header)[0]
    suffix = "\n\n不要字幕" + text.split("\n\n不要字幕", 1)[1]
    dialogue = "\n".join(f"{rows[line][0]}：{rows[line][1]}" for line in entry["lines"])
    updated = prefix + header + ("\n" + dialogue if dialogue else "") + suffix
    updated = updated.replace("01＋01＝10", "2＋0＝2").replace("01+01=10", "2+0=2")
    path.write_text(updated, encoding="utf-8")
    for line in entry["lines"]:
        assert f"{rows[line][0]}：{rows[line][1]}" in updated
print(f"已同步{len(manifest['shots'])}个视频提示词的当前浅显台词")
