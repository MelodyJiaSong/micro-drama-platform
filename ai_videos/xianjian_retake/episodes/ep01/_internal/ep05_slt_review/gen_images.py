import hashlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))

from tools import image_fetch as el  # noqa: E402
from tools.image_engine import SCENE_MODEL  # noqa: E402
from tools.service_request import RequestLog  # noqa: E402

EP = ROOT / "ai_videos/xianjian_retake/episodes/ep01"
WORK = EP / "_internal/ep05_slt_review"
OUT = EP / "previews/ep05_shilipo_temple_v1/_internal/frames"
PROMPTS_DIR = OUT.parent / "prompts"
TMP_REF = ROOT / "temp" / "ep05_slt_el_refs"

ENV = "ai_videos/xianjian_retake/2_世界观人设/background/_internal/hill_temple"
C1_P = "ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/recast_X48/eye_review/X48B.png"
C1_V = "ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/_internal/recast_X48/B_selected/X48B_views.png"
C6_V = "ai_videos/xianjian_retake/2_世界观人设/characters/c6_醉道士/_internal/J43_selected/J43_views.png"
C36_V = "ai_videos/xianjian_retake/2_世界观人设/characters/c36_白苗使者/views/c36_白苗使者_views.png"
P_WOOD = "ai_videos/xianjian_retake/2_世界观人设/props/p2_木头剑/p2_木头剑.png"
P_IRON = "ai_videos/xianjian_retake/2_世界观人设/props/p14_铁剑/p14_铁剑.png"
P_GOURD = "ai_videos/xianjian_retake/2_世界观人设/props/p7_酒葫芦/p7_酒葫芦.png"
P_HERB = "ai_videos/xianjian_retake/2_世界观人设/props/p9_止血草/p9_止血草.png"

STYLE = (
    "实景真人电影剧照，16:9横幅，自然胶片颗粒与真实镜头景深，皮肤纹理、麻布、旧木和山石有真实重量与细节。"
    "人物参考图只取长相、发型、服装配色与配件，不照搬参考图姿势或棚拍背景；环境参考图取建筑形制、固定物位置与地貌材质，"
    "按本镜指定机位和景别重新构图。不要字幕、文字、水印、画框分格、卡通或三维渲染感。"
)
XY_DESC = (
    "少年李逍遥：十七八岁俊朗少年，黑发高马尾系米白色长发带，穿米麻色短袖毛边外罩、内搭米白长袖交领衣，"
    "腰缠宽黑腰带带垂布条，深色长裤配黑绑腿、黑布鞋与黑护腕。"
)
Tao_DESC = (
    "中年道士醉道士（酒剑仙）：灰青色旧交领长袍配白色内领、褐布腰带，发髻缠灰布带，山羊胡配八字胡且须梢带细辫，"
    "左腰红绳斜挂深褐色双肚酒葫芦，身姿有中年侠客的松弛与风骨。"
)
MIAO_DESC = (
    "年轻白苗女子使者：头戴红色包头巾，两条黑长麻花辫垂在肩前，戴银质长坠耳环，穿黑底银纹短比甲、白色长袖内衫、"
    "白色长裙配裙摆织锦边、宝蓝色宽腰带、黑布绑腿与绣花布鞋。"
)

SHOTS = [
    {
        "key": "ep05_s1_st1", "env": "hill", "title": "赴约",
        "body": (
            f"参考图1是月夜十里坡山径实景（左侧大树、右侧岩壁与上行土石路）。{XY_DESC}"
            "本镜为中全景低机位侧面跟拍视角：三更时分逍遥独自一人沿十里坡山道快步上山赴约，步子轻快带着一点赶约的兴奋，"
            "人物位于画面中部偏左约占画面高度二分之一，月光从树隙洒下在他肩头与发带上勾出冷银边，地面拉出长影，四周寂静只闻虫鸣。"
        ),
        "refs": [f"{ENV}/hill/front01.png", C1_P],
    },
    {
        "key": "ep05_s1_st2", "env": "hill", "title": "月下露珠",
        "body": (
            "参考图1是十里坡草坡岩石地貌。本镜为贴近地面的植物微距特写，画面中无人：前景几片带细锯齿的野草叶片上挂满饱满晶莹的露珠，"
            "在清冷月光下折射出银蓝微光，一只黄黑相间条纹的大野蜂停在草叶边缘收拢翅膀，背景虚化成深蓝夜色与远处银色月光光斑，浅景深极浅，质感细腻真实。"
        ),
        "refs": [f"{ENV}/hill/side02.png"],
    },
    {
        "key": "ep05_s1_st3", "env": "hill", "title": "背后的嗡鸣",
        "body": (
            f"参考图1是十里坡山径回望视角的岩石与大树，参考图2是李逍遥半身形象。{XY_DESC}"
            "本镜为胸像近景（约57毫米镜头）：逍遥走在山道上忽然听见背后嗡嗡声，猛地侧头回看向肩后，眉头微蹙、眼睛警觉地睁大，"
            "嘴微抿；冷蓝月光从侧后方照亮他的侧脸轮廓与白发带，背景是虚化的月夜山石和树根，视线方向留出空间。"
        ),
        "refs": [f"{ENV}/hill/reverse01.png", C1_P],
    },
    {
        "key": "ep05_s2_st1", "env": "hill", "title": "拦路",
        "body": (
            "参考图1是月夜十里坡山径老树与岩石弯道。本镜为低机位中全景威胁交代镜头，画面中暂时无人：山道正上方三四只体型肥大的巨型野蜂"
            "（有猫一般大的身躯，黑黄绒毛腹部、巨大复眼、高速振翅带运动虚影的透明薄翅）在路中央低空盘旋拦路，翅膀扇动卷起地面落叶与草屑，"
            "月光照在蜂腹绒毛和翅膜上，画面紧张有压迫感，写实生物特效质感，不卡通。"
        ),
        "refs": [f"{ENV}/hill/front01.png"],
    },
    {
        "key": "ep05_s2_st2", "env": "hill", "title": "举剑",
        "body": (
            f"参考图1是十里坡山径岩石树影，参考图2是李逍遥形象，参考图3是他手中的木头剑道具。{XY_DESC}"
            "本镜为中景（腰以上至大腿）：逍遥双手紧握参考图3那把粗朴的木柄木剑横举在身前格挡防备，剑身朝画面右前方，"
            "膝盖微屈重心下沉，下颌紧绷，眼神又惊又倔地盯着画右逼近的蜂群方向（画面中只拍少年与木剑，不直接拍出蜜蜂主体以免杂乱），"
            "月光从侧面照亮木剑木纹与他的紧绷侧脸。"
        ),
        "refs": [f"{ENV}/hill/reverse01.png", C1_P, P_WOOD],
    },
    {
        "key": "ep05_s2_st3", "env": "hill", "title": "留下蜂巢",
        "body": (
            "参考图1是十里坡带露水的草坡泥土。本镜为地面静物近景，画面无人：一只被打落的浅黄褐色层叠土蜂巢掉落在湿漉漉的草地泥土上，"
            "巢体有自然六角巢孔，几片碎巢脾和枯叶散落在旁，晨露微光沾在草尖，夜色将尽仍偏冷蓝灰调，焦点锐利落在蜂巢上，"
            "叙事感安静，像一场小风波刚结束。"
        ),
        "refs": [f"{ENV}/hill/side02.png"],
    },
    {
        "key": "ep05_s3_st1", "env": "hill", "title": "龙涎草",
        "body": (
            f"参考图1是十里坡草坡岩石环境，参考图2是李逍遥形象，参考图3是山野草药叶形参考。{XY_DESC}"
            "本镜为低机位中近景：黎明前天色由深蓝转向青灰微亮，逍遥蹲在山路边的草坡旁，一只手轻轻拨开带露的草叶，"
            "低头专注查看一丛新鲜药草（叶片修长碧绿、顶部带细小红褐花穗，形态参考图3，仍长在土里），指尖停在叶尖旁，神情认真好奇，"
            "草叶上的水珠在微光中发亮。"
        ),
        "refs": [f"{ENV}/hill/side02.png", C1_P, P_HERB],
    },
    {
        "key": "ep05_s4_st1", "env": "hill", "title": "止血草",
        "body": (
            f"参考图1是十里坡上行岩壁山道，参考图2是李逍遥形象，参考图3是药草形态。{XY_DESC}"
            "本镜为陡坡斜侧中远景：蜿蜒山道向右上方爬升，近景坡坎石缝间长着一丛青翠带露的药草（参考图3形态）清晰入画；"
            "逍遥正沿陡坡往上走，路过药草时侧头看了一眼，一手扶着身旁岩石借力上坡，天边已泛起清晨第一抹鱼肚白与淡粉霞光，山间薄雾流动，比前一场夜色明显变亮。"
        ),
        "refs": [f"{ENV}/hill/front01.png", C1_P, P_HERB],
    },
    {
        "key": "ep05_s5_st1", "env": "temple", "title": "庙檐",
        "body": (
            "参考图1是十里坡山神庙外坪全貌。本镜为远景略仰拍的空镜画面，完全无人：破晓时分天幕青白，云海在山腰翻涌，"
            "坡顶山神庙破旧的小青瓦屋檐和一段斑驳木板山墙从晨雾中斜露出一角，瓦面苔痕、屋脊轮廓清晰，前景虚化的草叶挂着露珠，"
            "第一缕极淡的金色晨光刚碰到庙檐边缘，氛围清冷幽静，有仙侠出世感。"
        ),
        "refs": [f"{ENV}/temple/wide01.png"],
    },
    # ep05_s6_st1 已用 pilot 出好，不重复生成
    {
        "key": "ep05_s6_st2", "env": "temple", "title": "空手赴约",
        "body": (
            f"参考图1是山神庙前木门与晨光环境，参考图2是李逍遥形象。{XY_DESC}"
            "本镜为庙门前中近景正反打视角：逍遥两手空空没带酒，略显尴尬又笑嘻嘻地双手抱拳向画右行作揖礼赔不是，眉眼弯起带少年人的讨好与机灵；"
            "画面最右侧前景虚化带过一小角灰青色道袍袖口和褐色酒葫芦（表示对面站着的道士），主体清晰落在逍遥赔礼的表情和动作上，晨光柔和斜照。"
        ),
        "refs": [f"{ENV}/temple/front01.png", C1_P],
    },
    {
        "key": "ep05_s6_st3", "env": "temple", "title": "酒里掺水",
        "body": (
            f"参考图1是山神庙旧木板墙与侧光，参考图2是醉道士三视图，参考图3是酒葫芦道具。{Tao_DESC}"
            "本镜为醉道士单人近景：他举起参考图3形制相同的深褐色双肚酒葫芦凑到鼻尖闻了闻，眉头一挑，眼睛眯成一条缝，露出嫌弃又忍俊不禁的坏笑，"
            "长须和八字胡随表情微翘，晨光从侧面照亮葫芦包浆与他的面部皱纹，背景是虚化的旧木板庙墙，不要拼版。"
        ),
        "refs": [f"{ENV}/temple/side01.png", C6_V, P_GOURD],
    },
    {
        "key": "ep05_s6_st4", "env": "temple", "title": "一杯还一招",
        "body": (
            f"参考图1是山神庙外坪晨光与门洞，参考图2是醉道士三视图。{Tao_DESC}"
            "本镜为中近景单人：醉道士笑意收敛，神情变得认真庄重，酒葫芦已挂回左腰，双脚稳稳站定肩背挺直，单手在胸前自然收势，"
            "目光炯炯看向画左下方的少年，像准备认真传授一式剑招；晨风拂动灰青长袍下摆与发丝，身后破庙门洞和初亮天色形成纵深。"
        ),
        "refs": [f"{ENV}/temple/front01.png", C6_V],
    },
    {
        "key": "ep05_s6_st5", "env": "temple", "title": "剑起",
        "body": (
            f"参考图1是山神庙屋顶与晨光天空环境，参考图2是古剑形制，参考图3是醉道士三视图。{Tao_DESC}"
            "本镜为强烈低角度仰拍：破庙飞檐上方淡金色晨光的天空中，一柄参考图2形制相同的古剑（双刃直刃铁剑、黄铜剑格、棕色缠绳剑柄、不要剑鞘）"
            "凌空悬停微微震颤，剑刃反射清冷寒光；画面下缘带入醉道士仰身抬手、两指并拢剑指诀御剑的侧影与扬起宽袖，"
            "人剑上下呼应，气势清俊真实，不画西式魔法阵、不加紫色彩带或夸张光污染。"
        ),
        "refs": [f"{ENV}/temple/front01.png", P_IRON, C6_V],
    },
    {
        "key": "ep05_s6_st6", "env": "temple", "title": "看呆了",
        "body": (
            f"参考图1是山神庙外坪背景，参考图2是李逍遥半身形象。{XY_DESC}"
            "本镜为面部大特写：逍遥仰着头看傻了眼，双眼睁得圆圆的，瞳孔里映着一点明亮剑光高光，嘴唇微张说不出话，"
            "额头碎发和白发改带垂在耳侧，晨光与上方剑刃反光一起柔亮地照在他惊叹的脸上，背景虚化成温暖的庙门木色与金色散景。"
        ),
        "refs": [f"{ENV}/temple/front01.png", C1_P],
    },
    {
        "key": "ep05_s6_st7", "env": "temple", "title": "拜师",
        "body": (
            f"参考图1是山神庙外坪晨光环境，参考图2是李逍遥形象，参考图3是醉道士三视图。{XY_DESC}{Tao_DESC}"
            "本镜为双人中景侧拍：庙前草地上，画左侧逍遥面向右方双手抱拳高举眉前、深深躬身下拜行拜师礼，脊背弯出诚恳弧度，动作认真急切；"
            "画右侧醉道士侧身站着，双手背在身后，微微低头看着眼前行礼的少年，嘴角带一丝若有似无的浅笑；两人间距约一米半，晨光穿过松枝洒在二人之间，庙门与石井在远景虚化。"
        ),
        "refs": [f"{ENV}/temple/front01.png", C1_P, C6_V],
    },
    {
        "key": "ep05_s7_st1", "env": "temple", "title": "不收徒",
        "body": (
            f"参考图1是山神庙外坪山崖全景，参考图2是李逍遥形象，参考图3是醉道士三视图。{XY_DESC}{Tao_DESC}"
            "本镜为中全景双人全身：醉道士洒脱地转身向坡下方向摆手告辞，灰青宽袖甩出一道弧线，左腰酒葫芦随转身荡起，迈步欲走毫不留恋；"
            "几步外的李逍遥身体前倾、一手向前伸出想挽留，脸上写满错愕与着急；清晨金色阳光把两人的长影投在青草地上，庙身在一侧，远山云海在背景。"
        ),
        "refs": [f"{ENV}/temple/wide01.png", C1_P, C6_V],
    },
    {
        "key": "ep05_s7_st2", "env": "temple", "title": "只剩诗声",
        "body": (
            f"参考图1是山神庙外坪崖顶环境，参考图2是李逍遥形象。{XY_DESC}"
            "本镜为大远景留白构图，画面中只出现李逍遥一个人（道士已经御剑离去，绝不再画出醉道士）：晨光洒满山崖草地，空旷的庙前坪地上逍遥独自小小地站在画面一侧，"
            "仰首凝望远方的云海与青空，两手垂在身侧，衣摆与白白发带被山风吹动，表情又失落又神往；破庙屋檐在远处一角，天地辽阔，余音仿佛在山谷回荡。"
        ),
        "refs": [f"{ENV}/temple/wide01.png", C1_P],
    },
    {
        "key": "ep05_s8_st1", "env": "hill", "title": "清早问路",
        "body": (
            f"参考图1是清晨十里坡附近山坡草地小径与松树林地貌（本镜在山坡小径，绝不出现河流、船只或水岸），参考图2是白苗使者三视图。{MIAO_DESC}"
            "本镜为白苗使者胸像偏半身近景：清晨柔和的阳光穿过松树洒在坡下小径旁，她站在土路一侧礼貌地微微欠身，一只手指向山道前方开口向画外少年问路，"
            "神情温婉友善略带赶路风尘，银质耳坠和辫梢细节清晰，背景是晨光中的山坡草径与岩石植被，光线温暖明亮。"
        ),
        "refs": ["ai_videos/xianjian_retake/2_世界观人设/background/_internal/hill_temple/temple/reverse02.png", C36_V],
    },
    {
        "key": "ep05_s8_st2", "env": "hill", "title": "只有一家",
        "body": (
            f"参考图1是清晨山坡小径与远山（本镜在山地坡道，绝不出现河岸或船只），参考图2是李逍遥形象，参考图3是白苗使者三视图。{XY_DESC}{MIAO_DESC}"
            "本镜为清晨山道双人中景侧拍：画左侧李逍遥笑着回身，伸臂用手指向山下远处余杭镇的方向，眉飞色舞地介绍自家客栈，神态热情带点小得意；"
            "画右侧白苗使者顺着他指的方向眺望，认真倾听后微笑回应；背景是清晨阳光照亮层叠青山、松树和蜿蜒山道，光影清新明快，完全不出现水面。"
        ),
        "refs": [
            "ai_videos/xianjian_retake/2_世界观人设/background/_internal/hill_temple/temple/reverse02.png",
            C1_P,
            C36_V,
        ],
    },
]


def up_copy(p: Path, key: str, idx: int) -> Path:
    TMP_REF.mkdir(parents=True, exist_ok=True)
    out = TMP_REF / f"{key}_{idx}.jpg"
    if not out.is_file():
        im = Image.open(p).convert("RGB")
        im.thumbnail((1600, 1600))
        im.save(out, "JPEG", quality=90)
    return out


def gen_one(shot: dict) -> dict:
    key = shot["key"]
    target = OUT / f"{key}.png"
    if target.is_file():
        return {"key": key, "status": "exists", "path": str(target.relative_to(ROOT)).replace("\\", "/")}
    prompt = (
        f"实景真人电影《仙剑奇侠传》十里坡与山神庙段落，本镜镜头名为「{shot['title']}」。\n"
        + shot["body"] + "\n" + STYLE
    )
    src_refs = [ROOT / r for r in shot["refs"]]
    for r in src_refs:
        if not r.is_file():
            raise FileNotFoundError(str(r))
    upload_refs = [up_copy(p, key, i) for i, p in enumerate(src_refs)]
    prompt_path = PROMPTS_DIR / f"{key}.txt"
    prompt_path.parent.mkdir(parents=True, exist_ok=True)
    prompt_path.write_text(prompt, encoding="utf-8")
    req = {
        "provider_service": "media_generation_service",
        "engine": "elevenlabs",
        "model": SCENE_MODEL,
        "quality": "high",
        "resolution": "2K",
        "aspect": "16:9",
        "prompt": prompt,
        "refs": [
            {
                "order": i + 1,
                "source": str(src.relative_to(ROOT)).replace("\\", "/"),
                "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
                "upload_copy": str(u.relative_to(ROOT)).replace("\\", "/"),
                "upload_sha256": hashlib.sha256(u.read_bytes()).hexdigest(),
            }
            for i, (src, u) in enumerate(zip(src_refs, upload_refs))
        ],
        "target": str(target.relative_to(ROOT)).replace("\\", "/"),
        "approval_note": "用户明确允许因 Codex quota 不足在 EP05 十里坡/山神庙预览出图中使用 ElevenLabs，不用担心 cost（follow-up 133）",
    }
    log = RequestLog(target)
    t0 = time.time()

    def call():
        k = el.api_key()
        gid = el.create(
            k, prompt, model=SCENE_MODEL, quality="high", aspect="16:9", resolution="2K",
            refs=[el.inline(u) for u in upload_refs], target=target,
        )
        el.wait_download(k, gid, target)
        return {"generation_id": str(gid)}

    try:
        res = log.invoke("elevenlabs", "image_gen", req, call)
        with Image.open(target) as im:
            w, h = im.size
        out = {
            **shot, "status": "ok", "generation_id": res["generation_id"],
            "path": str(target.relative_to(ROOT)).replace("\\", "/"),
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "width": w, "height": h, "prompt_path": str(prompt_path.relative_to(ROOT)).replace("\\", "/"),
            "prompt": prompt, "elapsed_s": round(time.time() - t0, 1),
        }
    except Exception as e:
        out = {**shot, "status": "error", "error": f"{type(e).__name__}: {str(e)[:800]}", "elapsed_s": round(time.time() - t0, 1)}
    (WORK / f"{key}.result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{key} {out['status']} {out.get('elapsed_s')}s", flush=True)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    todo = [s for s in SHOTS if not (OUT / f"{s['key']}.png").is_file()]
    print(f"todo={len(todo)}", flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(gen_one, s): s["key"] for s in todo}
        for f in as_completed(futs):
            results.append(f.result())
    manifest = [json.loads(p.read_text(encoding="utf-8-sig")) for p in sorted(WORK.glob("ep05_s*.result.json"))]
    (WORK / "image_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("done", sum(1 for m in manifest if m.get("status") in ("ok", "exists")), "/", len(manifest), flush=True)


if __name__ == "__main__":
    main()
