import hashlib
import json
import re
from pathlib import Path

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[3]
PLAN = json.loads((SB / "plan_v7.json").read_text(encoding="utf-8-sig"))
SCIENCE = json.loads((SB / "science_overlays.json").read_text(encoding="utf-8-sig"))
IMAGE_MANIFEST = SB / "image_prompts/v7/manifest_layers250.json"
PREVIOUS_IMAGES = json.loads(IMAGE_MANIFEST.read_text(encoding="utf-8-sig"))["entries"] if IMAGE_MANIFEST.is_file() else []
TIMELINE_PATH = TOPIC / "production_timeline.review254.json"
TIMELINE = json.loads(TIMELINE_PATH.read_text(encoding="utf-8-sig")) if TIMELINE_PATH.is_file() else {}
TIMED_SHOTS = {shot["id"]: shot for shot in TIMELINE.get("shots", [])}
NEW_IMAGES = {
    "v7_07", "v7_10", "v7_10b", "v7_11", "v7_14", "v7_15", "v7_16",
    "v7_17", "v7_18", "v7_19", "v7_20", "v7_21", "v7_22", "v7_23",
    "v7_24", "v7_25", "v7_26", "v7_27", "v7_30", "v7_31", "v7_32",
    "v7_09", "v7_35",
}
MAP_REFERENCE_SHOTS = {"v7_19", "v7_20", "v7_24", "v7_26", "v7_27", "v7_30"}
RECAP_REFERENCE_SHOTS = {"v7_32"}
PROMPT_ADDITIONS = {
    "v7_09": "只画一个外形简洁的固态器件和一条柔和电流路径，背景仍以多层互连为视觉重心。不要电子点阵、电子群、控制端竖线、S/D标注或复杂机理剖面。",
    "v7_14": "画面中央必须是清楚的X形空间交叉：一条金属线从左上延伸到右下，另一条从左下延伸到右上，两条路径方向明显相反，不能画成平行或同向波浪线。上方线完整连续地跨过去，下方线从它背后下方穿过；两条线处在不同高度，中央隔着占画面高度约四分之一的透明绝缘块与可见空隙。绝不能四端相接、共同节点、焊点、亮斑连接或金属相碰。右侧另一个独立位置才有上下连接柱。侧向三分之四视角，全屏能同时看清X形路径、上下高度差和透明绝缘间隙，不要文字图。",
    "v7_17": "同一机位、同一器件阵列、同一组线路的连续变形中间态：一部分线仍挤在底平面且几乎无空白，另一部分相同路径已向上提起成多层。每条线的路径和颜色能一一对应，绝不是两个不同模型或左右对比卡。",
    "v7_19": "严格保持参考主芯片平面地图的区域坐标、轮廓和纹理，不得抬升街区或造出新城市。只画一个连续全画幅场景，禁止三联画、分屏、上下横幅或拼图。镜头后段连续拉远到手机主板空间，主芯片是其中一片边界完整的芯片，周围有若干大小不同、独立封装的芯片，真实板级连线连接彼此；不能把周边芯片画成主芯片内部区域，不用文字标签或说明卡。",
    "v7_20": "在参考地图的通用计算区内，用不同形状的实际动作和可见分岔路径表现不同步骤与选择，不要一排相似发光方块，不要代码或文字。",
    "v7_22": "只出现一幅夜景照片，不能双屏。照片在同一处理空间中经历一次光扫，局部仍暗、局部已经清楚，但画面内容和构图完全连续，像同一照片正在被处理，不是前后对比卡。",
    "v7_24": "同屏分清两个空间边界：参考地图所代表的主芯片内部有近处临时记忆区，主芯片封装外另有一颗独立内存芯片。当前数据先在主芯片内近处取用，另一路径跨过芯片边界到片外内存；不能把片外内存画成主芯片内部另一个区，也不能把内存画成长期相册。",
    "v7_25": "同一个连续三维App世界：一条探索路径穿过地图选路、相机光圈与明暗调节、游戏角色动作等真实空间物体，并在可见分岔处选择下一步，随后路径进入主芯片不同区域。不要使用悬浮手机界面卡、照片处理流程、箭头流程链、并排卡片、代码墙或PPT构图；不要预演下一镜拍照链路。人物在路径边缘观察，主体是动作与选择，不是界面。",
    "v7_26": "严格保持参考主芯片地图的图像处理、通用计算和临时记忆位置。镜头模组中的独立感光芯片接收光并送出电信号光迹，数据进入主芯片处理，再分别通向无框显示屏和独立存储芯片；感光、主芯片、存储三者边界清楚，不把全部过程画在主芯片里。凯只在左上拿一部手机；右下不要第三只手、第二部手机或另一块实体手机。",
    "v7_27": "严格保持参考主芯片地图，明确通用计算、图形、临时记忆三区及不同路径，另有一颗位于主芯片封装外的独立内存芯片参与数据往返。全画面只允许一幅连续游戏场景，不要第二幅游戏画面、悬浮游戏卡、透明屏幕组、三联画或分屏；不要另一套布局或把片外内存画进主芯片。",
    "v7_30": "参考地图必须置于整体结构顶部且各区域位置纹理不变，下方保持底部器件和十几层互连，形成同一芯片的完整回顾。",
    "v7_31": "同一主芯片地图上至少三个相邻区域分别出现节奏明显不同的局部小光波：一个区域快而密，一个区域较慢，一个区域只有间歇脉冲；各组光波只覆盖自己的区域，波长、间距和相位不同。严禁一道统一方波、同一节拍横贯多个区域或全屏整齐闪烁。人物在边缘看手机，不遮挡各区域独立节拍。",
    "v7_32": "采用与v7_30相同的侧倾整体视角，保留同一主芯片地图的全部区域、位置与纹理，同时展示底部器件、十几层连线和已建立的拍照／游戏程序动作路径；镜头拉远后还能看到主芯片旁边的独立内存、存储、供电和连接用途芯片及板级连线。主芯片与周边芯片边界清楚，不能退化为纯俯视分区图、减少区域或把整部手机能力画成一颗芯片独立完成。",
    "v7_35": "以v7_16完整多层堆栈为结构参考，完成态必须有明显十几层量级的对准互连、底部器件和层间绝缘，不能只画三层，不能随机粒子聚成芯片。",
}
CHARACTERS = (
    "林：成年华人女性探索向导，低发髻，不戴眼镜，左腕圆形探索表，琥珀色袖口条；"
    "凯：成年中欧混血男性，深棕卷发、榛色眼睛、高瘦。两人都是虚构写实真人，不像任何真实个人。"
)
STYLE = (
    "16:9电影写实科教场景，抛光金属、灰色硅、透明绝缘材料，柔和主光、轮廓光、轻微体积雾。"
    "冷白蓝光迹只表示信号，剖面切边微亮。结构层次和相对位置必须稳定，禁止装饰性假电路纹。"
    "画面内不要文字、数字、字幕、品牌、水印、代码墙或PPT卡片，所有标签留到后期。"
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text.rstrip() + "\n", encoding="utf-8")
    temporary.replace(path)


def rel(path):
    return path.relative_to(ROOT).as_posix()


rows = re.findall(
    r"^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$",
    (TOPIC / "script.md").read_text(encoding="utf-8-sig"),
    re.M,
)
lines = {key: (speaker, text.strip()) for key, speaker, text in rows}
claims_path = TOPIC / "claims.json"
claims = read_json(claims_path)
for claim in claims["claims"]:
    if len(claim["lines"]) == 1:
        claim["text"] = lines[claim["lines"][0]][1]
claims["script_sha256"] = hashlib.sha256((TOPIC / "script.md").read_bytes()).hexdigest()
claims["script_en_sha256"] = hashlib.sha256((TOPIC / "script.en.md").read_bytes()).hexdigest()
write(claims_path, json.dumps(claims, ensure_ascii=False, indent=2))
SCIENCE["script_sha256"] = claims["script_sha256"]
write(SB / "science_overlays.json", json.dumps(SCIENCE, ensure_ascii=False, indent=2))
shots = [(scene, shot) for scene in PLAN["scenes"] for shot in scene["shots"]]
image_entries = []
video_entries = []
for scene, shot in shots:
    shot_id = shot["id"]
    dialogue = [(key, *lines[key]) for key in shot["lines"]]
    requirement = SCIENCE["shot_requirements"].get(shot_id, "")
    if shot_id in NEW_IMAGES:
        prompt_path = SB / "image_prompts/v7" / f"{shot_id}.txt"
        spoken = "；".join(f"{speaker}说：{text}" for _, speaker, text in dialogue) or "本镜无对白"
        prompt = (
            f"{STYLE}\n{CHARACTERS}\n"
            f"镜头《{shot['title']}》的首帧。场景：{scene['location']}，尺度：{scene['scale']}。\n"
            f"画面动作：{shot['action']}\n构图与镜头：{shot['camera']}。\n"
            f"科学约束：{requirement}\n本轮修订重点：{PROMPT_ADDITIONS.get(shot_id, '无额外修订。')}\n"
            + ("参考图第1张是必须严格保持区域坐标、轮廓、纹理和相对大小的既有平面地图，后续才是人物参考。\n" if shot_id in MAP_REFERENCE_SHOTS else "")
            + ("参考图第1张是必须沿用整体视角、同一地图和多层结构的v7_30，后续才是人物参考。\n" if shot_id in RECAP_REFERENCE_SHOTS else "")
            + ("参考图第1张是必须保持十几层量级的既有完整互连堆栈，后续才是人物参考。\n" if shot_id == "v7_35" else "")
            + f"对应口播（只用于理解，不要把文字画进去）：{spoken}。\n"
            "人物在边缘作比例参照，不遮挡关键结构；画面必须像可连续运镜进入的真实空间，不像信息图。"
        )
        write(prompt_path, prompt)
        image_entries.append({
            "shot": shot_id,
            "scene": scene["id"],
            "title": shot["title"],
            "output": rel(SB / shot["image"]),
            "prompt": rel(prompt_path),
            "prompt_sha256": hashlib.sha256(prompt_path.read_bytes()).hexdigest(),
            "engine": "blender" if shot_id == "v7_14" else "codex_image",
            "status": "generated_local_pending_visual_review" if shot_id == "v7_14" and (SB / shot["image"]).is_file() else "pending_generation",
        })
    if shot["route"] == "new_seedance":
        if shot_id in {"v7_01", "v7_02"}:
            prompt_path = SB / "image_prompts/v7" / f"{shot_id}_intro225.txt"
            video_prompt_path = SB / "video_prompts/v7/zh" / f"{shot_id}_intro225.txt"
        else:
            video_prompt_path = SB / "video_prompts/v7/zh" / f"{shot_id}.txt"
            spoken = "\n".join(f"{speaker}：{text}" for _, speaker, text in dialogue)
            if not spoken:
                spoken = "本镜没有人说话，不生成任何旁白或对白。"
            prompt = (
                f"Seedance中文原生表演镜头《{shot['title']}》，16:9，720p，时长以当前音频时间轴为准。\n"
                f"{CHARACTERS}\n{STYLE}\n"
                f"同一芯片世界中的连续动作：{shot['action']}\n运镜：{shot['camera']}。\n"
                f"科学连续性：{requirement}\n"
                f"必须逐字保留以下中文对白，说话人与口型一致，不增加、不改写、不交换：\n{spoken}\n"
                "保留自然环境声和动作声，不要背景音乐，不要额外旁白。生成画面不出现文字。"
                "禁止用旧台词近景或无关口型覆盖当前配音。"
            )
            write(video_prompt_path, prompt)
        video_entries.append({
            "shot": shot_id,
            "route": "new_seedance",
            "lines": shot["lines"],
            "prompt": rel(video_prompt_path),
            "duration": TIMED_SHOTS.get(shot_id, {}).get("duration", 0) if [row["id"] for row in TIMED_SHOTS.get(shot_id, {}).get("lines", [])] == shot["lines"] else 0,
            "reference_images": [
                rel(SB / shot["image"]),
                "ai_videos/edu_videos/tansuo/_shared/cast/lin/turnaround.png",
                "ai_videos/edu_videos/tansuo/_shared/cast/kai/turnaround.png",
            ],
            "voice_references": {
                speaker: f"ai_videos/edu_videos/tansuo/_shared/cast/{'lin' if speaker == '林' else 'kai'}/voice_zh.wav"
                for speaker in dict.fromkeys(speaker for _, speaker, _ in dialogue)
            },
            "submission_status": "not_submitted_pending_current_audio_listening_and_gate",
            "native_lip_sync_required": True,
            "prompt_revision": "v9_1_main_chip_and_other_chips",
        })

write_json = lambda path, data: write(path, json.dumps(data, ensure_ascii=False, indent=2))
previous_by_shot = {entry["shot"]: entry for entry in PREVIOUS_IMAGES}
for entry in image_entries:
    previous = previous_by_shot.get(entry["shot"], {})
    if previous.get("prompt_sha256") == entry["prompt_sha256"]:
        entry.update({key: value for key, value in previous.items() if key not in entry})
write_json(IMAGE_MANIFEST, {
    "version": "v9.1-main-chip-and-other-chips-images",
    "authorization": "用户follow-up254要求分清主芯片与多芯片协作；图片按现行默认授权经Codex生成，先记请求日志",
    "engine": "mixed_codex_image_and_local_blender",
    "new_images": len(image_entries),
    "request_log": "ai_videos/edu_videos/tansuo/t01_inside_a_chip/_internal/request_log.md",
    "entries": image_entries,
    "scope": "23张当前分层与分区静帧；follow-up254重出v7_19、v7_24、v7_26、v7_27、v7_32五张多芯片协作图，v7_14改用本地Blender确保交叉不接触，其余沿用已审构图并按新台词复核；不代表动态视频或口型通过。",
})
write_json(SB / "video_prompts/v7/manifest.json", {
    "version": "v9.1-main-chip-and-other-chips",
    "new_seedance_video_submitted": False,
    "authorization": "仍须用户听过当前v9.1整集配音并批准，且九项出片清单gate通过后才可提交",
    "shots": video_entries,
    "overlay_plan": "storyboard/overlay_plan_v7.json",
    "audio_timeline": "production_timeline.review254.json",
    "audio_version": "v9.1-main-chip-and-other-chips-review254",
})
print(json.dumps({"new_image_prompts": len(image_entries), "seedance_prompts": len(video_entries)}, ensure_ascii=False))
