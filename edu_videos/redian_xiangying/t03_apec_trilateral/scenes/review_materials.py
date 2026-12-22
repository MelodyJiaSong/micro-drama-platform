from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

TOPIC = Path(__file__).resolve().parents[1]
ROOT = TOPIC.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import edu_review as er
import media


def fitted(text: str, size: int, width: int, bold: bool = False) -> int:
    while size >= 18 and media.font(size, bold).getlength(text) > width:
        size -= 1
    return size


def graphic_blocks(identifier: str, lang: str) -> list[dict]:
    zh = lang == "zh"
    if identifier == "M20":
        rows = ["建群之后聊什么？" if zh else "Created today",
                "同桌 ≠ 同心" if zh else "Same table ≠ same side"]
        title = "世界和平群聊" if zh else "“World Peace” group chat"
    elif identifier in ("M21", "M23"):
        rows = (["联合国", "能源", "国际刑事法院", "核风险"] if zh else
                ["UN reform", "Energy", "International Criminal Court", "Nuclear risk"])
        title = (("宣言四要点" if identifier == "M21" else "三方宣言") if zh else "Four-point peace declaration")
    elif identifier == "M25":
        rows = ["APEC · 21个经济体 · 经济合作" if zh else "APEC · 21 economies · Economic cooperation",
                "中俄美 · 三个核大国 · 风险控制" if zh else "China–Russia–US · 3 nuclear powers · Risk control"]
        title = "两桌别串台" if zh else "Two different tables"
    elif identifier == "M26":
        rows = ["达里尔·金博尔 · 美国军控协会" if zh else "Daryl Kimball · Arms Control Association"]
        title = "专家观点" if zh else "Expert view"
    elif identifier == "M24":
        rows = []
        title = "国际刑事法院（ICC）" if zh else "International Criminal Court (ICC)"
    elif identifier == "M27":
        rows = ["沟通渠道", "关税与科技"] if zh else ["Dialogue", "Tariffs and tech"]
        title = "中美：谈，也竞争" if zh else "Talks and rivalry"
    elif identifier == "M28":
        rows = ["2027年1月10日"] if zh else ["January 10, 2027"]
        title = "休战有到期日" if zh else "The truce expires"
    elif identifier == "M29":
        rows = (["2026年11月19日", "深圳 · 三方会晤", "柏林 · 和平与安全"] if zh else
                ["November 19, 2026", "Shenzhen · Trilateral summit", "Berlin · Peace and security"])
        title = "同一天，两张桌" if zh else "Two tables, one day"
    elif identifier == "M30":
        rows = ["欧盟追加对俄制裁", "12名个人", "101家机构"] if zh else ["New EU sanctions on Russia", "12 people", "101 organizations"]
        title = "会晤前三天" if zh else "Three days earlier"
    elif identifier == "M31":
        rows = ["战前", "2025"] if zh else ["Pre-war", "2025"]
        title = "欧盟天然气进口：俄气占比" if zh else "Russian gas: EU import share"
    elif identifier == "M32":
        rows = ["安全 · 能源 · 信任", "制裁可逐步、有条件解除"] if zh else ["Security · energy · trust", "Sanctions relief: gradual and conditional"]
        title = "停火 ≠ 关系重启" if zh else "Ceasefire ≠ reset"
    elif identifier == "M43":
        rows = ["制裁 · 能源 · 条件"] if zh else ["Sanctions · energy · terms"]
        title = "停火 ≠ 关系重启" if zh else "Ceasefire ≠ reset"
    elif identifier == "M44":
        rows = ["乌克兰", "停火安排", "领土与安全保障", "执行时间"] if zh else [
            "Ukraine", "Ceasefire arrangements", "Territory and security guarantees", "Implementation timetable"]
        title = "公开宣言未写" if zh else "Not in public declaration"
    elif identifier == "M45":
        rows = ["逐步 · 有条件 · 无时间表"] if zh else ["Gradual · conditional · no timetable"]
        title = "德国：和平安排与制裁解除" if zh else "Germany: peace could ease sanctions"
    elif identifier == "M38":
        rows = ["行动计划正文", "贸易休战延续", "关税与出口管制"] if zh else ["Action-plan text", "Trade-truce extension", "Tariffs and export controls"]
        title = "中美：接下来盯什么" if zh else "US–China: what to watch"
    elif identifier == "M39":
        rows = ["能源停火", "监督安排", "安全保障"] if zh else ["Energy ceasefire", "Monitoring", "Security guarantees"]
        title = "俄乌：接下来盯什么" if zh else "Russia–Ukraine: what to watch"
    elif identifier == "M40":
        rows = ["制裁调整", "能源法规", "进口数据"] if zh else ["Sanctions", "Energy rules", "Import data"]
        title = "俄欧：接下来盯什么" if zh else "Russia–Europe: what to watch"
    elif identifier == "M41":
        rows = []
        title = "新关税减免：未宣布" if zh else "No new tariff relief announced"
    elif identifier == "M42":
        rows = ["2027年1月1日"] if zh else ["January 1, 2027"]
        title = "俄液化天然气进口禁令" if zh else "Russian LNG import ban"
    elif identifier == "M22":
        rows = [] if zh else ["Essential, but not the destination"]
        title = "护栏不是和平本身" if zh else "Guardrails ≠ peace"
    else:
        return []
    return ([{"cls": "h1", "px": fitted(title, 54, 1700, True), "text": title}] +
            [{"cls": "body", "px": fitted(text, 34, 1350, True), "text": text} for text in rows])


def build(run: Path) -> None:
    plan = json.loads((TOPIC / "scenes/visual_plan.json").read_text(encoding="utf-8"))
    ledger = {item["id"]: item for item in json.loads((TOPIC / "media_ledger.json").read_text(encoding="utf-8"))["items"]}

    def cards(topic_dir: Path, lang: str, out_dir: Path) -> dict[str, str]:
        out_dir.mkdir(parents=True, exist_ok=True)
        result = {}
        for row in plan["shots"][lang]:
            if row["key"].startswith("l"):
                continue
            target = out_dir / f"card_{row['key']}.png"
            Image.open(TOPIC / f"renders/media/{lang}/{row['key']}_preview.jpg").save(target)
            result[row["key"]] = target.relative_to(ROOT).as_posix()
        return result

    er.card_frames = cards
    for lang in ("zh", "en"):
        out_dir = run / "materials/screen" / lang
        out_dir.mkdir(parents=True, exist_ok=True)
        shots = {}
        for row in plan["shots"][lang]:
            key = row["key"]
            if not key.startswith("l"):
                continue
            target = out_dir / f"{row['scene']}_{key}.png"
            Image.open(TOPIC / f"renders/media/{lang}/{key}_preview.jpg").save(target)
            entry = ledger[row["media"][0]]
            credit = entry.get("credit", entry["owner"])
            blocks = ([{"cls": "h2", "px": fitted(row[lang], 36, 1770, True), "text": row[lang]}] if row[lang] else []) + [
                      {"cls": "caption", "px": fitted(row["source"], 24, 1780), "text": row["source"]},
                      {"cls": "caption", "px": fitted(credit, 22, 920), "text": credit}]
            shots[key] = {"scene": row["scene"], "blocks": graphic_blocks(row["media"][0], lang) + blocks,
                          "shot": target.relative_to(ROOT).as_posix()}
        (run / f"materials/voice_{lang}.md").write_text(er.voice_md(TOPIC, lang, shots), encoding="utf-8")
        screen = er.screen_md(TOPIC, lang, run / "materials", shots)
        timeline = json.loads((TOPIC / ("timeline.json" if lang == "zh" else "timeline.en.json")).read_text(encoding="utf-8"))
        for row in plan["shots"][lang]:
            if not row["key"].startswith("l"):
                label = "章节卡" if lang == "zh" else "chapter card"
                screen = screen.replace(f"## {row['key']}（{label}）",
                                        f"## {row['key']}（{label} · {timeline['segments'][row['key']]['duration']:.1f}s）")
        (run / f"materials/screen_{lang}.md").write_text(screen, encoding="utf-8")
    roster_path = run / "roster.json"
    roster = json.loads(roster_path.read_text(encoding="utf-8"))
    roster["materials"] = er.material_fingerprint(run, TOPIC)
    roster_path.write_text(json.dumps(roster, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    er.write_checklist(run)
    print(f"Actual media screenshots supplied: {run}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    build(args.run.resolve())
