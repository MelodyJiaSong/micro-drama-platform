"""Create offline G001 review and full-resolution art bundles from the current local cut inputs.

Run node offline.mjs first. Neither archive contains a generated video, live
review data, request logs, credentials, or a copy of the recording archive.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

HERE = Path(__file__).resolve().parent
TRIAL = HERE.parent
EPISODE = HERE.parents[2]
DRAMA = EPISODE.parents[1]
ROOT = next(parent for parent in HERE.parents if (parent / "tools/audio_preview.py").is_file())
BOM = "utf-8-sig"


def source(path: str) -> Path:
    local = (ROOT / path).resolve(strict=True)
    if not local.is_relative_to(DRAMA) or local.suffix != ".png":
        raise ValueError(path)
    return local


def export_assets(doc: dict, board: dict) -> tuple[dict[str, Path], bytes]:
    images = {}
    already = {}
    seq = io.StringIO(newline="")
    writer = csv.writer(seq)
    writer.writerow(["镜号", "画面序号", "标题", "入点（秒）", "出点（秒）", "持续（秒）",
                     "高清图包内路径", "机位", "调度", "动作", "本镜台词或提示", "改编取舍"])
    shots = board["scenes"][0]["shots"]
    for i, (item, shot) in enumerate(zip(doc["items"], shots, strict=True), 1):
        key, _, title = item["title"].partition(" · ")
        assert key == shot["id"] == f"st{i}" and title
        frames = item["frames"]
        for j, frame in enumerate(frames, 1):
            original = source(frame["original"])
            if original not in already:
                name = f"分镜/st{i:02d}_{j}_{title}.png"
                images[name] = original
                already[original] = name
            start = frame["t"]
            end = frames[j]["t"] if j < len(frames) else item["end"]
            writer.writerow([key, j, title, f"{start:.4f}", f"{end:.4f}", f"{end-start:.4f}",
                             already[original], shot["camera"], shot["blocking"], shot["action"],
                             item["subtitle"], shot.get("adaptation") or item["detail"]])
    assert len(shots) == 22 and len(images) == 30
    for i, item in enumerate(doc["images"], 1):
        asset = source(item["path"])
        group = "空景" if "background" in asset.parts else "人物"
        images[f"{group}/{i:02d}_{item['caption'].replace(' · ', '_')}.png"] = asset
        if asset.stem.endswith("_views"):
            person = asset.stem.removesuffix("_views")
            for facing, label in (("front", "正面"), ("side", "侧面"), ("back", "背面")):
                view = asset.with_name(f"{person}_{facing}.png")
                images[f"人物/分视角/{person}_{label}.png"] = source(view.relative_to(ROOT).as_posix())
    assert len(images) == len(set(images.values())) == 44
    return images, seq.getvalue().encode(BOM)


def pack(name: str, files: dict[str, Path | bytes], png_count: int) -> None:
    bundle = TRIAL / f"{name}.zip"
    temporary = HERE / f"{name}.zip.tmp"
    with ZipFile(temporary, "w", compression=ZIP_DEFLATED, compresslevel=5) as z:
        for dest, data in files.items():
            if isinstance(data, Path):
                z.write(data, dest, compress_type=ZIP_STORED if data.suffix in (".png", ".m4a") else ZIP_DEFLATED)
            else:
                z.writestr(dest, data)
    with ZipFile(temporary, "r") as z:
        assert not z.testzip()
        assert len(z.namelist()) == len(files)
        assert sum(s.endswith(".png") for s in z.namelist()) == png_count
        assert len(z.read("镜头表.csv").decode(BOM).splitlines()) >= 32
    temporary.replace(bundle)
    print(name, len(files), "files", bundle.stat().st_size, "bytes", hashlib.sha256(bundle.read_bytes()).hexdigest())


def main() -> None:
    index = TRIAL / "audio_preview.json"
    doc = json.loads(index.read_text("utf-8"))
    storyboard = json.loads((EPISODE / "storyboard/storyboard.json").read_text("utf-8"))
    images, table = export_assets(doc, storyboard)
    cut = HERE / "offline.html"
    ui = ROOT / "projects/ai_video_management/apps/ui/src"
    dependencies = [index, HERE / "offline.tsx", HERE / "offline.mjs", HERE / "offline.css",
                    ui / "lib/episodePreview.ts",
                    *(ui / "components" / f"Storyboard{part}.{ext}"
                      for part in ("Player", "Feedback") for ext in ("tsx", "css")),
                    *(ROOT / a["path"] for a in doc["audioTracks"]),
                    *(ROOT / f["image"] for i in doc["items"] for f in i["frames"])]
    if any(f.stat().st_mtime > cut.stat().st_mtime for f in dependencies):
        raise RuntimeError("请先运行 node offline.mjs 更新离线播放器。")
    title = f"《木头剑》  G001  ·  余杭客栈卧房  ·  试剪 01\n\n{doc['duration']:.2f} 秒，22 镜。静帧、对白、配乐及动作音均供内部试片。造型和改编未定案。\n"
    guide = title + """
请先完整解压，双击「木头剑_双击播放.html」，建议使用 Chrome 或 Edge。无需联网。
点画面播放或暂停。用下方数字定位到镜头，右下角可切换器乐与游戏配乐、开关字幕或全屏。
退出全屏后点「写本镜意见」。一镜内的不同画面可以分别写意见，点已写时码可回看。
关页或刷新前要点「导出意见」，意见不会自动发送。

镜头表按试剪时间列出每一次画面切换，对应另一个高清图包内的文件。第 13 镜切回同一张图。
对白字幕及两版混音均采用试剪时码。文字稿是本场改编。排练板保留动作起收共 124 秒，与试剪计时不同。
"""
    pack("G001-review", {
        "先读我.txt": guide.encode(BOM),
        "木头剑_双击播放.html": cut,
        "镜头表.csv": table,
        "木头剑.md": EPISODE / "木头剑.md",
        "木头剑_试剪字幕.vtt": TRIAL / "dialogue.vtt",
        "声音/木头剑_器乐混音.m4a": TRIAL / "mix.m4a",
        "声音/木头剑_游戏配乐混音.m4a": TRIAL / "game.m4a",
        "22镜排练板_含起收124秒.png": EPISODE / "scenes/s1/board/scene_board.png",
    }, 1)
    guide = title + """
分镜 30 张，人物定妆 2 张、三视图合版 2 张、正侧背单图 6 张，空景 4 张。共 44 张 PNG。
镜头表以试剪为准，按入点列出 31 次显示。第 13 镜先看人、切到手、再回到同一张人物画面。
本包中的图为试拍设计。实机游戏原件及采集证据仍归游戏素材库管理。
"""
    pack("G001-stills", {"先读我.txt": guide.encode(BOM), "镜头表.csv": table, **images}, 44)


if __name__ == "__main__":
    main()
