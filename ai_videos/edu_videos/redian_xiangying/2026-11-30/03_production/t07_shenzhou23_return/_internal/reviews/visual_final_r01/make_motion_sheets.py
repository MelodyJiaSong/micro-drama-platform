from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
SCENES = {
    "s1": {"zh": range(1, 5), "en": range(1, 7)},
    "s2": {"zh": range(5, 11), "en": range(7, 14)},
    "s3": {"zh": range(11, 15), "en": range(14, 19)},
    "s4": {"zh": range(15, 20), "en": range(19, 28)},
    "s5": {"zh": range(20, 25), "en": range(28, 36)},
    "s6": {"zh": range(25, 30), "en": range(36, 42)},
    "s7": {"zh": range(30, 33), "en": range(42, 46)},
}


def pick(values, count=5):
    values = list(values)
    if len(values) <= count:
        return values
    return [values[round(index * (len(values) - 1) / (count - 1))] for index in range(count)]


for scene, languages in SCENES.items():
    sheet = Image.new("RGB", (1000, 736), "#101010")
    draw = ImageDraw.Draw(sheet)
    for row, lang in enumerate(("zh", "en")):
        indices = pick(languages[lang])
        y = row * 368
        draw.text((8, y + 5), f"{scene} {lang} cues {indices}", fill="white")
        for column, index in enumerate(indices):
            image = Image.open(ROOT / lang / "cues" / f"cue_{index:02d}.png").convert("RGB")
            image = image.resize((200, 333))
            sheet.paste(image, (column * 200, y + 35))
    sheet.save(ROOT / f"motion_{scene}.jpg", quality=92)
