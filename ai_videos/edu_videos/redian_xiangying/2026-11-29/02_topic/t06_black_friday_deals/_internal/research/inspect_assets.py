from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import fitz
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "_internal" / "research"
FRAMES = RESEARCH / "frames"
FRAMES.mkdir(parents=True, exist_ok=True)
results: list[dict[str, object]] = []

for path in sorted((ROOT / "assets" / "source").glob("*/*")):
    if not path.is_file():
        continue
    relative = str(path.relative_to(ROOT)).replace("\\", "/")
    item: dict[str, object] = {
        "local": relative,
        "bytes": path.stat().st_size,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
    suffix = path.suffix.lower()
    if suffix == ".mp4":
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
        metadata = json.loads(probe.stdout)
        item["ffprobe"] = metadata
        decoded = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        item["full_decode_returncode"] = decoded.returncode
        item["full_decode_stderr"] = decoded.stderr
        duration = float(metadata["format"]["duration"])
        sheet = Image.new("RGB", (960, 1080), "white")
        draw = ImageDraw.Draw(sheet)
        for index, fraction in enumerate((0.02, 0.20, 0.40, 0.60, 0.80, 0.95)):
            seconds = duration * fraction
            frame_path = FRAMES / f"{path.stem}_{index}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(seconds), "-i", str(path), "-frames:v", "1", str(frame_path)], check=True)
            frame = Image.open(frame_path).convert("RGB")
            frame.thumbnail((480, 500))
            x = (index % 2) * 480
            y = (index // 2) * 360
            sheet.paste(frame, (x, y))
            draw.text((x + 8, y + 330), f"{seconds:.1f}s", fill="black")
        sheet_path = FRAMES / f"{path.stem}_contact.jpg"
        sheet.save(sheet_path, quality=90)
        item["contact_sheet"] = str(sheet_path.relative_to(ROOT)).replace("\\", "/")
    elif suffix == ".pdf":
        document = fitz.open(path)
        text = "\n".join(page.get_text() for page in document)
        item["pages"] = len(document)
        item["text_characters"] = len(text)
        item["text_sample"] = text[:1000]
        item["access_denied"] = "Access Denied" in text[:2000]
        page = document[0]
        pixmap = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
        preview = FRAMES / f"{path.stem}_page1.png"
        pixmap.save(preview)
        item["page1_preview"] = str(preview.relative_to(ROOT)).replace("\\", "/")
        item["page1_size"] = [pixmap.width, pixmap.height]
    elif suffix in {".png", ".jpg", ".jpeg"}:
        with Image.open(path) as image:
            item["width"], item["height"] = image.size
            item["format"] = image.format
            image.verify()
    results.append(item)

(RESEARCH / "inspection.json").write_text(json.dumps({"results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps([{key: value for key, value in item.items() if key not in {"ffprobe", "text_sample"}} for item in results], ensure_ascii=False, indent=2))
