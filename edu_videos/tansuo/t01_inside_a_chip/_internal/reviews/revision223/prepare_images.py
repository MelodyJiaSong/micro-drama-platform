import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
SB = TOPIC / "storyboard"
OUT = SB / "image_prompts/v7"
FRAMES = SB / "frames"
OUT.mkdir(parents=True, exist_ok=True)
FRAMES.mkdir(parents=True, exist_ok=True)
plan = json.loads((SB / "plan_v7.json").read_text(encoding="utf-8"))
science = json.loads((SB / "science_overlays.json").read_text(encoding="utf-8"))
cast = [
    "edu_videos/tansuo/_shared/cast/lin/turnaround.png",
    "edu_videos/tansuo/_shared/cast/kai/turnaround.png",
]
continuity = {
    "v7_02": ["v7_01"], "v7_07": ["v7_06"], "v7_08": ["v7_06"], "v7_09": ["v7_10b"],
    "v7_10": ["v7_10b"], "v7_11": ["v7_10b"], "v7_12": ["v7_10b"],
    "v7_13": ["v7_10b"], "v7_14": ["v7_10b"], "v7_15": ["v7_10b"], "v7_16": ["v7_10b"],
    "v7_17": ["v7_10b"], "v7_18": ["v7_10b", "v7_01"], "v7_19": ["v7_20"],
    "v7_21": ["v7_20"], "v7_22": ["v7_20"], "v7_23": ["v7_20"], "v7_24": ["v7_20"],
    "v7_26": ["v7_25"], "v7_27": ["v7_25"], "v7_28": ["v7_25"],
    "v7_29": ["v7_25"], "v7_30": ["v7_25"], "v7_31": ["v7_01", "v7_25"],
    "v7_32": ["v7_01", "v7_25"], "v7_33": ["v7_01"], "v7_35": ["v7_10b"], "v7_36": ["v7_01"],
}
anchors = {"v7_01", "v7_06", "v7_10b", "v7_20", "v7_25"}
common = """生成一张电影写实风格的教学探索片故事板静帧，横幅16:9，单一完整画面，不要拼图或分镜格子。两位角色都是虚构人物，不像任何真实个人。第1张参考图是林的四视图：保持同一张东亚女性脸、低发髻、灰色外套、琥珀色袖口条和左腕探索表；第2张参考图是凯的四视图：保持同一张中欧混血成年男性脸、深棕卷发、深蓝连帽衫、卡其裤与斜挎包。若附带更多参考图，只用于延续同一场景、手机、晶体管或机械装置的结构、材质、机位与人物比例，不要复制参考图的文字或灰底四视图构图。真实材质、电影感布光、自然人物表演、清晰空间层次，冷白蓝光迹只表示电信号，暖琥珀小光点只表示电子位置。画面下方与右侧保留少量后期字幕和短标签安全区。不要生成任何文字、字母、数字、标志、水印、UI卡片、PPT边框、流程图或全息文字；G/S/D、0/1、算式和科学说明全部后期再加。不要塑料皮肤、卡通、人物变脸、额外人物、肢体异常、机械门式晶体管或电子穿过绝缘层。"""
entries = []
for scene in plan["scenes"]:
    for shot in scene["shots"]:
        shot_id = shot["id"]
        target = FRAMES / f"{shot_id}.png"
        entry = {"shot": shot_id, "scene": scene["id"], "title": shot["title"],
                 "output": target.relative_to(ROOT).as_posix(), "route": shot["route"]}
        if shot_id == "v7_34":
            source = SB / "keyframes/v6_25_native189_v3.png"
            if not target.exists():
                shutil.copy2(source, target)
            entry.update({"status": "reused_approved", "source": source.relative_to(ROOT).as_posix(),
                          "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                          "review": "reviews/native189/local_validation/result.json"})
            entries.append(entry)
            continue
        requirement = science.get("shot_requirements", {}).get(shot_id, "动作服务当前解释，不让特效替代真实结构关系。")
        prompt = "\n\n".join([
            common,
            f"场景：{scene['location']}。尺度：{scene['scale']}。镜头：{shot['title']}。",
            f"画面动作：{shot['action']}",
            f"静帧构图与机位：{shot['camera']}。选择最能一眼看清当前动作和结构关系的一瞬间，不表现成分屏对比。",
            f"科学与连续性约束：{requirement}",
            "这是当前对应对白发生时的故事板画面，只画人物动作和空间事件，不把台词、说明或字幕写进图片。",
        ])
        prompt_path = OUT / f"{shot_id}.txt"
        prompt_path.write_text(prompt, encoding="utf-8")
        entry.update({"status": "pending", "prompt": prompt_path.relative_to(ROOT).as_posix(),
                      "reference_images": cast, "continuity_anchors": continuity.get(shot_id, []),
                      "anchor_generation": shot_id in anchors})
        entries.append(entry)
assert len(entries) == 34
assert sum(e["status"] == "pending" for e in entries) == 33
assert sum(e.get("anchor_generation", False) for e in entries) == 5
manifest = {"version": "v7.2-storyboard-images", "authorization": "用户明确要求“把图片生成后给我预览”",
            "engine": "codex_image_only", "new_images": 33, "reused_approved": 1,
            "anchors": sorted(anchors), "entries": entries}
(OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"images": 34, "new": 33, "reused": 1, "anchors": sorted(anchors),
                  "manifest": str(OUT / "manifest.json")}, ensure_ascii=False, indent=2))
