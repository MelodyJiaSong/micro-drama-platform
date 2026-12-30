"""Replace V17's fifteen generated day markers with exactly fourteen deterministic markers."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[5]
SB = ROOT / "ai_videos/edu_videos/tansuo/t21_h_pylori/storyboard"
SOURCE = SB / "keyframes/V17_v1.png"
OUT = SB / "keyframes/V17_v3.png"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    bgr = cv2.imread(str(SOURCE), cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(SOURCE)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    roi = gray[690:820, 340:1620]
    circles = cv2.HoughCircles(roi, cv2.HOUGH_GRADIENT, dp=1.0, minDist=65, param1=90, param2=23, minRadius=22, maxRadius=38)
    if circles is None:
        raise RuntimeError("没有识别到原日格")
    found = sorted([(float(x + 340), float(y + 690), float(r)) for x, y, r in circles[0]], key=lambda v: v[0])
    if len(found) != 15:
        raise RuntimeError(f"原图应识别15格，实际{len(found)}：{found}")
    mask = np.zeros(gray.shape, dtype=np.uint8)
    for x, y, r in found:
        cv2.circle(mask, (round(x), round(y)), round(r + 8), 255, -1)
    y = int(round(np.median([c[1] for c in found])))
    x0, x1 = int(round(found[0][0])), int(round(found[-1][0]))
    cv2.line(mask, (x0 - 12, y), (x1 + 12, y), 255, 18)
    repaired = cv2.inpaint(bgr, mask, 7, cv2.INPAINT_TELEA)
    base = Image.fromarray(cv2.cvtColor(repaired, cv2.COLOR_BGR2RGB)).convert("RGBA")
    centers = [(round(x0 + i * (x1 - x0) / 13), y) for i in range(14)]
    radius = int(round(np.median([c[2] for c in found])))
    glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.line([(x0 - 4, y), (x1 + 4, y)], fill=(255, 213, 157, 180), width=12)
    for cx, cy in centers:
        gd.ellipse((cx - radius - 3, cy - radius - 3, cx + radius + 3, cy + radius + 3), outline=(255, 218, 169, 220), width=8)
    glow = glow.filter(ImageFilter.GaussianBlur(8))
    base = Image.alpha_composite(base, glow)
    core = Image.new("RGBA", base.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(core)
    cd.line([(x0, y), (x1, y)], fill=(255, 240, 211, 235), width=4)
    for cx, cy in centers:
        cd.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(203, 195, 181, 95), outline=(255, 242, 218, 245), width=3)
    result = Image.alpha_composite(base, core).convert("RGB")
    result.save(OUT)
    report = {
        "source": str(SOURCE.relative_to(ROOT)),
        "source_sha256": sha(SOURCE),
        "output": str(OUT.relative_to(ROOT)),
        "output_sha256": sha(OUT),
        "detected_original_count": len(found),
        "new_count": len(centers),
        "centers": centers,
        "radius": radius,
        "method": "OpenCV HoughCircles + inpaint + deterministic Pillow redraw",
    }
    (TOPIC := ROOT / "ai_videos/edu_videos/tansuo/t21_h_pylori/reviews/v17_days_fix.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"original": len(found), "new": len(centers), "output": str(OUT)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
