from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

TOPIC = Path(__file__).resolve().parents[1]
ROOT = TOPIC.parents[2]

W, H, HERO, FPS = 1920, 1080, 720, 30
MEDIA_W, MEDIA_X, MEDIA_Y, GRAPHIC_H = 1680, 120, 96, 880
WORK = TOPIC / "renders/media"
FONT = ROOT / ".cache/fonts/misans/MiSans-Regular.ttf"
BOLD = ROOT / ".cache/fonts/misans/MiSans-Bold.ttf"
PLAN = """
l01|M03|首次三方同桌|First three-way meeting|AP现场视频 / AP footage · 2026-11-19
l02|M04|三个人能决定世界吗|Can three leaders decide everything?|节目问题 / Our question
l03|M12|中美竞争停了吗|US–China rivalry: over?|卖点一 / Question 1
l04|M10|俄乌更接近停火吗|Russia–Ukraine ceasefire?|卖点二 / Question 2
l05|M08|俄欧会重新来往吗|Russia–Europe: broader contacts?|卖点三 / Question 3
l06|M06|说了 · 写了 · 做了|Said · written · done|我们的判断 / Our take
l07|M07|行动计划：同意制定|Plan to be drafted|中方通稿 / Chinese readout
l08|M03|潜在价值：减少误判|Could reduce misunderstandings|我们的判断 / Our take
l09|M41|||China Briefing
l10|M28|休战并非本次谈成|Truce not negotiated here|China Briefing
l11|M27|科技限制没有取消|Technology restrictions remain|China Briefing
l12|M27|看实际政策与供应链|Watch policies and supply chains|我们的判断 / Our take
l13|M03|三方讨论乌克兰|Ukraine discussed at summit|新华社通稿 / Xinhua
l14|M44|||三方宣言 / Trilateral declaration
l15|M07|公开没写 ≠ 闭门没谈|No public deal ≠ no private talks|事实边界 / Evidence limit
l16|M29|||柏林会议 / Berlin meeting
l17|M29|停火呼吁 ≠ 停火协议|Ceasefire call ≠ agreement|德法英乌联合声明 / Four-leader statement
l18|M10|停火需俄乌同意|Russia and Ukraine must agree|我们的判断 / Our take
l19|M46|停火就恢复正常吗|Does a ceasefire restore normal ties?|节目问题 / Our question
l20|M30|||欧盟理事会 · 11月16日 / EU Council · Nov 16
l21|M31|进口占比，不是消费|Import share, not consumption|欧委会 / European Commission
l22|M42|俄气进口法规与期限|Russian gas import rules|欧委会 / European Commission
l23|M45|||德国政府 / German government
l24|M32|缓和取决于和平条款|Relief depends on peace terms|我们的判断 / Our take
l31|M38|||后续观察点 / Watch item
l32|M39|||后续观察点 / Watch item
l33|M40|||后续观察点 / Watch item
l34|M07|影响要靠行动核验|Follow-through · lasting impact|我们的判断 / Our take
l35|M03|坐一桌 ≠ 站一边　谈了 ≠ 有结果|Same table ≠ same side · Talks ≠ results|一句话带走 / The takeaway
l36|M01|截至2026年11月21日|Facts as of November 21, 2026|检索日期 / Research date
"""


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def execute(args: list[str]) -> None:
    result = subprocess.run(args, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(result.stderr[-4000:])


def plan() -> dict:
    return {r[0]: {"media": [r[1]], "zh": r[2], "en": r[3], "source": r[4]}
            for r in (line.split("|") for line in PLAN.strip().splitlines())}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(BOLD if bold else FONT), size)


def fit_text(text: str, size: int, width: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    while size >= 18:
        value = font(size, bold)
        if value.getlength(text) <= width:
            return value
        size -= 1
    raise ValueError(f"文字过长：{text}")


def centered(draw: ImageDraw.ImageDraw, text: str, y: int, size: int, color: str = "white", bold: bool = True) -> None:
    value = fit_text(text, size, 1700, bold)
    draw.text(((W - value.getlength(text)) / 2, y), text, font=value, fill=color)


def graphic_base(title: str, subtitle: str, lang: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", (W, GRAPHIC_H), "#111820")
    draw = ImageDraw.Draw(image)
    for x in range(0, W, 80):
        draw.line((x, 0, x - 300, GRAPHIC_H), fill="#192630", width=1)
    draw.rounded_rectangle((100, 70, 1820, 800), radius=32, fill="#f4f0e8")
    centered(draw, title, 118, 54, "#15212b")
    centered(draw, subtitle, 192, 27, "#66717a", False)
    return image, draw


def make_graphics() -> None:
    out = TOPIC / "assets/generated"
    out.mkdir(parents=True, exist_ok=True)
    for lang in ("zh", "en"):
        zh = lang == "zh"
        image, draw = graphic_base("世界和平群聊" if zh else "“World Peace” group chat",
                                   "节目梗 · 非真实聊天记录" if zh else "Program device · not a real chat", lang)
        draw.rounded_rectangle((170, 310, 1100, 440), radius=28, fill="#d9e9dc")
        draw.text((215, 338), "建群之后聊什么？" if zh else "Created today", font=font(42, True), fill="#18352a")
        draw.rounded_rectangle((780, 500, 1730, 630), radius=28, fill="#e8dfca")
        draw.text((825, 528), "同桌 ≠ 同心" if zh else "Same table ≠ same side", font=font(44, True), fill="#53431f")
        image.save(out / f"group_chat_{lang}.png")

        for variant, title in (("declaration", "宣言四要点" if zh else "Four-point peace declaration"),
                               ("declaration_trilateral", "三方宣言" if zh else "Four-point peace declaration")):
            image, draw = graphic_base(title, "", lang)
            rows = [("01", "联合国", "UN reform"), ("02", "能源", "Energy"),
                    ("03", "国际刑事法院", "International Criminal Court"),
                    ("04", "核风险", "Nuclear risk")]
            for i, (number, zh_text, en_text) in enumerate(rows):
                y = 280 + i * 118
                draw.rounded_rectangle((165, y, 1755, y + 88), radius=16, fill="#e5e0d5")
                draw.text((195, y + 16), number, font=font(38, True), fill="#ad6e25")
                draw.text((320, y + 19), zh_text if zh else en_text,
                          font=fit_text(zh_text if zh else en_text, 34, 1350, True), fill="#18252f")
            image.save(out / f"{variant}_{lang}.png")

        image, draw = graphic_base("护栏不是和平本身" if zh else "Guardrails ≠ peace",
                                   "节目类比 · 我们的判断" if zh else "Program analogy · our take", lang)
        draw.polygon([(650, 700), (920, 270), (1100, 270), (1390, 700)], fill="#313d46")
        draw.line((960, 640, 1010, 310), fill="#f5eedd", width=12)
        draw.line((1110, 640, 1060, 310), fill="#f5eedd", width=12)
        for x in (620, 1370):
            draw.line((x, 660, x + (120 if x < 1000 else -120), 350), fill="#d98c36", width=26)
        if not zh:
            centered(draw, "Essential, but not the destination", 730, 29, "#15212b")
        image.save(out / f"guardrails_{lang}.png")

        image, draw = graphic_base("两桌别串台" if zh else "Two different tables",
                                   "会议分开，影响相连" if zh else "Separate meetings, connected effects", lang)
        cards = [(150, "APEC", "21个经济体" if zh else "21 economies", "经济合作" if zh else "Economic cooperation", "#dce9e2"),
                 (990, "中俄美" if zh else "China–Russia–US", "三个核大国" if zh else "3 nuclear powers", "风险控制" if zh else "Risk control", "#eee2cf")]
        for x, name, count, topic, color in cards:
            draw.rounded_rectangle((x, 300, x + 780, 670), radius=26, fill=color)
            draw.text((x + 50, 340), name, font=fit_text(name, 46, 680, True), fill="#18252f")
            draw.text((x + 50, 445), count, font=fit_text(count, 34, 680, True), fill="#43515b")
            draw.text((x + 50, 545), topic, font=fit_text(topic, 34, 680, True), fill="#43515b")
        image.save(out / f"two_tables_{lang}.png")

        image, draw = graphic_base("专家观点" if zh else "Expert view",
                                   "欢迎对话，但不能只有合影" if zh else "Talks matter; diplomacy needs more than photo ops", lang)
        draw.rounded_rectangle((220, 310, 1700, 630), radius=26, fill="#e5e0d5")
        draw.text((285, 355), "达里尔·金博尔" if zh else "Daryl Kimball", font=font(48, True), fill="#18252f")
        draw.text((285, 445), "美国军控协会" if zh else "Arms Control Association", font=font(34), fill="#6a5638")
        draw.text((285, 535), "欢迎对话，但外交不能只有表演和合影" if zh else
                  "Diplomacy needs more than performance and photo ops", font=fit_text(
                      "欢迎对话，但外交不能只有表演和合影" if zh else "Diplomacy needs more than performance and photo ops",
                      34, 1320, True), fill="#313d46")
        image.save(out / f"expert_{lang}.png")

        image, draw = graphic_base("国际刑事法院（ICC）" if zh else "International Criminal Court (ICC)",
                                   "国家同意 · 官员豁免 · 管辖权" if zh else "State consent · official immunity · jurisdiction", lang)
        draw.line((960, 320, 960, 650), fill="#9a6a2c", width=18)
        draw.line((740, 410, 1180, 410), fill="#9a6a2c", width=14)
        draw.ellipse((900, 275, 1020, 345), outline="#9a6a2c", width=12)
        for x in (780, 1140):
            draw.line((x - 95, 415, x - 135, 565), fill="#313d46", width=7)
            draw.line((x + 95, 415, x + 135, 565), fill="#313d46", width=7)
            draw.arc((x - 150, 510, x + 150, 690), start=0, end=180, fill="#313d46", width=12)
        draw.line((830, 660, 1090, 660), fill="#9a6a2c", width=18)
        image.save(out / f"icc_neutral_{lang}.png")

        image, draw = graphic_base("中美：谈，也竞争" if zh else "Talks and rivalry", "", lang)
        for x, title, color in ((210, "沟通渠道" if zh else "Dialogue", "#dce9e2"),
                                (1010, "关税与科技" if zh else "Tariffs and tech", "#eee2cf")):
            draw.rounded_rectangle((x, 330, x + 700, 650), radius=28, fill=color)
            value = fit_text(title, 48, 620, True)
            draw.text((x + (700 - value.getlength(title)) / 2, 445), title, font=value, fill="#18252f")
        image.save(out / f"competition_{lang}.png")

        image, draw = graphic_base("休战有到期日" if zh else "The truce expires",
                                   "2027年1月10日" if zh else "January 10, 2027", lang)
        image.save(out / f"truce_deadline_{lang}.png")

        image, draw = graphic_base("新关税减免：未宣布" if zh else "No new tariff relief announced", "", lang)
        image.save(out / f"tariff_relief_{lang}.png")

        image, draw = graphic_base("同一天，两张桌" if zh else "Two tables, one day",
                                   "2026年11月19日" if zh else "November 19, 2026", lang)
        for x, title, subtitle, color in (
                (150, "深圳" if zh else "Shenzhen", "三方会晤" if zh else "Trilateral summit", "#dce9e2"),
                (990, "柏林" if zh else "Berlin", "和平与安全" if zh else "Peace and security", "#eee2cf")):
            draw.rounded_rectangle((x, 310, x + 780, 680), radius=26, fill=color)
            draw.text((x + 50, 360), title, font=font(52, True), fill="#18252f")
            draw.text((x + 50, 500), subtitle, font=fit_text(subtitle, 36, 680, True), fill="#43515b")
        image.save(out / f"peace_tables_{lang}.png")

        image, draw = graphic_base("会晤前三天" if zh else "Three days earlier",
                                   "欧盟追加对俄制裁" if zh else "New EU sanctions on Russia", lang)
        for x, number, label in ((300, "12", "名个人" if zh else "people"),
                                 (1030, "101", "家机构" if zh else "organizations")):
            draw.rounded_rectangle((x, 320, x + 590, 660), radius=28, fill="#eee2cf")
            centered_x = x + 295
            value = font(94, True)
            draw.text((centered_x - value.getlength(number) / 2, 365), number, font=value, fill="#ad6e25")
            label_font = fit_text(label, 38, 500, True)
            draw.text((centered_x - label_font.getlength(label) / 2, 535), label, font=label_font, fill="#18252f")
        image.save(out / f"sanctions_{lang}.png")

        image, draw = graphic_base("欧盟天然气进口：俄气占比" if zh else "Russian gas: EU import share", "", lang)
        for y, label, value, width, color in ((350, "战前" if zh else "Pre-war", "45%", 1120, "#A1A1A6"),
                                               (540, "2025", "12%", 300, "#1D1D1F")):
            draw.text((220, y), label, font=fit_text(label, 34, 380, True), fill="#18252f")
            draw.rounded_rectangle((640, y, 640 + width, y + 82), radius=16, fill=color)
            draw.text((640 + width - 125, y + 12), value, font=font(44, True), fill="white")
        image.save(out / f"russian_gas_{lang}.png")

        image, draw = graphic_base("俄液化天然气进口禁令" if zh else "Russian LNG import ban",
                                   "2027年1月1日" if zh else "January 1, 2027", lang)
        image.save(out / f"lng_deadline_{lang}.png")

        image, draw = graphic_base("停火 ≠ 关系重启" if zh else "Ceasefire ≠ reset",
                                   "安全 · 能源 · 信任" if zh else "Security · energy · trust", lang)
        draw.rounded_rectangle((310, 350, 1610, 620), radius=28, fill="#e5e0d5")
        centered(draw, "制裁可逐步、有条件解除" if zh else "Sanctions relief: gradual and conditional", 440, 48, "#18252f")
        image.save(out / f"europe_reset_{lang}.png")

        image, draw = graphic_base("停火 ≠ 俄欧关系正常" if zh else "Ceasefire ≠ normal Russia–EU ties",
                                   "俄欧关系取决于和平条款" if zh else "Russia–EU ties depend on peace terms", lang)
        image.save(out / f"russia_europe_question_{lang}.png")

        image, draw = graphic_base("停火 ≠ 关系重启" if zh else "Ceasefire ≠ reset",
                                   "制裁 · 能源 · 条件" if zh else "Sanctions · energy · terms", lang)
        image.save(out / f"ceasefire_conditions_{lang}.png")

        image, draw = graphic_base("公开宣言未写" if zh else "Not in public declaration", "", lang)
        gaps = ["乌克兰", "停火安排", "领土与安全保障", "执行时间"] if zh else [
            "Ukraine", "Ceasefire arrangements", "Territory and security guarantees", "Implementation timetable"]
        for i, label in enumerate(gaps):
            y = 260 + i * 118
            draw.rounded_rectangle((300, y, 1620, y + 88), radius=18, fill="#e5e0d5")
            draw.text((360, y + 18), label, font=fit_text(label, 36, 1200, True), fill="#18252f")
        image.save(out / f"declaration_gaps_{lang}.png")

        image, draw = graphic_base("德国：和平安排与制裁解除" if zh else "Germany: peace could ease sanctions",
                                   "逐步 · 有条件 · 无时间表" if zh else "Gradual · conditional · no timetable", lang)
        image.save(out / f"germany_relief_{lang}.png")

        watches = (
            ("china_us", "中美：接下来盯什么" if zh else "US–China: what to watch",
             ["行动计划正文", "贸易休战延续", "关税与出口管制"] if zh else
             ["Action-plan text", "Trade-truce extension", "Tariffs and export controls"]),
            ("ukraine", "俄乌：接下来盯什么" if zh else "Russia–Ukraine: what to watch",
             ["能源停火", "监督安排", "安全保障"] if zh else
             ["Energy ceasefire", "Monitoring", "Security guarantees"]),
            ("europe", "俄欧：接下来盯什么" if zh else "Russia–Europe: what to watch",
             ["制裁调整", "能源法规", "进口数据"] if zh else
             ["Sanctions", "Energy rules", "Import data"]),
        )
        for name, title, rows in watches:
            image, draw = graphic_base(title, "", lang)
            for i, label in enumerate(rows):
                y = 300 + i * 140
                draw.rounded_rectangle((300, y, 1620, y + 100), radius=20, fill="#e5e0d5")
                draw.text((360, y + 24), label, font=fit_text(label, 38, 1200, True), fill="#18252f")
            image.save(out / f"watch_{name}_{lang}.png")

        chapters = read_json(TOPIC / "package.json")["chapters"]
        for cid, labels in chapters.items():
            image, draw = graphic_base(labels[lang], "", lang)
            image.save(out / f"chapter_{cid}_{lang}.png")


def ledger_with_graphics() -> dict:
    doc = read_json(TOPIC / "media_ledger.json")
    for identifier, name in (("M20", "group_chat"), ("M21", "declaration"), ("M22", "guardrails"),
                             ("M23", "declaration_trilateral"), ("M24", "icc_neutral"),
                             ("M25", "two_tables"), ("M26", "expert"), ("M27", "competition"),
                             ("M28", "truce_deadline"), ("M29", "peace_tables"), ("M30", "sanctions"),
                             ("M31", "russian_gas"), ("M32", "europe_reset"),
                             ("M33", "chapter_c1"), ("M34", "chapter_c2"), ("M35", "chapter_c3"),
                             ("M36", "chapter_c4"), ("M37", "chapter_c5"), ("M38", "watch_china_us"),
                             ("M39", "watch_ukraine"), ("M40", "watch_europe"), ("M41", "tariff_relief"),
                             ("M42", "lng_deadline"), ("M43", "ceasefire_conditions"),
                             ("M44", "declaration_gaps"), ("M45", "germany_relief"),
                             ("M46", "russia_europe_question")):
        path = TOPIC / f"assets/generated/{name}_zh.png"
        entry = {"id": identifier, "kind": "image", "desc": name, "url": "local",
                 "owner": "节目本地图形 / Program graphic", "license": "节目自制",
                 "credit": "节目自制 / Program graphic", "local": f"assets/generated/{name}_zh.png",
                 "local_en": f"assets/generated/{name}_en.png", "bytes": path.stat().st_size,
                 "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "downloaded": "2026-11-21", "used": []}
        for index, old in enumerate(doc["items"]):
            if old["id"] == identifier:
                doc["items"][index] = entry
                break
        else:
            doc["items"].append(entry)
    return doc


def media_path(entry: dict, lang: str) -> Path:
    return TOPIC / (entry.get("local_en") if lang == "en" and entry.get("local_en") else entry["local"])


SOURCE_START = {
    "intro": 5.0,
    "l01": 0.0,
    "l03": 8.0,
    "l04": 14.0,
    "l05": 15.0,
    "l06": 5.0,
    "l07": 4.0,
    "l08": 25.0,
    "l13": 0.0,
    "l15": 40.0,
    "l18": 8.0,
    "l34": 40.0,
    "l35": 0.0,
    "l36": 25.0,
}


def source_offset(key: str, entry: dict) -> float:
    return SOURCE_START[key] if entry["kind"] == "video" else 0.0


def media_image(entry: dict, lang: str, key: str) -> Image.Image:
    src = media_path(entry, lang)
    if entry["kind"] == "video":
        out = WORK / "posters" / f"{entry['id']}_{key}_{entry['sha256'][:12]}.jpg"
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.exists():
            execute(["ffmpeg", "-v", "error", "-y", "-ss", str(source_offset(key, entry) + 1), "-i", str(src),
                     "-frames:v", "1", str(out)])
        src = out
    return Image.open(src).convert("RGB")


def source_label(row: dict, lang: str) -> str:
    text = row["source"]
    if lang == "zh":
        return text
    if "/" in text:
        text = text.rsplit("/", 1)[-1].strip()
    replacements = {"新华社通稿": "Xinhua", "新华社": "Xinhua", "中国国务院": "China’s State Council",
                    "三方宣言原文": "Trilateral declaration text", "三方宣言": "Trilateral declaration",
                    "中俄美元首和平宣言": "China–Russia–US peace declaration", "AP资料视频": "AP footage",
                    "AP现场视频": "AP footage", "我们的判断": "Our take", "节目类比": "Program analogy",
                    "节目梗": "Program device", "非真实聊天记录": "not a real chat", "后续观察点": "Watch item",
                    "检索日期": "Research date", "反方观点": "Counterargument", "两份原文对照": "Original texts",
                    "一句话带走": "The takeaway", "本期路线": "Episode guide"}
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text.replace("《深圳展望》", "Shenzhen Outlook")


def layers(key: str, row: dict, lang: str, ledger: dict) -> tuple[Path, Path, list[dict]]:
    out = WORK / lang
    out.mkdir(parents=True, exist_ok=True)
    entry = ledger[row["media"][0]]
    image = media_image(entry, lang, key)
    if entry["kind"] == "video":
        hero = ImageOps.pad(image, (MEDIA_W, HERO), method=Image.Resampling.LANCZOS, color="#111820")
    else:
        hero = ImageOps.fit(image, (MEDIA_W, HERO), method=Image.Resampling.LANCZOS,
                            centering=(.5, .22 if image.height > image.width else .5))
    hero_path = out / f"{key}_hero.jpg"
    hero.save(hero_path, quality=95)
    overlay = Image.new("RGBA", (W, H))
    draw = ImageDraw.Draw(overlay)
    if row[lang]:
        draw.rectangle((120, 842, 125, 884), fill=(214, 145, 52, 255))
        draw.text((146, 838), row[lang], font=fit_text(row[lang], 38, 1620, True), fill="#15212b")
    if entry["kind"] == "video":
        label = "新闻视频 / AP" if lang == "zh" else "News video / AP"
    elif entry["url"] == "local":
        label = "节目图形 · 非真实记录" if lang == "zh" else "Program graphic · not a real record"
    else:
        label = "资料图片" if lang == "zh" else "Archive photo"
    label += " · 热点相迎" if lang == "zh" else " · Meet the Headlines"
    label_font = font(22, True)
    draw.rounded_rectangle((140, 116, 168 + label_font.getlength(label), 158), radius=8, fill=(13, 17, 21, 215))
    draw.text((154, 124), label, font=label_font, fill="white")
    credit = entry.get("credit", entry["owner"])
    credit_font = fit_text(credit, 22, 900)
    width = credit_font.getlength(credit)
    draw.rounded_rectangle((1760 - width, 119, 1780, 156), radius=5, fill=(13, 17, 21, 190))
    draw.text((1768 - width, 124), credit, font=credit_font, fill="white")
    source = source_label(row, lang)
    draw.text((120, 892), source, font=fit_text(source, 22, 1620), fill="#56616b")
    overlay_path = out / f"{key}_overlay.png"
    overlay.save(overlay_path)
    preview = Image.new("RGB", (W, H), "#fbfbfd")
    preview.paste(hero, (MEDIA_X, MEDIA_Y))
    preview.paste(overlay, (0, 0), overlay)
    preview.save(out / f"{key}_preview.jpg", quality=92)
    return hero_path, overlay_path, [{"media": entry["id"], "rect": [MEDIA_X, MEDIA_Y, MEDIA_X + MEDIA_W, MEDIA_Y + HERO]}]


def card_row(sid: str, seg: dict, package: dict) -> dict:
    cid = seg.get("card", "").partition(":")[2]
    if sid == "intro":
        return {"media": ["M01"], "zh": package["title"]["zh"], "en": package["title"]["en"],
                "source": "热点相迎 · 第3期 / Meet the Headlines · E3"}
    return {"media": [{"c1": "M33", "c2": "M34", "c3": "M35", "c4": "M36", "c5": "M37"}[cid]],
            "zh": "", "en": "", "source": "热点相迎 / Meet the Headlines · 2026-11-21"}


def units(lang: str) -> list[dict]:
    timeline = read_json(TOPIC / ("timeline.json" if lang == "zh" else "timeline.en.json"))
    rows = plan()
    package = read_json(TOPIC / "package.json")
    result = []
    for sid, seg in timeline["segments"].items():
        lines = list(seg["lines"])
        if not lines:
            result.append({"key": sid, "scene": sid, "start_frame": round(seg["offset"] * FPS),
                           "frames": round(seg["duration"] * FPS), **card_row(sid, seg, package)})
        else:
            for i, lid in enumerate(lines):
                start = 0 if i == 0 else round(seg["lines"][lid][0] * FPS)
                end = round(seg["lines"][lines[i + 1]][0] * FPS) if i + 1 < len(lines) else round(seg["duration"] * FPS)
                result.append({"key": lid, "scene": sid, "start_frame": round(seg["offset"] * FPS) + start,
                               "local_start": start / FPS, "frames": end - start, **rows[lid]})
    assert sum(x["frames"] for x in result) == round(timeline["total"] * FPS)
    return result


def prepare() -> None:
    make_graphics()
    doc = ledger_with_graphics()
    save(TOPIC / "media_ledger.json", doc)
    ledger = {x["id"]: x for x in doc["items"]}
    for entry in doc["items"]:
        entry["used"] = []
    manifests = {}
    for lang in ("zh", "en"):
        shots = units(lang)
        for row in shots:
            row["source_start"] = source_offset(row["key"], ledger[row["media"][0]])
            _, _, geometry = layers(row["key"], row, lang, ledger)
            row["panels"] = geometry
            row["media_area_ratio"] = MEDIA_W * HERO / (W * H)
        manifests[lang] = shots
    save(TOPIC / "scenes/visual_plan.json", {"version": 2, "width": W, "height": H, "hero_height": HERO,
         "rule": "浅色舞台，全时段图片或视频主画面，时间覆盖率100%；字幕安全区只留SRT", "shots": manifests})
    for lang, shots in manifests.items():
        for row in shots:
            entry = ledger[row["media"][0]]
            entry.setdefault("used", []).append({"lang": lang, "scene": row["scene"], "line": row["key"],
                "start": row["start_frame"] / FPS, "end": (row["start_frame"] + row["frames"]) / FPS,
                "source_start": row["source_start"]})
    save(TOPIC / "media_ledger.json", doc)
    print("Prepared", len(manifests["zh"]), "shots per language; time coverage 100%", flush=True)


def render_unit(row: dict, lang: str, ledger: dict) -> Path:
    out = WORK / lang / f"{row['key']}.mp4"
    hero = WORK / lang / f"{row['key']}_hero.jpg"
    overlay = WORK / lang / f"{row['key']}_overlay.png"
    entry = ledger[row["media"][0]]
    fingerprint = hashlib.sha256(hero.read_bytes() + overlay.read_bytes() +
        json.dumps(row, sort_keys=True).encode() + entry["sha256"].encode() + b"t03-render-2").hexdigest()
    stamp = out.with_suffix(".sha256")
    if out.exists() and stamp.exists() and stamp.read_text() == fingerprint:
        return out
    frames = row["frames"]
    args = ["ffmpeg", "-y", "-v", "error", "-threads", "2", "-filter_complex_threads", "2"]
    if entry["kind"] == "video":
        args += ["-stream_loop", "-1", "-ss", str(row["source_start"]), "-i", str(media_path(entry, lang))]
        motion = (f"scale={MEDIA_W}:{HERO}:force_original_aspect_ratio=decrease,"
                  f"pad={MEDIA_W}:{HERO}:(ow-iw)/2:(oh-ih)/2:color=0x111820,fps={FPS}")
    else:
        args += ["-loop", "1", "-framerate", str(FPS), "-i", str(hero)]
        motion = f"scale=2400:-1,zoompan=z='1+0.035*on/{max(frames - 1, 1)}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={MEDIA_W}x{HERO}:fps={FPS}"
    args += ["-loop", "1", "-framerate", str(FPS), "-i", str(overlay), "-filter_complex",
             f"[0:v]{motion},pad={W}:{H}:{MEDIA_X}:{MEDIA_Y}:color=0xFBFBFD[bg];[bg][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
             "-map", "[v]", "-an", "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "18", "-threads", "2", "-movflags", "+faststart", str(out.with_suffix(".tmp.mp4"))]
    execute(args)
    out.with_suffix(".tmp.mp4").replace(out)
    stamp.write_text(fingerprint)
    print(lang, row["key"], frames, flush=True)
    return out


def render(lang: str) -> None:
    ledger = {x["id"]: x for x in read_json(TOPIC / "media_ledger.json")["items"]}
    shots = read_json(TOPIC / "scenes/visual_plan.json")["shots"][lang]
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda row: render_unit(row, lang, ledger), shots))
    render_dir = TOPIC / "renders" / ("" if lang == "zh" else "en")
    package_dir = TOPIC / "renders/package" / lang
    render_dir.mkdir(parents=True, exist_ok=True)
    package_dir.mkdir(parents=True, exist_ok=True)
    timeline = read_json(TOPIC / ("timeline.json" if lang == "zh" else "timeline.en.json"))
    for sid in timeline["segments"]:
        selected = [x for x in shots if x["scene"] == sid]
        concat = WORK / lang / f"{sid}_concat.txt"
        concat.write_text("".join(f"file '{(WORK / lang / (x['key'] + '.mp4')).as_posix()}'\n" for x in selected), encoding="utf-8")
        out = package_dir / f"{sid}.mp4" if "card" in timeline["segments"][sid] else render_dir / f"{sid}.mp4"
        execute(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(out)])
    print(lang, "visual segments complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["prepare", "render"])
    parser.add_argument("--lang", choices=["zh", "en"], default="zh")
    args = parser.parse_args()
    prepare() if args.command == "prepare" else render(args.lang)
