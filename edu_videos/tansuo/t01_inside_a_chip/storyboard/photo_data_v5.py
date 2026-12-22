from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
SB = Path(__file__).resolve().parent
SOURCE = SB / "frames/public_pixels_v4.png"
BITS = "10110100"


def font(lang: str, size: int, bold: bool = False):
    if lang == "zh":
        name = "MiSans-Semibold.ttf" if bold else "MiSans-Regular.ttf"
        path = ROOT / ".cache/fonts/misans" / name
    else:
        name = "Inter-600.ttf" if bold else "Inter-400.ttf"
        path = ROOT / ".cache/fonts/inter" / name
    return ImageFont.truetype(str(path), size)


def centered(draw, xy, text, face, fill):
    x, y = xy
    box = draw.textbbox((0, 0), text, font=face)
    draw.text((x - (box[2] - box[0]) / 2, y), text, font=face, fill=fill)


def arrow(draw, x, y, color):
    draw.line((x - 30, y, x + 24, y), fill=color, width=5)
    draw.polygon(((x + 24, y - 11), (x + 40, y), (x + 24, y + 11)), fill=color)


def render(lang: str) -> None:
    image = Image.open(SOURCE).convert("RGBA")
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rounded_rectangle((65, 642, 1607, 908), radius=28, fill=(12, 22, 31, 242), outline=(205, 157, 83, 255), width=3)
    white = (242, 245, 245, 255)
    muted = (178, 193, 202, 255)
    amber = (245, 181, 88, 255)
    blue = (103, 176, 205, 255)
    title = "一个小点的绿色分量" if lang == "zh" else "One pixel · green channel"
    labels = ("颜色", "数字", "开关状态") if lang == "zh" else ("Color", "Number", "Switch states")
    draw.text((105, 664), title, font=font(lang, 30, True), fill=white)
    for x, label in zip((285, 770, 1280), labels):
        centered(draw, (x, 720), label, font(lang, 27, True), muted)
    draw.ellipse((160, 772, 226, 838), fill=(76, 201, 113, 255))
    draw.text((250, 778), "180", font=font(lang, 52, True), fill=white)
    arrow(draw, 510, 806, amber)
    centered(draw, (770, 782), "1011 0100", font(lang, 52, True), fill=white)
    arrow(draw, 1000, 806, amber)
    for index, bit in enumerate(BITS):
        x = 1065 + index * 62
        active = bit == "1"
        color = amber if active else blue
        label = ("开" if active else "关") if lang == "zh" else ("ON" if active else "OFF")
        draw.rounded_rectangle((x, 772, x + 52, 842), radius=10, fill=(*color[:3], 48), outline=color, width=2)
        centered(draw, (x + 26, 779), bit, font(lang, 24, True), color)
        centered(draw, (x + 26, 809), label, font(lang, 18 if lang == "en" else 22, True), white)
    note = "1 = 开 · 0 = 关（信息表示示例）" if lang == "zh" else "1 = on · 0 = off (representation example)"
    draw.text((105, 862), note, font=font(lang, 22), fill=muted)
    result = Image.alpha_composite(image, overlay).convert("RGB")
    result.save(SB / f"frames/photo_data_v5_{lang}.png")


if __name__ == "__main__":
    render("zh")
    render("en")
