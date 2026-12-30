from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent

for lang, count in (("zh", 32), ("en", 45)):
    for start in range(1, count + 1, 8):
        indices = list(range(start, min(start + 8, count + 1)))
        sheet = Image.new("RGB", (1200, 1000), "#101010")
        draw = ImageDraw.Draw(sheet)
        for position, index in enumerate(indices):
            image = Image.open(ROOT / lang / "cues" / f"cue_{index:02d}.png").convert("RGB")
            crop = image.crop((0, 780, 600, 1000))
            x = (position % 2) * 600
            y = (position // 2) * 250
            draw.text((x + 8, y + 5), f"{lang} cue {index:02d}", fill="white")
            sheet.paste(crop, (x, y + 30))
        sheet.save(ROOT / lang / f"subtitle_sheet_{start:02d}.jpg", quality=92)
