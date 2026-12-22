from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

from photo_data_v5 import centered, font

SB = Path(__file__).resolve().parent
W, H = 1672, 941
WHITE = (242, 245, 245, 255)
MUTED = (178, 193, 202, 255)
AMBER = (245, 181, 88, 255)
BLUE = (103, 190, 220, 255)
DARK = (12, 22, 31, 255)
PANEL = (22, 38, 49, 255)


def canvas():
    image = Image.new("RGBA", (W, H), DARK)
    draw = ImageDraw.Draw(image)
    for y in range(H):
        c = int(18 * y / H)
        draw.line((0, y, W, y), fill=(10 + c // 3, 20 + c // 2, 29 + c, 255))
    return image, draw


def label(draw, xy, text, lang, size=28, color=WHITE, bold=False):
    draw.text(xy, text, font=font(lang, size, bold), fill=color)


def panel(draw, box, title, lang):
    draw.rounded_rectangle(box, radius=30, fill=PANEL, outline=(68, 91, 104, 255), width=2)
    x1, y1, x2, _ = box
    centered(draw, ((x1 + x2) / 2, y1 + 32), title, font(lang, 34, True), WHITE)


def arrow(draw, start, end, color=AMBER, width=5):
    x1, y1 = start
    x2, y2 = end
    draw.line((x1, y1, x2 - 18, y2), fill=color, width=width)
    draw.polygon(((x2 - 20, y2 - 11), (x2, y2), (x2 - 20, y2 + 11)), fill=color)


def draw_switch(draw, x, y, on, lang):
    draw.ellipse((x - 72, y - 10, x - 52, y + 10), fill=WHITE)
    draw.ellipse((x + 52, y - 10, x + 72, y + 10), fill=WHITE)
    if on:
        draw.line((x - 54, y, x + 54, y), fill=BLUE, width=10)
    else:
        draw.line((x - 54, y, x + 45, y - 48), fill=AMBER, width=10)
    text = ("开" if on else "关") if lang == "zh" else ("ON" if on else "OFF")
    centered(draw, (x, y + 30), text, font(lang, 24, True), BLUE if on else AMBER)


def draw_lamp(draw, x, y, on=True):
    color = AMBER if on else MUTED
    draw.ellipse((x - 42, y - 54, x + 42, y + 30), fill=(*color[:3], 45), outline=color, width=5)
    draw.arc((x - 22, y + 12, x + 22, y + 58), 0, 180, fill=color, width=5)
    draw.line((x - 20, y + 45, x + 20, y + 45), fill=color, width=5)
    if on:
        for dx, dy in ((-70, -40), (70, -40), (-80, 20), (80, 20), (0, -85)):
            draw.line((x + dx * .75, y + dy * .75, x + dx, y + dy), fill=AMBER, width=4)


def render_static(lang):
    image, draw = canvas()
    title = "不碰到，也能产生影响" if lang == "zh" else "Influence without touching"
    centered(draw, (W / 2, 58), title, font(lang, 48, True), WHITE)
    left = "静电吸起纸屑" if lang == "zh" else "Static lifts paper"
    right = "外部电压改变电子分布" if lang == "zh" else "Voltage changes electron distribution"
    panel(draw, (70, 165, 760, 755), left, lang)
    panel(draw, (900, 165, 1602, 755), right, lang)

    draw.ellipse((270, 280, 530, 555), fill=(67, 117, 153, 255), outline=BLUE, width=4)
    draw.polygon(((390, 552), (412, 552), (402, 580)), fill=BLUE)
    draw.arc((385, 565, 470, 710), 110, 240, fill=MUTED, width=3)
    for x, y, angle in ((190, 340, 0), (590, 365, 0), (215, 470, 0), (565, 490, 0)):
        draw.line((x - 15, y + 10, x + 15, y - 10), fill=AMBER, width=4)
    for x, y in ((225, 650), (330, 620), (445, 660), (550, 625)):
        draw.polygon(((x - 22, y + 12), (x + 20, y + 5), (x + 12, y - 15)), fill=WHITE)
        arrow(draw, (x, y - 30), (x, y - 85), AMBER, 3)

    for y in (350, 460, 570):
        draw.rounded_rectangle((1030, y - 32, 1480, y + 32), radius=25, fill=(94, 111, 120, 255), outline=WHITE, width=2)
    draw.rounded_rectangle((990, 275, 1520, 660), radius=65, outline=BLUE, width=8)
    for x, y in ((1100, 348), (1160, 458), (1225, 350), (1300, 460), (1380, 570), (1430, 350), (1250, 570), (1340, 350)):
        draw.ellipse((x - 8, y - 8, x + 8, y + 8), fill=AMBER)
    label(draw, (1000, 680), "难走  →  好走" if lang == "zh" else "Hard to pass  ->  easier to pass", lang, 28, BLUE, True)

    note = ("类比只说明隔空作用；器件里变的是电子通过的难易" if lang == "zh"
            else "The analogy is remote influence; the device changes how easily electrons pass")
    centered(draw, (W / 2, 825), note, font(lang, 28), MUTED)
    image.convert("RGB").save(SB / f"frames/static_influence_v6_{lang}.png")


def render_rules(lang):
    image, draw = canvas()
    title = "同样的开关，不同的规则" if lang == "zh" else "Same switches, different rules"
    centered(draw, (W / 2, 55), title, font(lang, 48, True), WHITE)
    left = "两个都开，灯才亮" if lang == "zh" else "Both ON: light on"
    right = "任意一个开，灯就亮" if lang == "zh" else "Either one ON: light on"
    panel(draw, (65, 160, 800, 750), left, lang)
    panel(draw, (872, 160, 1607, 750), right, lang)

    draw.line((140, 420, 225, 420), fill=BLUE, width=8)
    draw_switch(draw, 310, 420, True, lang)
    draw.line((382, 420, 445, 420), fill=BLUE, width=8)
    draw_switch(draw, 530, 420, True, lang)
    draw.line((602, 420, 675, 420), fill=BLUE, width=8)
    draw_lamp(draw, 700, 420)
    centered(draw, (432, 600), "开 + 开 = 灯亮" if lang == "zh" else "ON + ON = light", font(lang, 34, True), AMBER)

    draw.line((940, 455, 1010, 455), fill=BLUE, width=8)
    draw.line((1010, 350, 1010, 550), fill=BLUE, width=8)
    draw.line((1010, 350, 1080, 350), fill=BLUE, width=8)
    draw.line((1010, 550, 1080, 550), fill=MUTED, width=8)
    draw_switch(draw, 1165, 350, True, lang)
    draw_switch(draw, 1165, 550, False, lang)
    draw.line((1237, 350, 1320, 350), fill=BLUE, width=8)
    draw.line((1237, 550, 1320, 550), fill=MUTED, width=8)
    draw.line((1320, 350, 1320, 455), fill=BLUE, width=8)
    draw.line((1320, 550, 1320, 455), fill=MUTED, width=8)
    draw.line((1320, 455, 1420, 455), fill=BLUE, width=8)
    draw_lamp(draw, 1480, 455)
    centered(draw, (1238, 630), "开 + 关 = 灯亮" if lang == "zh" else "ON + OFF = light", font(lang, 34, True), AMBER)

    note = ("规则示意，不是完整晶体管电路" if lang == "zh" else "Rule illustration, not a complete transistor circuit")
    centered(draw, (W / 2, 820), note, font(lang, 27), MUTED)
    image.convert("RGB").save(SB / f"frames/switch_rules_v6_{lang}.png")


def render_photo_rule(lang):
    image, draw = canvas()
    title = "输入状态，经过规则，得到结果" if lang == "zh" else "Inputs, a rule, then a result"
    centered(draw, (W / 2, 48), title, font(lang, 46, True), WHITE)
    items = [
        ((65, 155, 395, 385), "照片太暗" if lang == "zh" else "Photo too dark", "开" if lang == "zh" else "ON"),
        ((435, 155, 765, 385), "夜景模式开着" if lang == "zh" else "Night mode on", "开" if lang == "zh" else "ON"),
        ((835, 155, 1165, 385), "两个都开" if lang == "zh" else "Both ON", "才输出" if lang == "zh" else "Only then"),
        ((1235, 155, 1605, 385), "提亮" if lang == "zh" else "Brighten", "开" if lang == "zh" else "ON"),
    ]
    for box, top, bottom in items:
        draw.rounded_rectangle(box, radius=26, fill=PANEL, outline=BLUE, width=3)
        x1, y1, x2, y2 = box
        centered(draw, ((x1 + x2) / 2, y1 + 48), top, font(lang, 31, True), WHITE)
        centered(draw, ((x1 + x2) / 2, y1 + 130), bottom, font(lang, 42, True), AMBER)
    for x in (410, 810, 1210):
        arrow(draw, (x - 10, 270), (x + 10, 270), AMBER, 4)

    source = Image.open(SB / "frames/public_pixels_v4.png").convert("RGB")
    photo = ImageOps.fit(source.crop((960, 70, 1490, 480)), (560, 300))
    dark = ImageEnhance.Brightness(photo).enhance(0.3)
    image.paste(dark, (140, 510))
    image.paste(photo, (972, 510))
    draw = ImageDraw.Draw(image)
    centered(draw, (420, 455), "输入照片" if lang == "zh" else "Input photo", font(lang, 30, True), MUTED)
    centered(draw, (1252, 455), "输出照片" if lang == "zh" else "Output photo", font(lang, 30, True), WHITE)
    arrow(draw, (790, 660), (882, 660), AMBER, 6)
    note = ("简化规则示例；真实照片处理还包含更多步骤" if lang == "zh"
            else "Simplified rule; real photo processing includes many more steps")
    centered(draw, (W / 2, 850), note, font(lang, 27), MUTED)
    image.convert("RGB").save(SB / f"frames/photo_rule_v6_{lang}.png")


if __name__ == "__main__":
    for language in ("zh", "en"):
        render_static(language)
        render_rules(language)
        render_photo_rule(language)
