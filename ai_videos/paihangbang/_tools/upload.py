"""排行榜制作侧交付适配：成片、文案与 QC → 独立发布服务。
python ai_videos/paihangbang/_tools/upload.py youtube ep12 --dry-run
python ai_videos/paihangbang/_tools/upload.py youtube ep12
默认只准备任务；加 --execute 执行已准备的私享上传/浏览器填表。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SERIES = Path(__file__).resolve().parents[1]
REPO = SERIES.parents[1]
EPS = SERIES / "episodes"
RELEASE = SERIES / "release"
RECORD = "uploads.json"  # 历史只读；新发布状态只在独立服务
sys.path.insert(0, str(REPO))

from tools.publisher_client import PublisherClient

CODE_BLOCK = re.compile(r"```[a-z]*\n(.*?)\n```", re.S)
SYNTHETIC = re.compile(r"(?:选|勾选)\s*\**\s*(Yes|No)\b")


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def episode(arg: str) -> Path:
    hits = [d for d in sorted(EPS.iterdir()) if d.is_dir() and (d.name == arg or d.name.startswith(arg + "_"))]
    if len(hits) != 1:
        raise SystemExit(f"找不到唯一的期：{arg}（匹配 {[d.name for d in hits]}）")
    return hits[0]


def sections(md: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for block in re.split(r"^## ", md, flags=re.M)[1:]:
        head, _, body = block.partition("\n")
        out[head.strip()] = body
    return out


def section(secs: dict[str, str], prefix: str, optional: bool = False) -> str:
    hits = [v for k, v in secs.items() if k.startswith(prefix)]
    if optional and not hits:
        return ""
    if len(hits) != 1:
        raise SystemExit(f"publish 稿里「## {prefix}」节有 {len(hits)} 个")
    return hits[0]


def first_line(body: str) -> str:
    return next(line.strip() for line in body.splitlines() if line.strip())


def code_blocks(body: str) -> list[str]:
    return CODE_BLOCK.findall(body)


def tags(body: str) -> list[str]:
    text = (code_blocks(body) or [body.strip()])[0]
    line = text.strip().splitlines()[0] if text.strip() else ""
    return [t.strip() for t in line.split(",") if t.strip()]


def release_has_ai(ep: Path) -> bool:
    """按 release_choices.json 选定的版本（默认稳妥版）实际出现在片子里的图，判断有没有 AI 生成图。"""
    sys.path.insert(0, str(REPO / "projects" / "rank_scroll"))
    from rank_scroll.contract import load_episode
    from release import CHOICES
    from zh_publish import credits
    choices = json.loads(CHOICES.read_text(encoding="utf-8")) if CHOICES.is_file() else {}
    shown, _ = load_episode(ep, allow_risk_images=choices.get(ep.name) == "risk")
    return credits(shown, ep)[1] > 0


def image_gate(ep: Path) -> list[str]:
    """配图硬闸门（follow-up 054，bible §4）：要发的版本每张卡都有通过独立审图的高质量图，否则不传。"""
    from tile_gate import gate
    r = gate(ep)
    if r["ok"]:
        return []
    return [f"配图闸门未过（{r['variant']}）：{len({f[0] for f in r['fails']})} 个名次缺图或不合格、{len(r['pending'])} 张待独立审图、"
            f"合同错误 {len(r['errors'])} 条；详情 python ai_videos/paihangbang/_tools/tile_gate.py check {ep.name}"]


def check_declaration(ep: Path, declared: bool, where: str) -> bool:
    truth = release_has_ai(ep)
    if declared != truth:
        raise SystemExit(f"{where}写的 AI 声明是「{'有' if declared else '无'}」，但要发的版本实际{'有' if truth else '没有'} AI 图；"
                         "先改发布稿（英文 python -m rank_scroll publish，中文 zh_publish.py）再上传")
    return truth


def synthetic_flag(md: str) -> bool:
    answers = {m for line in md.splitlines() if "synthetic content" in line for m in SYNTHETIC.findall(line)}
    if len(answers) != 1:
        raise SystemExit(f"publish.md 里合成内容声明不唯一或缺失：{answers or '无'}；先补清单再上传")
    return answers == {"Yes"}


def youtube_job(ep: Path, publish_at: str | None) -> dict:
    md = (ep / "publish.md").read_text(encoding="utf-8")
    secs = sections(md)
    numbered = {int(m.group(1)): v for k, v in secs.items() if (m := re.match(r"Comment (\d+)", k))}
    comments = [code_blocks(numbered[n])[0] for n in sorted(numbered)]
    return dict(
        video=RELEASE / ep.name / f"{ep.name}_en.mp4",
        title=first_line(section(secs, "Title")),
        description=code_blocks(section(secs, "Description"))[0],
        tags=tags(section(secs, "Tags", optional=True)),
        synthetic=check_declaration(ep, synthetic_flag(md), "publish.md"),
        thumbnail=RELEASE / ep.name / "thumbnail_en.png",
        comments=comments,
    )


def douyin_job(ep: Path, cover: int) -> dict:
    md = (ep / "publish.zh.md").read_text(encoding="utf-8")
    secs = sections(md)
    blocks = code_blocks(section(secs, "抖音"))
    if len(blocks) < 2:
        raise SystemExit("publish.zh.md「抖音 / 快手」节缺标题或作品描述代码块")
    lines = blocks[1].rstrip().splitlines()
    topics: list[str] = []
    while lines and re.fullmatch(r"(#\S+\s*)+", lines[-1].strip()):
        topics = [t.lstrip("#") for t in lines.pop().split()] + topics
    ai_lines = [line for line in md.splitlines() if "AI 生成内容标识" in line]
    if len(ai_lines) != 1 or not re.search(r"本片(含|无)", ai_lines[0]):
        raise SystemExit("publish.zh.md 的「AI 生成内容标识」一行缺失或写法不明")
    covers = RELEASE / ep.name / "covers_zh"
    return dict(
        video=RELEASE / ep.name / f"{ep.name}_zh.mp4",
        title=blocks[0].strip(),
        description="\n".join(lines).rstrip(),
        topics=topics,
        ai_generated=check_declaration(ep, "本片含" in ai_lines[0], "publish.zh.md"),
        cover_vertical=covers / f"cover_zh_{cover}_3x4.png",
        cover_horizontal=covers / f"cover_zh_{cover}_4x3.png",
    )


TIKTOK_TAGS = ["datavisualization", "facts", "learnontiktok"]   # 排名类另加 ranking
TIKTOK_TOPIC_TAGS = 3   # 从 Tags 节取前几个做话题


def split_hashtags(text: str) -> tuple[str, list[str]]:
    lines = text.rstrip().splitlines()
    tagz: list[str] = []
    while lines and re.fullmatch(r"(#\S+\s*)+", lines[-1].strip()):
        tagz = [t.lstrip("#") for t in lines.pop().split()] + tagz
    return "\n".join(lines).rstrip(), tagz


def tiktok_job(ep: Path, cover: bool) -> dict:
    md = (ep / "publish.md").read_text(encoding="utf-8")
    secs = sections(md)
    own = section(secs, "TikTok", optional=True)
    ai = check_declaration(ep, synthetic_flag(md), "publish.md")
    if own:
        caption, hashtags = split_hashtags(code_blocks(own)[0])
    else:
        lead = first_line(code_blocks(section(secs, "Description"))[0])
        lines = [lead, "Every number on screen is sourced; photo credits are on each card."]
        if ai:
            lines.append("Some images are AI-generated illustrations, labelled on their cards.")
        lines += ["", "Which one surprised you? Tell us in the comments!"]
        caption = "\n".join(lines)
        title = first_line(section(secs, "Title"))
        topic = [re.sub(r"\W", "", t.lower()) for t in tags(section(secs, "Tags", optional=True))]
        if not topic:   # 没有 Tags 节：取标题主体，如「Deepest Lakes in the World | …」→ deepestlakes
            head = re.sub(r"\b(top \d+|in the world)\b", "", re.split(r"[|(]", title)[0], flags=re.I)
            topic = [re.sub(r"\W", "", head.lower())]
        ranked = bool(re.search(r"\b(top \d+|ranked)\b", title, re.I))
        hashtags = list(dict.fromkeys([t for t in topic if t][:TIKTOK_TOPIC_TAGS]
                                      + (["ranking"] if ranked else []) + TIKTOK_TAGS))
    thumb = RELEASE / ep.name / "thumbnail_en.png"
    return dict(
        video=RELEASE / ep.name / f"{ep.name}_en.mp4",
        caption=caption,
        hashtags=hashtags,
        ai_generated=ai,
        cover=tiktok_cover(ep, thumb) if cover and thumb.is_file() else None,
    )


def tiktok_cover(ep: Path, thumb: Path) -> Path:
    """TikTok 封面按竖版 3:4 显示，直接传 16:9 缩略图会被居中裁掉标题两端（2026-11-07 实测）。
    改为 3:4 画布：缩略图完整居中，上下用同图放大、模糊、压暗铺满。只做几何变换，不加新内容。"""
    from PIL import Image, ImageEnhance, ImageFilter
    out = ep / "_build" / "tiktok" / "cover_3x4.png"
    if out.is_file() and out.stat().st_mtime >= thumb.stat().st_mtime:
        return out
    W, H = 1080, 1440
    src = Image.open(thumb).convert("RGB")
    k = max(W / src.width, H / src.height)
    bg = src.resize((round(src.width * k), round(src.height * k)), Image.LANCZOS)
    left, top = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    fg = src.resize((W, round(src.height * W / src.width)), Image.LANCZOS)
    bg.paste(fg, (0, (H - fg.height) // 2))
    out.parent.mkdir(parents=True, exist_ok=True)
    bg.save(out)
    return out



def prepare(ep: Path, platform: str, dry: bool, cover: int, no_cover: bool, rehearse: bool, execute: bool) -> dict:
    problems = image_gate(ep)
    if problems:
        raise SystemExit("不能交付：" + "；".join(problems))
    job = youtube_job(ep, None) if platform == 'youtube' else (douyin_job(ep, cover) if platform == 'douyin' else tiktok_job(ep, not no_cover))
    roles = ('video', 'thumbnail', 'cover', 'cover_vertical', 'cover_horizontal')
    paths = {k: v for k, v in job.items() if k in roles and v is not None}
    for path in paths.values():
        if not path.is_file():
            raise SystemExit(f'交付文件不存在：{path}')
    metadata = {k: v for k, v in job.items() if k not in roles}
    if 'ai_generated' in metadata:
        metadata['synthetic'] = metadata.pop('ai_generated')
    if dry:
        print(json.dumps({'platform': platform, 'assets': {k: str(v) for k,v in paths.items()}, 'metadata': metadata}, ensure_ascii=False, indent=2))
        return {}
    client = PublisherClient()
    assets = {k: client.asset(v) for k,v in paths.items()}
    manifest = {'schema_version': 1, 'source_id': 'paihangbang/' + ep.name, 'platform': platform,
        'assets': {k: v['asset_id'] for k,v in assets.items()}, 'metadata': metadata,
        'quality': {'approved': True, 'evidence': '排行榜 tile_gate 当前通过；AI 声明与成片选用资产核对通过',
                    'video_sha256': assets['video']['sha256']}, 'mode': 'rehearse' if rehearse else 'wait'}
    task = client.request('POST', 'releases', manifest)
    if execute:
        task = client.request('POST', 'tasks/' + task['id'] + '/execute')
    print(json.dumps(task, ensure_ascii=False, indent=2))
    return task

def main() -> None:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('platform', choices=['youtube', 'douyin', 'tiktok', 'status'])
    ap.add_argument('ep', nargs='?')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--execute', action='store_true')
    ap.add_argument('--cover', type=int, choices=[1,2,3], default=1)
    ap.add_argument('--no-cover', action='store_true')
    ap.add_argument('--rehearse', action='store_true')
    a = ap.parse_args()
    if a.platform == 'status':
        print(json.dumps(PublisherClient().request('GET', 'tasks'), ensure_ascii=False, indent=2))
    elif not a.ep:
        ap.error('需要期名')
    else:
        prepare(episode(a.ep), a.platform, a.dry_run, a.cover, a.no_cover, a.rehearse, a.execute)

if __name__ == '__main__':
    main()
