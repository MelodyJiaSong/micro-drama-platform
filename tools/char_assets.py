# -*- coding: utf-8 -*-
"""人物包按剧级登记报告。run 只准备定妆素材或从已有视频提取视图，sheet 生成审看联系表。"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from tools import gen_char_images as gci  # noqa: E402
from tools import gen_turntable_videos as gtv  # noqa: E402
from tools.character_sheet import compose  # noqa: E402
from projects.ai_video_management.libs.common.asset_group import character_dirs  # noqa: E402

AI = REPO / "ai_videos"
WEBAPP = REPO / "projects" / "ai_video_management"
WEBAPP_PY = WEBAPP / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
SHEET_ROWS = 8
TILE = (240, 427)


def drama_owner(name: str) -> Path:
    name = name.replace("\\", "/").removeprefix("ai_videos/").rstrip("/")
    owner = (AI / name).resolve()
    if not name or "/" in name or owner.parent != AI.resolve() or owner.name.startswith(("_", ".")) or not owner.is_dir():
        raise SystemExit("请指定 ai_videos 下的剧目录名")
    return owner


def drama_rel(name: str) -> str:
    owner = drama_owner(name)
    if not (owner / "2_世界观人设" / "characters").is_dir():
        raise SystemExit(f"{owner.name} 缺少人物素材目录")
    return owner.name


@dataclass(frozen=True)
class Row:
    dir: Path
    portrait_block: bool
    portrait: bool
    turntable_block: bool
    video: bool
    views: bool

    @property
    def key(self) -> str:
        return self.dir.name.split("_")[0]

    @property
    def needs_portrait(self) -> bool:
        """视频仅用于提取视图，不替代定妆原件。"""
        return self.portrait_block and not self.portrait


def rows(chars: Path, only: list[str]) -> list[Row]:
    head = gci.KINDS["characters"][0]
    out = []
    for d in sorted(character_dirs(chars), key=lambda p: (p.name[0], int("".join(filter(str.isdigit, p.name.split("_")[0])) or 0))):
        md = d / f"{d.name}.md"
        if not md.is_file() or (only and d.name.split("_")[0] not in only):
            continue
        out.append(Row(d, head.search(md.read_text(encoding="utf-8")) is not None, (d / f"{d.name}.png").is_file(),
                       gtv.has_block(d), bool(gtv.originals(d)), gci.anchor_frame(d, "front").is_file()))
    return out


def status(owner: Path, only: list[str]) -> int:
    from tools.asset_registry import registry, verify_file, DraftPackage

    reg = registry(owner)
    table = {a.id: a for a in reg.assets}
    found = set()
    missing = 0
    for pack in reg.packages:
        if only and pack.characterId not in only and pack.id not in only:
            continue
        found.update((pack.characterId, pack.id))
        if isinstance(pack, DraftPackage):
            issues = ["待补人物整包"]
        else:
            issues = list(pack.gaps())
            links = [pack.portrait, pack.views, pack.expressions, pack.card, pack.voice]
            if pack.inspection:
                links.append(pack.inspection.evidence)
            for item in links:
                try:
                    verify_file(REPO, table[item.id])
                except (OSError, ValueError) as exc:
                    issues.append(f"{item.id} {exc}")
        print(pack.id, pack.character, pack.stage, pack.costume, pack.status, "、".join(issues) or "原件与验收记录已核对")
        missing += int(bool(issues) or pack.status != "current")
    absent = set(only) - found if only else {a.subject for a in reg.assets if a.category == "角色"} - found
    if absent:
        print("未登记人物包", "、".join(sorted(absent)))
    return int(bool(missing or absent or not found))


def portraits(rel: str, rs: list[Row], dry: bool) -> bool:
    keys = [r.key for r in rs if r.needs_portrait]
    if not keys:
        print("  当前范围内无待处理的定妆图请求")
        return True
    print(f"  立绘：要出 {len(keys)} 张 {keys}", flush=True)
    if dry:
        return True
    p = subprocess.run([sys.executable, str(REPO / "tools" / "gen_char_images.py"), "run", "--drama", rel,
                        "--only", ",".join(keys)], cwd=REPO)
    return p.returncode == 0


def extract_views(dirs: list[Path]) -> int:
    if not dirs:
        return 0
    if not WEBAPP_PY.is_file():
        raise SystemExit(f"没有网页端的虚拟环境 {WEBAPP_PY}（在 {WEBAPP.relative_to(REPO)} 里 `uv sync`）")
    rels = [gtv.originals(d)[0].relative_to(REPO).as_posix() for d in dirs]
    p = subprocess.run([str(WEBAPP_PY), "-m", "apps.cli.extract_views", *rels], cwd=WEBAPP,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    bad = 0
    for line in p.stdout.splitlines():
        r = json.loads(line)
        name = Path(r["src"]).parent.name
        if r.get("error") or r.get("failures"):
            bad += 1
            print(f"  ✗ {name} 三视图：{r.get('error') or r.get('failures')}", flush=True)
        else:
            print(f"  ✓ {name} 三视图 {len(r['views'])}/3", flush=True)
    if p.returncode and not p.stdout:
        raise SystemExit(f"extract_views 起不来：{p.stderr[-600:]}")
    return bad


def run(rel: str, only: list[str], steps: set[str], dry: bool) -> int:
    chars = AI / rel / "2_世界观人设" / "characters"
    bad = 0
    with gtv.DramaLock(chars):
        if "portrait" in steps and not portraits(rel, rows(chars, only), dry):
            bad += 1
        if "views" in steps:
            left = [r.dir for r in rows(chars, only) if r.video and not r.views]
            print(f"  三视图：要补 {len(left)} 个", flush=True)
            if not dry:
                bad += extract_views(left)
                for row in rows(chars, only):
                    folder = row.dir / 'views'
                    if all((folder / f'{row.dir.name}_{role}.png').is_file() for role in ('front', 'side', 'back')):
                        compose(folder, row.dir.name)
    print(f"\n完成，失败 {bad}" if bad else "\n完成")
    return 1 if bad else 0


def sheet(rel: str, only: list[str], what: str) -> None:
    """审图联系表：portrait ＝ 立绘一格一张、每行 8 张；views ＝ 每行一张卡「立绘 | 正 | 侧 | 背」。每页 8 行。"""
    rs = [r for r in rows(AI / rel / "2_世界观人设" / "characters", only) if r.portrait and (what == "portrait" or r.views)]
    if not rs:
        raise SystemExit("范围里没有可拼的图")
    cells = [[(r.dir.name, r.dir / f"{r.dir.name}.png")] + ([] if what == "portrait" else
             [(role, gci.anchor_frame(r.dir, role)) for role in ("front", "side", "back")]) for r in rs]
    if what == "portrait":
        cells = [sum(cells[k:k + 8], []) for k in range(0, len(cells), 8)]
    out_dir = Path(tempfile.gettempdir()) / "char_assets"
    out_dir.mkdir(exist_ok=True)
    w, h = TILE
    for page, start in enumerate(range(0, len(cells), SHEET_ROWS)):
        grid = cells[start:start + SHEET_ROWS]
        img = Image.new("RGB", (w * max(map(len, grid)), h * len(grid)), "gray")
        draw = ImageDraw.Draw(img)
        for y, row in enumerate(grid):
            for x, (label, path) in enumerate(row):
                tile = Image.open(path).convert("RGB")
                tile.thumbnail(TILE)
                img.paste(tile, (x * w + (w - tile.width) // 2, y * h + (h - tile.height) // 2))
                draw.text((x * w + 4, y * h + 4), label, fill="white", stroke_width=2, stroke_fill="black")
        out = out_dir / f"{rel.replace('/', '_')}_{what}_{page + 1}.png"
        img.save(out)
        print(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("status", "run", "sheet"))
    ap.add_argument("drama", help="ai_videos/ 下的剧目录名")
    ap.add_argument("--only", default="", help="逗号分隔的卡号，如 c1,m3")
    ap.add_argument("--steps", default="portrait,views", help="portrait,views。只处理源素材")
    ap.add_argument("--what", default="views", choices=("portrait", "views"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    only = [s for s in args.only.split(",") if s]
    if args.step == "status":
        owner = drama_owner(args.drama)
        try:
            return status(owner, only)
        except (OSError, ValueError) as error:
            ap.error("本剧登记未通过检查。" + str(error).splitlines()[0])
    rel = drama_rel(args.drama)
    if args.step == "sheet":
        sheet(rel, only, args.what)
        return 0
    steps = {s.strip() for s in args.steps.split(",") if s.strip()}
    if not steps or steps - {"portrait", "views"}:
        raise SystemExit(f"--steps 只认 portrait / views：{steps}")
    return run(rel, only, steps, args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
