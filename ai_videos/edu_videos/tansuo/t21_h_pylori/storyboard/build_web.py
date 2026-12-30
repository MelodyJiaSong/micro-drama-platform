"""Build static bilingual web layouts for t21 line and screen review."""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
TOPIC = ROOT / "ai_videos/edu_videos/tansuo/t21_h_pylori"
SB = TOPIC / "storyboard"
SCALE_EN = {
    "1 m": "1 m",
    "1 m → 1 cm": "1 m → 1 cm",
    "1 cm → 100 µm": "1 cm → 100 µm",
    "100 µm（剖面）": "100 µm · cutaway",
    "100 µm": "100 µm",
    "3 µm菌体；放大": "3 µm bacterium · enlarged",
    "局部": "Local area",
    "微米级 → 时间压缩": "Micrometer scale · time compressed",
    "100 µm → 1 mm": "100 µm → 1 mm",
    "长期分叉": "Long-term pathways",
    "对照": "Comparison",
    "分子过程": "Molecular process",
    "全身路径": "Whole-body pathway",
    "长期炎症变化": "Long-term inflammatory change",
    "四药": "Four medicines",
    "胃壁细胞机制": "Gastric parietal-cell mechanism",
    "局部作用": "Local action",
    "药物作用": "Drug action",
    "菌群差异": "Bacterial population comparison",
    "症状": "Symptoms",
    "菌群时间带 + 真人": "Microbiome timeline + person",
    "双路径安全提示": "Two-path safety note",
    "治疗时间轴 → 1 m": "Treatment timeline → 1 m",
}


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def build() -> dict[str, int]:
    spec = json.loads((SB / "shots.source.json").read_text(encoding="utf-8"))
    text = json.loads((SB / "screen_text.json").read_text(encoding="utf-8"))
    web = TOPIC / "scenes" / "web"
    assets = TOPIC / "assets" / "keyframes"
    web.mkdir(parents=True, exist_ok=True)
    assets.mkdir(parents=True, exist_ok=True)
    count = 0
    for scene in spec["scenes"]:
        shots = [s for s in scene["shots"] if s["lines"]]
        sections = []
        scripts = []
        for index, shot in enumerate(shots):
            image_name = shot.get("image_file", f"{shot['id']}_v1.png")
            source_image = SB / "keyframes" / image_name
            if not source_image.is_file():
                raise FileNotFoundError(source_image)
            shutil.copy2(source_image, assets / image_name)
            copy = text[shot["id"]]
            scale_en = SCALE_EN.get(shot["scale"], shot["scale"])
            if re.search(r"[\u4e00-\u9fff]", scale_en):
                raise ValueError(f"{shot['id']}缺英文比例尺：{shot['scale']}")
            chips = []
            headline_groups = []
            for line in shot["lines"]:
                beats = [beat for beat in copy["beats"] if beat["line"] == line]
                zh = next((beat["headline_zh"] for beat in beats if "headline_zh" in beat), None)
                en = next((beat["headline_en"] for beat in beats if "headline_en" in beat), None)
                if not headline_groups or zh is not None or en is not None:
                    headline_groups.append({
                        "line": line,
                        "zh": zh or (headline_groups[-1]["zh"] if headline_groups else copy["headline_zh"]),
                        "en": en or (headline_groups[-1]["en"] if headline_groups else copy["headline_en"]),
                    })
            for beat_index, beat in enumerate(copy["beats"]):
                if not beat["line"]:
                    continue
                chip_id = f"{shot['id']}_beat_{beat_index}"
                chips.append(
                    f'<div class="chip" id="{chip_id}" data-zh="{esc(beat["zh"])}" data-en="{esc(beat["en"])}"></div>'
                )
                scripts.append(f'EDU.in("#{chip_id}", EDU.t("{beat["line"]}", 0), {{d: 0.25}});')
                if beat["line"] != shot["lines"][-1]:
                    next_line = shot["lines"][shot["lines"].index(beat["line"]) + 1]
                    scripts.append(f'EDU.out("#{chip_id}", EDU.t("{next_line}", 0), {{d: 0.2}});')
            headlines = "".join(
                f'<h1 class="headline" id="{shot["id"]}_headline_{group["line"]}" '
                f'data-zh="{esc(group["zh"])}" data-en="{esc(group["en"])}"></h1>'
                for group in headline_groups
            )
            sections.append(
                f'<section class="shot" id="{shot["id"]}">'
                f'<img class="frame" src="img/keyframes/{esc(image_name)}">'
                '<div class="shade"></div>'
                f'<div class="scale" data-zh="{esc(shot["scale"])}" data-en="{esc(scale_en)}"></div>'
                f'{headlines}<div class="chips">{"".join(chips)}</div></section>'
            )
            first = shot["lines"][0]
            start = f'EDU.t("{first}", 0)' if index else "0"
            for group_index, group in enumerate(headline_groups):
                headline_start = start if group_index == 0 else f'EDU.t("{group["line"]}", 0)'
                scripts.append(f'EDU.in("#{shot["id"]}_headline_{group["line"]}", {headline_start}, {{d: 0.3}});')
                if group_index + 1 < len(headline_groups):
                    next_headline = headline_groups[group_index + 1]["line"]
                    scripts.append(f'EDU.out("#{shot["id"]}_headline_{group["line"]}", EDU.t("{next_headline}", 0), {{d: 0.2}});')
            scripts.append(f'EDU.in("#{shot["id"]}", {start}, {{d: 0.3}});')
            if index + 1 < len(shots):
                nxt = shots[index + 1]["lines"][0]
                scripts.append(f'EDU.out("#{shot["id"]}", EDU.t("{nxt}", 0) - 0.25, {{d: 0.2}});')
            count += 1
        page = f'''<style>
#stage {{ background: #101820; overflow: hidden; font-family: MiSans, Inter, sans-serif; }}
.shot {{ position: absolute; inset: 0; opacity: 0; }}
.frame {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.shade {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(8,15,22,.72) 0%, rgba(8,15,22,.06) 36%, rgba(8,15,22,.08) 58%, rgba(8,15,22,.88) 100%); }}
.scale {{ position: absolute; right: 84px; top: 44px; max-width: 650px; color: #f4f0e8; font-size: 26px; line-height: 1.35; text-align: right; text-shadow: 0 2px 12px #000; }}
.headline {{ position: absolute; left: 88px; top: 68px; width: 1230px; margin: 0; opacity: 0; color: #fffaf0; font-size: 56px; line-height: 1.15; letter-spacing: -1px; text-shadow: 0 3px 18px #000; }}
.chips {{ position: absolute; left: 88px; right: 88px; bottom: 190px; display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-end; }}
.chip {{ opacity: 0; max-width: 1420px; padding: 18px 26px; border-radius: 18px; background: rgba(13,24,32,.90); border: 2px solid rgba(244,183,94,.78); color: #fff; font-size: 36px; line-height: 1.28; box-shadow: 0 8px 28px rgba(0,0,0,.32); }}
.truth {{ position: absolute; right: 84px; top: 112px; max-width: 520px; text-align: right; color: rgba(255,255,255,.82); font-size: 24px; line-height: 1.35; text-shadow: 0 2px 8px #000; }}
html[lang="en"] .headline {{ font-size: 52px; width: 1320px; }}
html[lang="en"] .chip {{ font-size: 34px; }}
</style>
{''.join(sections)}
<div class="truth" data-zh="画面为示意" data-en="Illustrative"></div>
<script>
{chr(10).join(scripts)}
</script>'''
        (web / f"{scene['id']}.html").write_text(page, encoding="utf-8")
    return {"scenes": len(spec["scenes"]), "review_shots": count, "copied_images": count}


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False))
