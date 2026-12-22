"""Render original scientific schematics; no generated or edited raster inputs."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
BG, INK, SI, OX, GATE, ELECTRON, FIELD = '#f8f5ed', '#203445', '#8c9eac', '#d3e7ed', '#38586b', '#bc650b', '#167bb2'


def render(state: str) -> None:
    im = Image.new('RGB', (1920, 1080), BG)
    d = ImageDraw.Draw(im)

    def text(x: int, y: int, value: str, size: int = 28, color: str = INK) -> None:
        d.text((x, y), value, font=ImageFont.truetype('C:/Windows/Fonts/simhei.ttf', size), fill=color)

    def arrow(a: tuple[int, int], b: tuple[int, int], color: str) -> None:
        d.line([a, b], fill=color, width=5)
        angle = math.atan2(b[1]-a[1], b[0]-a[0])
        d.polygon([b, (b[0]-18*math.cos(angle-.4), b[1]-18*math.sin(angle-.4)), (b[0]-18*math.cos(angle+.4), b[1]-18*math.sin(angle+.4))], fill=color)

    on = state != 'off'
    text(70, 40, {'off': '关：硅仍在，易导电通道未形成', 'on': '开：电子从源端补入，通过沟道', 'field': '控制：电场穿过绝缘层，电子留在硅内'}[state], 44)
    text(70, 110, '增强型 N 沟道 · 环绕栅纳米片示意 / Enhancement NMOS, GAA nanosheet', 30)
    text(70, 163, '先进结构示意，非桌面手机样品实测；几何与电荷不按比例', 29)
    text(70, 230, 'VGS = VG - VS（栅相对源）   ' + ('VGS > Vth' if on else 'VGS = 0 < Vth'), 33)
    text(70, 282, '始终保持 VDS = VD - VS > 0；源 S 接 0 V，漏 D 接正电源', 30)
    text(70, 340, '纵向剖面（切过一片硅）；剖面之外的栅相连', 25)
    d.rectangle((170, 480, 1260, 650), fill=SI)
    d.rectangle((170, 430, 300, 480), fill=ELECTRON)
    d.rectangle((1130, 430, 1260, 480), fill=ELECTRON)
    for box, color in [((430, 460, 1000, 480), OX), ((430, 650, 1000, 670), OX), ((430, 390, 1000, 460), GATE), ((430, 670, 1000, 740), GATE)]:
        d.rectangle(box, fill=color)
    text(160, 385, '源 S / 0 V', 26)
    text(1110, 385, '漏 D / +VD', 26)
    text(660, 406, '栅 G', 29, '#ffffff')
    text(660, 691, '栅 G', 29, '#ffffff')
    for x in list(range(190, 410, 35)) + list(range(1030, 1240, 35)) + (list(range(440, 1000, 35)) if on else []):
        for y in (505, 625):
            d.ellipse((x-5, y-5, x+5, y+5), fill=ELECTRON)
    text(480, 550, '连续的硅 / Silicon', 30)
    if on:
        arrow((240, 535), (380, 535), ELECTRON)
        arrow((1060, 535), (1210, 535), ELECTRON)
    if state == 'field':
        for x in (480, 600, 800, 930):
            arrow((x, 445), (x, 525), FIELD)
            arrow((x, 687), (x, 610), FIELD)
        text(70, 790, '蓝箭头 = 栅控制电场（由正栅指向硅）；电子受力方向相反', 27, FIELD)
    else:
        text(70, 790, '琥珀点 = 可动电子；电子净移动 S → D；约定电流方向相反', 27, ELECTRON)
    text(1370, 340, '沟道横截面', 29)
    d.rectangle((1380, 420, 1790, 730), fill=GATE)
    d.rectangle((1430, 470, 1740, 680), fill=OX)
    d.rectangle((1450, 490, 1720, 660), fill=SI)
    text(1510, 555, '硅', 34)
    if on:
        for x in range(1470, 1710, 40):
            for y in (510, 640):
                d.ellipse((x-5, y-5, x+5, y+5), fill=ELECTRON)
        for y in (550, 600):
            for x in (1470, 1700):
                d.ellipse((x-5, y-5, x+5, y+5), fill=ELECTRON)
    text(1360, 765, '栅 / 绝缘层 / 硅', 27)
    text(1360, 808, '四周贴合，没有空腔', 25)
    text(70, 855, '源端提供电子；栅不向沟道注入电子。外部电源与回路持续补充电荷。', 29)
    text(70, 908, '关态仍有微小源漏漏电；栅漏电也非绝对零，均不是本图主导电通路。', 28)
    text(70, 964, '图例：灰蓝=硅  浅蓝=绝缘层  深蓝=栅  琥珀=电子/接触；颜色为示意', 26)
    text(70, 1010, '静帧机制图 · 未展示实际开关速度、传播延迟或真实电子轨迹', 25)
    out = ROOT / 'frames' / f'mechanism_{state}_v3.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print(out)


def render_screen(state: str, lang: str) -> None:
    im = Image.new('RGB', (1920, 1080), BG)
    d = ImageDraw.Draw(im)
    zh = lang == 'zh'

    def text(x: int, y: int, value: str, size: int = 38, color: str = INK) -> None:
        d.text((x, y), value, font=ImageFont.truetype('C:/Windows/Fonts/simhei.ttf', size), fill=color)

    def arrow(a: tuple[int, int], b: tuple[int, int], color: str) -> None:
        d.line([a, b], fill=color, width=6)
        angle = math.atan2(b[1]-a[1], b[0]-a[0])
        d.polygon([b, (b[0]-20*math.cos(angle-.4), b[1]-20*math.sin(angle-.4)), (b[0]-20*math.cos(angle+.4), b[1]-20*math.sin(angle+.4))], fill=color)

    titles = {'off': ('关', 'OFF'), 'on': ('开', 'ON'), 'field': ('电场隔着绝缘层起作用', 'The electric field acts through the insulator'), 'thickness': ('这片硅有多薄？', 'How thin is this silicon sheet?')}
    text(110, 100, titles[state][0 if zh else 1], 48)
    thickness = state == 'thickness'
    if not thickness:
        text(110, 190, '两端电压保持' if zh else 'Voltage across the two ends stays applied', 32)
        text(110, 245, '增强型 N 沟道 · 栅压相对源极' if zh else 'Enhancement N-channel · gate voltage relative to source', 28)
    d.rectangle((300, 480, 1580, 650), fill=SI)
    if not thickness:
        d.rectangle((300, 430, 430, 480), fill=ELECTRON)
        d.rectangle((1450, 430, 1580, 480), fill=ELECTRON)
        for box, color in [((620, 455, 1260, 480), OX), ((620, 650, 1260, 675), OX), ((620, 365, 1260, 455), GATE), ((620, 675, 1260, 765), GATE)]:
            d.rectangle(box, fill=color)
        text(900, 385, '栅极' if zh else 'Gate', 36, '#ffffff')
        text(300, 365, '源 S · 0' if zh else 'Source S · 0', 30)
        text(1430, 365, '漏 D · +' if zh else 'Drain D · +', 30)
        text(1320, 270, '绝缘层' if zh else 'Insulator', 32)
        d.line([(1390, 320), (1300, 467), (1220, 467)], fill=INK, width=2)
        for x in list(range(330, 590, 45)) + list(range(1300, 1560, 45)) + (list(range(640, 1240, 45)) if state != 'off' else []):
            for y in (505, 625):
                d.ellipse((x-6, y-6, x+6, y+6), fill=ELECTRON)
        if state != 'off':
            arrow((350, 550), (530, 550), ELECTRON)
            arrow((1320, 550), (1510, 550), ELECTRON)
        if state == 'field':
            for x in (700, 1160):
                arrow((x, 435), (x, 530), FIELD)
                arrow((x, 695), (x, 600), FIELD)
            text(110, 865, '蓝：电场   琥珀：电子' if zh else 'Blue: electric field   Amber: electrons', 30)
        else:
            text(110, 865, '琥珀点：电子' if zh else 'Amber dots: electrons', 30)
    else:
        d.line([(1580, 480), (1740, 480)], fill=INK, width=2)
        d.line([(1580, 650), (1740, 650)], fill=INK, width=2)
        arrow((1680, 565), (1680, 480), INK)
        arrow((1680, 565), (1680, 650), INK)
        text(1720, 545, '6 nm', 40)
    text(890, 550, '硅' if zh else 'Silicon', 40)
    text(110, 970, '结构示意 · 非桌面样品实测' if zh else 'Structural schematic · not a measurement of the desk sample', 28)
    filename = f'nanosheet_thickness_screen_{lang}.png' if thickness else f'mechanism_{state}_screen_{lang}.png'
    im.save(ROOT / 'frames' / filename)
    print(ROOT / 'frames' / filename)


if __name__ == '__main__':
    for current in ('off', 'on', 'field'):
        render(current)
    for language in ('zh', 'en'):
        for current in ('off', 'on', 'field', 'thickness'):
            render_screen(current, language)
