from __future__ import annotations

import hashlib
import json
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("edu_videos/redian_xiangying/2026-11-30/03_production/t07_shenzhou23_return")
WORK = Path(__file__).resolve().parent
EXPECTED = {
    "zh": ("t07_shenzhou23_return.mp4", "59112d386001faf357a5d99f1684a178e433fbd532c7c45a283c5ce434d1f376", 86, 38),
    "en": ("t07_shenzhou23_return.en.mp4", "ad4a0566860bae1d614e62504749c4be2f2bd5d699284f43a15520437f982bb3", 89, 39),
}
TARGETS = {
    "zh": [("s1_mid", 5.5), ("s2_real_fit", 18.5), ("s3_photo_start", 26.35), ("s3_photo_end", 28.97), ("s3_real_start", 29.10), ("s3_real_fit", 32.0), ("s4_start", 38.35), ("s4_l04_mid", 43.174), ("s4_l04_end", 48.90), ("s4_to_s5_gap", 49.50), ("s5_start", 50.35), ("s6_real_fit", 68.5), ("s7_real_end", 83.90), ("s7_endcard_start", 84.10), ("s7_endcard", 85.0)],
    "en": [("s1_mid", 5.5), ("s2_real_fit", 18.5), ("s3_photo_start", 26.10), ("s3_photo_end", 28.97), ("s3_real_start", 29.10), ("s3_real_fit", 32.5), ("s4_mid", 46.0), ("s5_mid", 58.5), ("s6_real_fit", 69.5), ("s7_real_fit", 81.0), ("s7_real_end", 86.90), ("s7_endcard_start", 87.10), ("s7_endcard", 88.0)],
}


def sheet(items: list[tuple[str, Image.Image]], output: Path, cell: tuple[int, int], image_size: tuple[int, int], cols: int, rows: int) -> None:
    canvas = Image.new("RGB", (cell[0] * cols, cell[1] * rows), "#050b14")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=18)
    for index, (label, image) in enumerate(items):
        x = (index % cols) * cell[0]
        y = (index // cols) * cell[1]
        draw.text((x + 8, y + 5), label, fill="white", font=font)
        canvas.paste(image.resize(image_size, Image.Resampling.LANCZOS), (x + 10, y + 30))
    canvas.save(output, quality=94)


def main() -> None:
    manifest = {}
    for lang, (name, expected_sha, duration, s4_start) in EXPECTED.items():
        video = ROOT / "final" / name
        actual_sha = hashlib.sha256(video.read_bytes()).hexdigest()
        assert actual_sha == expected_sha
        target_dir = WORK / "targeted" / lang
        target_dir.mkdir(parents=True, exist_ok=True)
        cap = cv2.VideoCapture(str(video))
        assert cap.isOpened()
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        assert fps == 30 and frame_count == duration * 30
        target_records = []
        target_images = []
        for label, target in TARGETS[lang]:
            frame_index = round(target * fps)
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
            ok, frame = cap.read()
            assert ok
            path = target_dir / f"{label}_f{frame_index:04d}.png"
            cv2.imwrite(str(path), frame)
            record = {"label": label, "target": target, "frame": frame_index, "actual": frame_index / fps, "path": path.relative_to(WORK).as_posix()}
            target_records.append(record)
            image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            target_images.append((f"{label} | {frame_index / fps:.3f}s", image))
        for start in range(0, len(target_images), 9):
            sheet(target_images[start:start + 9], WORK / f"{lang}_targeted_sheet_{start // 9 + 1:02d}.jpg", (380, 680), (360, 640), 3, 3)
        cap.set(cv2.CAP_PROP_POS_FRAMES, s4_start * 30)
        s4_frames = duration * 0 + (12 if lang == "zh" else 14) * 30
        sheet_paths = []
        for page in range((s4_frames + 29) // 30):
            items = []
            for offset in range(30):
                absolute_index = page * 30 + offset
                if absolute_index >= s4_frames:
                    break
                ok, frame = cap.read()
                assert ok
                image = Image.fromarray(cv2.cvtColor(frame[100:1260, 20:1060], cv2.COLOR_BGR2RGB))
                items.append((f"f{s4_start * 30 + absolute_index} | {s4_start + absolute_index / 30:.3f}s", image))
            path = WORK / f"{lang}_s4_every_frame_{page + 1:02d}.jpg"
            sheet(items, path, (280, 325), (260, 290), 5, 6)
            sheet_paths.append(path.name)
        cap.release()
        manifest[lang] = {"video_sha256": actual_sha, "fps": fps, "frames": frame_count, "targets": target_records, "s4_start": s4_start, "s4_frames": s4_frames, "s4_sheets": sheet_paths}
    (WORK / "review_frames_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({lang: {"targets": len(value["targets"]), "s4_frames": value["s4_frames"], "s4_sheets": len(value["s4_sheets"])} for lang, value in manifest.items()}))


if __name__ == "__main__":
    main()
