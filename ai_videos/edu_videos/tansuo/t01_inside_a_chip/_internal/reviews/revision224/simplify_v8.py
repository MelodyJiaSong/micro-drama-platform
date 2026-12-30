import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
SB = TOPIC / "storyboard"
REMOVED = {"v7_08", "v7_12", "v7_13", "v7_28", "v7_29", "v7_33", "v7_34"}
REMOVED_LINES = {"l12", "l13", "l22", "l23", "l24", "l25", "l53", "l54", "l55", "l56", "l63", "l64", "l65"}
TITLES = {
    "v7_09": "放大来看", "v7_10b": "两头和控制端", "v7_11": "开就是电好走", "v7_14": "关就是电难走",
    "v7_15": "不用人一下一下按", "v7_16": "给两种状态起记号", "v7_17": "一排状态一起表示",
    "v7_18": "绿色也能表示出来", "v7_19": "下一步要有做法", "v7_22": "变的是接法",
    "v7_23": "计算就是按办法改变", "v7_25": "两盏灯表示结果", "v7_26": "一加一得到二",
    "v7_27": "两盏灯各有接法", "v7_29": "不是背答案", "v7_30": "很多开关一起算",
    "v7_31": "数值变，照片也变", "v7_32": "从头说回来", "v7_35": "一起制造，一起工作"
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


plan = read(SB / "plan_v7.json")
for scene in plan["scenes"]:
    scene["shots"] = [shot for shot in scene["shots"] if shot["id"] not in REMOVED]
    for shot in scene["shots"]:
        shot["title"] = TITLES.get(shot["id"], shot["title"])
    if scene["id"] == "c02":
        scene["location"] = "先看一个小开关"
        scene["purpose"] = "从很多小开关里挑一个放大观察"
        scene["question"] = "小开关没有会动的接点，怎么让电走或者停？"
    elif scene["id"] == "c03":
        scene["location"] = "开关到底在开关什么"
        scene["purpose"] = "用好不好走理解开和关"
        scene["question"] = "没有接点，电怎么被控制住？"
    elif scene["id"] == "c04":
        scene["location"] = "一排亮灭表示数"
        scene["purpose"] = "用一排状态表示颜色数值"
        scene["question"] = "一排亮灭为什么能表示颜色？"
    elif scene["id"] == "c06":
        scene["purpose"] = "用2的灯和1的灯看懂一加一"
    elif scene["id"] == "c08":
        scene["location"] = "下次看怎么做出来"
plan["version"] = "v8.0-plain-language"
plan["visual_rules"] = "27镜浅显版：电好不好走→一排亮灭表示数→不同接法得到不同结果。26镜新Seedance实景与空间特效，v7_36本地连续回程。删除静电、复杂接点、重复验证、路线回扣和六纳米原子层支线；禁止整屏PPT、流程卡和术语堆叠。数字只保留180、0/1和1+1等必要示例，后期短标签也使用日常语言。"
plan["new_seedance_shots"] = 26
plan["existing_native_shots"] = []
plan["line_count"] = 49
plan["estimated_seconds"] = 360
write(SB / "plan_v7.json", plan)

manifest_path = SB / "video_prompts/v7/manifest.json"
manifest = read(manifest_path)
manifest["version"] = "v8.0-plain-language"
manifest["shots"] = [shot for shot in manifest["shots"] if shot["shot"] not in REMOVED]
write(manifest_path, manifest)

overlay_path = SB / "overlay_plan_v7.json"
overlay = read(overlay_path)
overlay["version"] = "v8.0-plain-language"
overlay["overlays"] = [item for item in overlay["overlays"] if not set(item["line_ids"]) & REMOVED_LINES]
text_map = {
    "l26": "材料一直在，只是电又难走了",
    "l30": "好走＝1　难走＝0（我们定的记号）",
    "l34": "绿色数值180｜一排亮灭就能表示",
    "l43": "桌面模型只演示接法，不是芯片内部实物",
    "l47": "这盏＝2　那盏＝1；合起来读结果",
    "l50": "2的灯亮，1的灯灭：2＋0＝2",
    "l52": "两个选择不一样，1的灯才亮",
    "l55": "两个都选1：1的灯灭，2的灯亮，结果是2",
    "l59": "数值一步步变，暗部跟着变亮｜真实夜景处理更复杂"
}
for item in overlay["overlays"]:
    if item["line_ids"][0] in text_map:
        item["text"] = text_map[item["line_ids"][0]]
write(overlay_path, overlay)

science_path = SB / "science_overlays.json"
science = read(science_path)
science["version"] = "v8.0-plain-language"
science["script_sha256"] = hashlib.sha256((TOPIC / "script.md").read_bytes()).hexdigest()
science["required_overlays"] = [item for item in science["required_overlays"] if not set(item["line_ids"]) & REMOVED_LINES]
for item in science["required_overlays"]:
    line_id = item["line_ids"][0]
    if line_id in text_map:
        item["zh"] = text_map[line_id]
science["shot_requirements"] = {key: value for key, value in science["shot_requirements"].items() if key not in REMOVED}
write(science_path, science)

script = (TOPIC / "script.md").read_text(encoding="utf-8")
ids = re.findall(r"^- (l\d+):", script, re.M)
planned_ids = [line for scene in plan["scenes"] for shot in scene["shots"] for line in shot["lines"]]
assert len(plan["scenes"]) == 8 and sum(len(scene["shots"]) for scene in plan["scenes"]) == 27
assert len(ids) == len(planned_ids) == 49 and ids == planned_ids
assert len(manifest["shots"]) == 26
assert all(set(item["line_ids"]).issubset(ids) for item in science["required_overlays"])
print({"scenes": 8, "shots": 27, "lines": 49, "new_seedance": 26, "removed_shots": sorted(REMOVED)})
