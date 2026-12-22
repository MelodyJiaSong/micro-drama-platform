import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
OUT = TOPIC / "reviews/revision223"
OUT.mkdir(parents=True, exist_ok=True)
manifest = json.loads((TOPIC / "storyboard/image_prompts/v7/manifest.json").read_text(encoding="utf-8"))
entries = manifest["entries"]
font = ImageFont.load_default(size=24)
for sheet_index, start in enumerate((0, 17), 1):
    selected = entries[start:start + 17]
    sheet = Image.new("RGB", (4 * 420, 5 * 260), "#171b21")
    draw = ImageDraw.Draw(sheet)
    for index, entry in enumerate(selected):
        path = ROOT / entry.get("selected_output", entry["output"])
        image = Image.open(path).convert("RGB")
        image.thumbnail((400, 225))
        x = (index % 4) * 420 + 10
        y = (index // 4) * 260 + 10
        sheet.paste(image, (x, y))
        draw.text((x, y + 230), entry["shot"], fill="white", font=font)
    target = OUT / f"contact_sheet_{sheet_index}.jpg"
    sheet.save(target, quality=92)
    print(target)
