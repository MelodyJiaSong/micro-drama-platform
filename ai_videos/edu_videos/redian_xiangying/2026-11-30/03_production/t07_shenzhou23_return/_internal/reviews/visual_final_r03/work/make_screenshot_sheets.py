from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
CELL_W = 400
CELL_H = 700
COLS = 3
ROWS = 3


def make_sheet(items: list[tuple[str, Path]], output: Path) -> None:
    sheet = Image.new("RGB", (CELL_W * COLS, CELL_H * ROWS), "#050b14")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=20)
    for index, (label, path) in enumerate(items):
        x = (index % COLS) * CELL_W
        y = (index // COLS) * CELL_H
        draw.text((x + 12, y + 8), label, fill="white", font=font)
        with Image.open(path) as source:
            image = source.convert("RGB").resize((360, 600), Image.Resampling.LANCZOS)
        sheet.paste(image, (x + 20, y + 40))
    sheet.save(output)


def main() -> None:
    for lang in ("zh", "en"):
        summary = json.loads((ROOT / f"{lang}_playback_summary.json").read_text(encoding="utf-8"))
        cue_items = []
        for number, cue in summary["cue_screenshots"].items():
            label = f"cue {int(number):02d} | target {cue['target']:.3f}s | actual {cue['actual']:.3f}s"
            cue_items.append((label, ROOT / cue["path"]))
        for start in range(0, len(cue_items), COLS * ROWS):
            make_sheet(cue_items[start:start + COLS * ROWS], ROOT / f"{lang}_cues_sheet_{start // (COLS * ROWS) + 1:02d}.jpg")
        node_items = [(f"{key} | actual {node['actual']:.3f}s", ROOT / node["path"]) for key, node in summary["node_screenshots"].items()]
        make_sheet(node_items, ROOT / f"{lang}_nodes_sheet.jpg")


if __name__ == "__main__":
    main()
