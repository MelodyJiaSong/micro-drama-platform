"""HTTP compatibility client. Implementation: media_generation_service."""
from pathlib import Path
import sys
if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
API = "https://api.elevenlabs.io/v1"
DEFAULT_MODEL = "gpt-image-2.5-sunburst"
DROP_FIELDS = ("参考:", "参考用法:", "比例:", "上传:")
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
_MODULE = 'image_fetch'
def api_key():
    return "managed-by-media-service"
def __getattr__(name):
    if name.startswith('__'): raise AttributeError(name)
    return lambda *args, **kwargs: MediaClient().provider(_MODULE, name, args, kwargs)
def main():
    result=MediaClient().provider_cli(_MODULE, sys.argv[1:])
    print(result.get('stdout',''),end='')
    print(result.get('stderr',''),end='',file=sys.stderr)
    return result.get('returncode',0)

import argparse, json, re, time, tomllib
REPO = Path(__file__).resolve().parents[1]

def inline(*args,**kwargs): return MediaClient().provider(_MODULE,'inline',args,kwargs)

def create(*args,**kwargs): return MediaClient().provider(_MODULE,'create',args,kwargs)

def wait_download(*args,**kwargs): return MediaClient().provider(_MODULE,'wait_download',args,kwargs)

def download(*args,**kwargs): return MediaClient().provider(_MODULE,'download',args,kwargs)

def prompt_blocks(md: Path) -> list[tuple[str, str]]:
    """卡里的每个 ```text 块 → (路由键, 发给模型的 prompt)。"""
    out = []
    for m in re.finditer("```text" + chr(10) + "((?s:.)*?)" + chr(10) + "```", md.read_text(encoding="utf-8")):
        body = m.group(1)
        rk = body.split(chr(10))[0].strip().split("_")[0]
        # 前缀白名单：bg=场景主体 / p=物件 / c=人物 / s=雕像等场景内的具名主体
        # （2026-09-21 加 s：英雄谷五尊雕像按「一个目录一个主体」与 bg* 并列）
        if not re.fullmatch(r"(?:bg|p|c|s)\d+-\d+", rk):
            continue
        lines = [l for l in body.split(chr(10))[1:] if not l.startswith(DROP_FIELDS)]
        out.append((rk, chr(10).join(lines).strip()))
    return out


def run_object(key: str, pkey: str, args) -> None:
    hits = sorted(md for pat in (f"{pkey}_*/{pkey}_*.md", f"*/{pkey}_*/{pkey}_*.md") for md in (A / "props").glob(pat))
    if len(hits) != 1:
        raise SystemExit(f"{pkey}：找到 {len(hits)} 张卡，要正好 1 张")
    card, folder = hits[0], hits[0].parent
    blocks = prompt_blocks(card)
    if len(blocks) != 3:
        raise SystemExit(f"{pkey}：卡里有 {len(blocks)} 个图 prompt，要正好 3 个（正/侧/背）")
    print(f"■ {folder.name}")
    front_gid: str | None = None
    for i, (rk, prompt) in enumerate(blocks):
        out = folder / f"{rk}.png"
        if out.is_file() and not args.force:
            print(f"  · {rk} 已存在，跳过（--force 覆盖）")
            continue
        if args.dry_run:
            print(f"  · {rk} {'[文生图]' if i == 0 else '[以 -1 为参考]'} {len(prompt)} 字")
            continue
        t0 = time.time()
        refs = None
        if i:
            # 优先按 generation_id 引用（省一次上传）；正面是上一轮出的就退回内联字节
            if front_gid:
                refs = [{"type": "generation", "generation_id": front_gid}]
            else:
                f = folder / f"{pkey}-1.png"
                if not f.is_file():
                    raise SystemExit(f"{rk} 要拿 {f.name} 当参考，但它还没出来")
                refs = [inline(f)]
        gid = create(key, prompt, model=args.model, quality=args.quality,
                     aspect=args.aspect, resolution=args.resolution, refs=refs, target=out)
        wait_download(key, gid, out)
        if i == 0:
            front_gid = gid
        print(f"  ✓ {rk}.png  {out.stat().st_size // 1024} KB  {time.time() - t0:.0f}s")


def run_scene(key: str, rk: str, args) -> None:
    stem = rk.split("-")[0]
    hits = (sorted(A.glob(f"scenes/*/{stem}_*/{stem}_*.md"))
            or sorted(A.glob(f"props/{stem}_*/{stem}_*.md")) or sorted(A.glob(f"props/*/{stem}_*/{stem}_*.md"))
            or sorted(A.glob(f"characters/{stem}_*/{stem}_*.md")) or sorted(A.glob(f"characters/*/{stem}_*/{stem}_*.md")))
    if len(hits) != 1:
        raise SystemExit(f"{rk}：找到 {len(hits)} 张卡，要正好 1 张")
    card = hits[0]
    block = next((p for k, p in prompt_blocks(card) if k == rk), None)
    if block is None:
        raise SystemExit(f"{card.name} 里没有 {rk} 的 prompt")
    out = card.parent / f"{rk}.png"
    if out.is_file() and not args.force:
        print(f"· {rk} 已存在，跳过（--force 覆盖）")
        return
    if args.dry_run:
        print(f"· {rk} [文生图 {args.scene_aspect} {args.scene_resolution}] {len(block)} 字")
        return
    t0 = time.time()
    gid = create(key, block, model=args.model, quality=args.quality,
                 aspect=args.scene_aspect, resolution=args.scene_resolution, target=out)
    wait_download(key, gid, out)
    print(f"✓ {out.relative_to(REPO)}  {out.stat().st_size // 1024} KB  {time.time() - t0:.0f}s")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--object", help="pNN，或 all（清单里所有物件）")
    ap.add_argument("--scene", help="场景图路由键，如 bg1-1")
    ap.add_argument("--model", default=DEFAULT_MODEL,
                    help="gpt-image-2.5-sunburst / gpt-image-2 / gpt-image-1.5 / gemini-3-pro-image / bytedance-seedream-5-pro …")
    ap.add_argument("--quality", default="medium", choices=("low", "medium", "high"))
    ap.add_argument("--resolution", default="1K", choices=("1K", "2K", "4K"), help="物件三视图（工装图，够喂重建即可）")
    ap.add_argument("--aspect", default="1:1", help="物件三视图画幅")
    ap.add_argument("--scene-resolution", default="2K", choices=("1K", "2K", "4K"))
    ap.add_argument("--scene-aspect", default="16:9")
    ap.add_argument("--drama", required=True,
                    help="资产根，相对 ai_videos/，如 shengji_zhilu")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="已存在也重出")
    args = ap.parse_args()
    global A
    A = REPO / "ai_videos" / args.drama / "2_世界观人设"
    if not A.is_dir():
        ap.error("资产根不存在：%s" % A)
    key = "DRY" if args.dry_run else api_key()

    if args.object:
        keys = [args.object]
        if args.object == "all":
            inv = tomllib.loads((A / "object_inventory.toml").read_text(encoding="utf-8"))
            keys = [o["key"] for o in inv["object"]]
        failed: list[str] = []
        for k in keys:
            try:
                run_object(key, k, args)
            except SystemExit as e:              # 单个物件失败 → 记下、继续下一个
                print(f"  ✗ {k} 失败：{str(e)[:160]}", flush=True)
                failed.append(k)
        if failed:
            print("")
            names = ", ".join(failed)
            print(f"失败 {len(failed)} 个：{names}　（重跑同一条命令即可续，已出的会跳过）")
    elif args.scene:
        run_scene(key, args.scene, args)
    else:
        ap.error("给 --object 或 --scene")



if __name__ == "__main__":
    raise SystemExit(main())
