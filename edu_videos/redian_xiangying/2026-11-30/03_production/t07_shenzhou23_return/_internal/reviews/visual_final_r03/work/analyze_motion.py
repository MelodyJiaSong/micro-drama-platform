from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
VIDEO = Path("edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return/final/t07_shenzhou23_return.mp4")
PAIRS = {"s1": (1.0, 9.0), "s2": (12.0, 25.0), "s3": (27.0, 29.0), "s3_group": (33.0, 37.0), "s6": (62.0, 70.0), "s7": (73.0, 83.0)}


def frame_at(capture: cv2.VideoCapture, seconds: float, key: str) -> np.ndarray:
    capture.set(cv2.CAP_PROP_POS_MSEC, seconds * 1000)
    ok, frame = capture.read()
    if not ok:
        raise RuntimeError(f"Cannot read {seconds}")
    if key == "s1":
        return frame[460:800, 0:1080]
    return frame[140:1220, 60:1020]


def main() -> None:
    capture = cv2.VideoCapture(str(VIDEO))
    results = {}
    for key, (start, end) in PAIRS.items():
        first = frame_at(capture, start, key)
        second = frame_at(capture, end, key)
        gray_first = cv2.cvtColor(first, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        gray_second = cv2.cvtColor(second, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        warp = np.eye(2, 3, dtype=np.float32)
        criteria = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
        correlation, warp = cv2.findTransformECC(gray_first, gray_second, warp, cv2.MOTION_AFFINE, criteria, None, 5)
        aligned = cv2.warpAffine(second, warp, (second.shape[1], second.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        before = cv2.absdiff(first, second)
        after = cv2.absdiff(first, aligned)
        heat = cv2.applyColorMap(cv2.cvtColor(after, cv2.COLOR_BGR2GRAY) * 5, cv2.COLORMAP_JET)
        combined = np.concatenate([first, aligned, heat], axis=1)
        combined = cv2.resize(combined, (1440, 540), interpolation=cv2.INTER_AREA)
        image = Image.fromarray(cv2.cvtColor(combined, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default(size=20)
        for x, text in ((10, f"{key} {start:.1f}s"), (490, f"{key} {end:.1f}s aligned"), (970, "aligned residual x5")):
            draw.rectangle((x, 10, x + 400, 42), fill="black")
            draw.text((x + 4, 14), text, fill="white", font=font)
        image.save(ROOT / f"motion_{key}.jpg", quality=92)
        results[key] = {
            "range": [start, end],
            "ecc_correlation": round(float(correlation), 6),
            "mean_abs_before": round(float(before.mean()), 4),
            "mean_abs_after_affine_alignment": round(float(after.mean()), 4),
            "p95_after": round(float(np.percentile(after, 95)), 4),
            "affine": warp.tolist(),
            "comparison": f"motion_{key}.jpg",
        }
    capture.release()
    (ROOT / "motion_analysis.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False))


if __name__ == "__main__":
    main()
