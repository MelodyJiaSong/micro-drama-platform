from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[6]
OUT = Path(__file__).resolve().parent / "measurement_overlay.png"
image = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
draw = ImageDraw.Draw(image)
font_cn = ImageFont.truetype(str(ROOT / ".cache/fonts/misans/MiSans-Regular.ttf"), 22)
font_num = ImageFont.truetype(str(ROOT / ".cache/fonts/inter/Inter-700.ttf"), 48)
amber = (244, 184, 106, 255)
white = (238, 247, 250, 255)
draw.line((990, 260, 1130, 260), fill=white, width=3)
draw.line((990, 450, 1130, 450), fill=white, width=3)
draw.line((1130, 260, 1130, 450), fill=amber, width=5)
draw.polygon([(1130, 246), (1119, 268), (1141, 268)], fill=amber)
draw.polygon([(1130, 464), (1119, 442), (1141, 442)], fill=amber)
draw.rounded_rectangle((1150, 300, 1260, 370), radius=10, fill=(10, 24, 34, 205))
draw.text((1160, 307), "6", font=font_num, fill=amber)
draw.text((1200, 322), "nm", font=font_cn, fill=amber)
draw.rounded_rectangle((972, 480, 1228, 520), radius=8, fill=(10, 24, 34, 190))
draw.text((985, 486), "模型中的硅片厚度", font=font_cn, fill=white)
image.save(OUT)
print(OUT)
