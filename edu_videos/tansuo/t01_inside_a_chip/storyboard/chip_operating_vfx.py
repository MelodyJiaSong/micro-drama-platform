"""本地程序化芯片运作镜头；冷白蓝是信号变化，琥珀点是电子漂移。"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from photo_data_v5 import font

SB = Path(__file__).resolve().parent
OUT = SB / "vfx"
W, H = 1280, 720
SW, SH = 1408, 792
FPS, SECONDS = 24, 8
BLUE = (112, 211, 244)
AMBER = (245, 181, 88)
WHITE = (238, 246, 249)
MUTED = (155, 177, 190)

PATHS = [
    [(70, 610), (280, 610), (280, 450), (560, 450), (560, 265), (920, 265), (920, 120)],
    [(180, 700), (410, 700), (410, 535), (760, 535), (760, 360), (1130, 360), (1130, 185), (1340, 185)],
    [(40, 325), (235, 325), (235, 180), (610, 180), (610, 350), (920, 350), (920, 535), (1270, 535)],
    [(360, 720), (360, 625), (690, 625), (690, 455), (1060, 455), (1060, 265), (1330, 265)],
    [(80, 95), (350, 95), (350, 260), (560, 260)],
    [(750, 80), (750, 260), (1060, 260)],
]


def path_point(points: list[tuple[int, int]], progress: float) -> tuple[float, float]:
    lengths = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
    distance = max(0.0, min(1.0, progress)) * sum(lengths)
    for a, b, length in zip(points, points[1:], lengths):
        if distance <= length:
            ratio = distance / max(length, 1)
            return a[0] + (b[0] - a[0]) * ratio, a[1] + (b[1] - a[1]) * ratio
        distance -= length
    return points[-1]


def base_scene() -> Image.Image:
    image = Image.new("RGB", (SW, SH))
    draw = ImageDraw.Draw(image)
    for y in range(SH):
        draw.line((0, y, SW, y), fill=(5 + y // 150, 12 + y // 110, 21 + y // 80))
    for layer, y in enumerate((120, 265, 450, 610)):
        draw.rounded_rectangle((28, y - 31, SW - 28, y + 31), radius=18,
                               fill=(18 + layer * 2, 34 + layer * 2, 47 + layer * 2), outline=(60, 81, 94), width=2)
        draw.line((40, y + 25, SW - 40, y + 25), fill=(102, 77, 52), width=3)
    for x, y1, y2 in ((280, 450, 610), (560, 265, 450), (920, 265, 450), (760, 360, 535), (1060, 265, 455), (350, 95, 260)):
        draw.rounded_rectangle((x - 13, y1, x + 13, y2), radius=8, fill=(69, 82, 88), outline=(157, 128, 91), width=2)
    for path in PATHS:
        draw.line(path, fill=(49, 78, 94), width=15, joint="curve")
        draw.line(path, fill=(125, 100, 72), width=3, joint="curve")
        for x, y in path:
            draw.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(78, 111, 128), outline=(166, 190, 199), width=1)
    return image


def render_frame(base: Image.Image, t: float, lang: str) -> Image.Image:
    scene = base.copy()
    glow = Image.new("RGB", (SW, SH))
    core = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    gd, cd = ImageDraw.Draw(glow), ImageDraw.Draw(core)
    for index, path in enumerate(PATHS):
        progress = ((t - index * 0.32) % 3.6) / 3.6
        for step in range(22, -1, -1):
            q = progress - step * 0.006
            if q < 0:
                continue
            x, y = path_point(path, q)
            strength = 1 - step / 23
            gd.ellipse((x - 13, y - 13, x + 13, y + 13), fill=tuple(int(c * strength * .55) for c in BLUE))
            if step < 5:
                cd.ellipse((x - 4, y - 4, x + 4, y + 4), fill=tuple(int(150 + 105 * strength) for _ in range(3)))
        if 0.12 < progress < 0.92:
            x, y = path_point(path, progress)
            cd.ellipse((x - 6, y - 6, x + 6, y + 6), fill=WHITE)
    ed = ImageDraw.Draw(scene)
    for index in range(44):
        path = PATHS[index % len(PATHS)]
        q = (index * .173 + t * .009) % 1
        x, y = path_point(path, q)
        x += math.sin(t * .9 + index) * 3
        y += math.cos(t * .7 + index) * 3
        ed.ellipse((x - 2, y - 2, x + 2, y + 2), fill=AMBER)
    scene = Image.blend(scene, Image.new("RGB", (SW, SH), (32, 100, 130)), .03)
    scene = Image.fromarray(np.clip(np.asarray(scene, dtype=np.float32)
                                    + np.asarray(glow.filter(ImageFilter.GaussianBlur(13)), dtype=np.float32) * 1.35
                                    + np.asarray(glow.filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) * .65,
                                    0, 255).astype(np.uint8))
    scene = Image.alpha_composite(scene.convert("RGBA"), core)
    zoom = 1 + .035 * t / SECONDS
    cw, ch = SW / zoom, SH / zoom
    left = (SW - cw) / 2 + math.sin(t * .25) * 10
    top = (SH - ch) / 2 - t * 1.2
    frame = scene.crop((left, top, left + cw, top + ch)).resize((W, H), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(frame)
    draw.rounded_rectangle((32, 28, 570 if lang == "zh" else 670, 93), radius=16, fill=(5, 15, 25, 210))
    title = "芯片正在工作" if lang == "zh" else "Inside a working chip"
    subtitle = "多层线路 · 信号接力 · 局部电子漂移" if lang == "zh" else "Layered wiring · signal propagation · local electron drift"
    draw.text((55, 38), title, font=font(lang, 30, True), fill=WHITE)
    draw.text((55, 99), subtitle, font=font(lang, 18), fill=MUTED)
    draw.rounded_rectangle((30, 641, 1250, 697), radius=14, fill=(5, 15, 25))
    legend = ("冷白蓝：信号变化（示意）     琥珀：电子漂移（示意）     结构保持不动" if lang == "zh"
              else "Blue-white: signal change (illustration)     Amber: electron drift (illustration)     Structures stay fixed")
    draw.text((53, 655), legend, font=font(lang, 18), fill=MUTED)
    return frame.convert("RGB")


def fingerprint() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def build(lang: str) -> None:
    output = OUT / f"chip_operating_{lang}.mp4"
    receipt = output.with_suffix(".json")
    if output.is_file() and receipt.is_file() and json.loads(receipt.read_text(encoding="utf-8")).get("source_sha256") == fingerprint():
        print(f"复用 {output}", flush=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    base = base_scene()
    poster = render_frame(base, 3.2, lang)
    poster.save(OUT / f"chip_operating_{lang}.png")
    temporary = OUT / f"chip_operating_{lang}.partial.mp4"
    process = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporary),
    ], stdin=subprocess.PIPE)
    assert process.stdin is not None
    with process.stdin:
        for index in range(FPS * SECONDS):
            process.stdin.write(render_frame(base, index / FPS, lang).tobytes())
            if index % 48 == 0:
                print(f"{lang} {index}/{FPS * SECONDS}", flush=True)
    if process.wait() != 0:
        raise RuntimeError(f"ffmpeg 未能生成 {lang}")
    temporary.replace(output)
    receipt.write_text(json.dumps({
        "source": "storyboard/chip_operating_vfx.py", "source_sha256": fingerprint(), "language": lang,
        "duration": SECONDS, "fps": FPS, "width": W, "height": H,
        "video": output.name, "poster": poster.filename if hasattr(poster, "filename") else f"chip_operating_{lang}.png",
        "video_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "signal_color": "cold white-blue: voltage/signal change illustration, not electrons or visible photons",
        "electron_color": "amber: slow local drift illustration", "external_generation": False,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"完成 {output}", flush=True)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
