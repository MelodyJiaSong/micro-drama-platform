# -*- coding: utf-8 -*-
"""把本剧 props/ 里的物件「归类」到每个引用它的 bg 目录下——**只放链接，不复制**（rule 4b-B / 4i ①）。

一件物件（`props/p{N}_{名}/`，follow-up 013）常被很多块引用（艾尔文的橡树 17 处），复制会漂；
所以每个 bg 目录下建 `assets/`，每个引用资产的编号块一个逻辑子目录。链接统一存入
`ai_videos/shengji_zhilu/_internal/asset_links.json`，webapp 树按原路径投影成可预览的叶子：

    bg4_闪金镇/assets/b01_两层旅店（正门朝西）/
        p15-1_正面.png.link.json   p15-2_侧面.png.link.json   p15-3_背面.png.link.json
        p15.glb.link.json          p15_两层石木旅店.md.link.json

链接只指向**已经存在**的文件（还没出图 / 出模的就不建那一条），重跑即补；块改了资产或删了，旧链接一并清掉。

用法（仓库根目录）：
    python tools/link_bg_assets.py [background 根 | 区目录 | bg 目录]      # 默认 shengji_zhilu 全部 background
"""
from __future__ import annotations

import re
import shutil
import sys
import tomllib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from projects.ai_video_management.libs.common import asset_link  # noqa: E402
from tools import props_lib  # noqa: E402
DEFAULT = REPO / "ai_videos" / "shengji_zhilu" / "2_世界观人设" / "background"
LINKS_DIR = "assets"
BAD = re.compile(r'[\\/:*?"<>|_\s]+')
NOTE = "本剧 props · 本块引用的物件（不复制，rule 4b-B）"


def rel(p: Path) -> str:
    return p.resolve().relative_to(REPO).as_posix()


def asset_files(bg: Path, key: str) -> list[Path]:
    d = props_lib.find(bg, key)
    if d is None:
        return []
    out = [d / f"{d.name}.md"] + sorted(d.glob(f"{key}-[123]_*.png")) + [d / "mesh" / f"{key}.glb"]
    return [p for p in out if p.is_file()]


def link_bg(bg: Path) -> dict[Path, dict[str, str]]:
    toml_p = bg / "planning" / "blocks.toml"
    if not toml_p.is_file():
        return {}
    cfg = tomllib.loads(toml_p.read_text(encoding="utf-8"))
    want: dict[str, list[Path]] = {}
    for b in cfg.get("block", []):
        keys = [p["asset"] for p in b.get("parts", [])] or ([b["asset"]] if b.get("asset") else [])
        if b.get("kind") != "asset" or not keys:
            continue
        files = [f for k in dict.fromkeys(keys) for f in asset_files(bg, k)]
        if files:
            want[f"{b['id']}_{BAD.sub('', b['name'])[:40]}"] = files
    root = bg / LINKS_DIR
    if root.is_dir():
        for d in root.iterdir():
            if d.is_dir() and d.name not in want:
                shutil.rmtree(d)
    links: dict[Path, dict[str, str]] = {}
    for sub, files in want.items():
        d = root / sub
        d.mkdir(parents=True, exist_ok=True)
        keep = set()
        for f in files:
            lp = d / f"{f.name}.link.json"
            keep.add(lp.name)
            links[lp] = {"target": rel(f), "note": NOTE}
        for old in d.glob("*.link.json"):
            if old.name not in keep:
                old.unlink()
    if root.is_dir() and not any(root.iterdir()):
        root.rmdir()
    return links


def main() -> int:
    scope = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT
    bgs = [scope] if (scope / "planning" / "blocks.toml").is_file() else sorted(
        p.parent.parent for p in scope.rglob("planning/blocks.toml")
        if re.match(r"^bg\d+_[^_]+$", p.parent.parent.name))
    links = {path: record for bg in bgs for path, record in link_bg(bg).items()}
    asset_link.update(REPO, links, remove_under=[bg / LINKS_DIR for bg in bgs])
    nb = nl = nbg = 0
    for bg in bgs:
        count = sum(1 for path in links if bg / LINKS_DIR in path.parents)
        blocks = len({path.parent for path in links if bg / LINKS_DIR in path.parents})
        if blocks:
            nbg += 1
        nb += blocks
        nl += count
    print(f"bg {nbg} 个有资产块 · 块 {nb} 个 · 链接 {nl} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
