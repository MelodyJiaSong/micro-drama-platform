"""芯片整集的本地动态机制、信息图、尺度转场与片尾，不用静帧冒充动作。"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from photo_data_v5 import centered, font

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[2]
OUT = TOPIC / "renders" / "review208" / "segments"
W, H, FPS = 1280, 720, 12
WHITE = (238, 246, 249)
MUTED = (154, 177, 190)
BLUE = (105, 205, 239)
AMBER = (245, 181, 88)
PANEL = (15, 29, 41)
LIVE = {"v6_01", "v6_02", "v6_03", "v6_24", "v6_28"}
PATHS = [
    [(50, 500), (280, 500), (280, 350), (560, 350), (560, 190), (920, 190), (920, 90)],
    [(170, 590), (410, 590), (410, 440), (760, 440), (760, 280), (1130, 280), (1130, 130), (1260, 130)],
    [(40, 250), (235, 250), (235, 130), (610, 130), (610, 280), (920, 280), (920, 440), (1230, 440)],
    [(360, 590), (360, 520), (690, 520), (690, 370), (1060, 370), (1060, 190), (1230, 190)],
]


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text(draw: ImageDraw.ImageDraw, xy: tuple[float, float], value: str, size: int = 24,
         color: tuple[int, int, int] = WHITE, bold: bool = False) -> None:
    draw.text(xy, value, font=font("zh", size, bold), fill=color)


def base(title: str, subtitle: str = "") -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(image)
    for y in range(H):
        draw.line((0, y, W, y), fill=(5 + y // 180, 12 + y // 130, 22 + y // 90))
    text(draw, (38, 26), title, 30, WHITE, True)
    if subtitle:
        text(draw, (40, 70), subtitle, 18, MUTED)
    text(draw, (1090, 30), "探索 · 芯片", 17, MUTED)
    return image, draw


def fit(path: Path, t: float, duration: float, zoom: float = 0.025) -> Image.Image:
    source = Image.open(path).convert("RGB")
    scale = max(1.0, 1 + zoom * t / max(duration, 0.001))
    width, height = int(W * scale), int(H * scale)
    image = ImageOps.fit(source, (width, height), Image.Resampling.LANCZOS)
    left = int((width - W) * (0.45 + 0.1 * math.sin(t * 0.3)))
    top = int((height - H) * 0.5)
    return image.crop((left, top, left + W, top + H))


def path_point(points: list[tuple[int, int]], progress: float) -> tuple[float, float]:
    lengths = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
    distance = max(0.0, min(1.0, progress)) * sum(lengths)
    for a, b, length in zip(points, points[1:], lengths):
        if distance <= length:
            ratio = distance / max(length, 1)
            return a[0] + (b[0] - a[0]) * ratio, a[1] + (b[1] - a[1]) * ratio
        distance -= length
    return points[-1]


def structure(shot: str, t: float, duration: float) -> Image.Image:
    titles = {"v6_05": "开关做在硅上", "v6_06": "沿同一连接向下", "v6_07": "找到一个开关",
              "v6_08": "交叉不等于接上", "v6_09": "真正连接要靠通孔", "v6_10": "沿通孔到达器件"}
    image, draw = base(titles[shot], "独立二维结构示意 · 不按实拍位置或人物表示导线")
    progress = min(1.0, t / max(duration * 0.8, 0.001))
    if shot in {"v6_05", "v6_06", "v6_10"}:
        layers = [(190, "金属互连", (127, 91, 52)), (315, "绝缘层", (61, 78, 88)), (440, "薄硅片", (86, 110, 124)), (555, "外部连接", (75, 68, 57))]
        for index, (y, label, color) in enumerate(layers):
            if shot == "v6_05" and progress < index * 0.16:
                continue
            draw.rounded_rectangle((190, y, 1040, y + 68), radius=15, fill=color, outline=(159, 174, 183), width=2)
            text(draw, (215, y + 18), label, 22, WHITE, True)
            for x in range(430, 1000, 90):
                if label == "金属互连":
                    draw.line((x, y + 12, x, y + 56), fill=(201, 155, 93), width=5)
        if shot == "v6_05":
            for index in range(3):
                q = (progress * 1.25 + index * 0.23) % 1
                x = 430 + q * 570
                draw.ellipse((x - 7, 216, x + 7, 230), fill=BLUE)
            text(draw, (190, 120), "封装、互连、绝缘、硅与外部连接依次出现", 22, AMBER)
        else:
            x = 720
            draw.line((x, 205, x, 590), fill=AMBER, width=9)
            for y in (258, 383, 508):
                draw.ellipse((x - 13, y - 13, x + 13, y + 13), fill=AMBER)
            y = 205 + progress * 370
            draw.ellipse((x - 12, y - 12, x + 12, y + 12), fill=WHITE)
            text(draw, (190, 120), "同一个通孔把不同金属层接到下方器件", 22, AMBER)
            draw.rounded_rectangle((800, 475, 990, 555), radius=14, outline=BLUE, width=4)
            text(draw, (823, 495), "开关", 25, BLUE, True)
    elif shot == "v6_07":
        for row in range(4):
            for col in range(7):
                x, y = 175 + col * 135, 155 + row * 100
                draw.rounded_rectangle((x, y, x + 105, y + 70), radius=10, fill=(43, 65, 78), outline=(102, 126, 137), width=2)
        draw.rounded_rectangle((580, 255, 685, 325), radius=12, outline=AMBER, width=5)
        inset = min(1.0, progress * 1.4)
        draw.rounded_rectangle((760, 185, 1140, 515), radius=24, fill=PANEL, outline=BLUE, width=4)
        text(draw, (835, 210), "一个开关", 27, BLUE, True)
        draw.rectangle((805, 320, 1100, 410), fill=(94, 111, 124))
        draw.rectangle((870, 280, 1035, 315), fill=(53, 72, 86))
        draw.rectangle((870, 415, 1035, 450), fill=(53, 72, 86))
        for index in range(int(12 * inset)):
            x = 825 + (index * 53 % 250)
            y = 340 + (index * 31 % 50)
            draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=AMBER)
        text(draw, (180, 590), "先定位，再放大；不是把整片 die 都叫一个开关", 22, MUTED)
    else:
        left = 120 if shot == "v6_08" else 45
        draw.rounded_rectangle((left, 165, left + 545, 525), radius=24, fill=PANEL, outline=(65, 85, 98), width=2)
        text(draw, (left + 35, 190), "交叉但有绝缘", 25, WHITE, True)
        draw.line((left + 75, 245, left + 465, 455), fill=BLUE, width=15)
        draw.line((left + 75, 455, left + 465, 245), fill=(177, 128, 74), width=15)
        draw.rounded_rectangle((left + 225, 305, left + 315, 365), radius=10, fill=(218, 231, 236), outline=WHITE, width=2)
        text(draw, (left + 180, 465), "绝缘层仍在", 21, MUTED)
        right = 665 if shot == "v6_08" else 650
        draw.rounded_rectangle((right, 165, right + 545, 525), radius=24, fill=PANEL, outline=(65, 85, 98), width=2)
        text(draw, (right + 35, 190), "用通孔才接上", 25, WHITE, True)
        for y in (260, 345, 430):
            draw.line((right + 75, y, right + 460, y), fill=(177, 128, 74), width=15)
        draw.line((right + 270, 225, right + 270, 475), fill=AMBER, width=12)
        y = 235 + progress * 220
        draw.ellipse((right + 258, y - 12, right + 282, y + 12), fill=WHITE)
        text(draw, (right + 165, 465), "电子沿通孔跨层", 21, MUTED)
    return image


@lru_cache(maxsize=1)
def tray_people() -> tuple[Image.Image, Image.Image, tuple[int, int]]:
    source = cv2.imread(str(SB / "frames/shrink_tray_v3.png"))
    height, width = source.shape[:2]
    polygons = [
        np.array([(278, 198), (337, 205), (369, 246), (359, 302), (342, 336), (340, 405),
                  (322, 475), (310, 543), (306, 617), (298, 681), (307, 741), (282, 771),
                  (241, 771), (218, 751), (194, 774), (157, 802), (137, 786), (145, 724),
                  (148, 656), (143, 600), (151, 548), (137, 520), (145, 453), (153, 395),
                  (163, 337), (171, 291), (199, 254), (230, 247), (250, 216)], np.int32),
        np.array([(431, 250), (475, 253), (505, 281), (512, 329), (497, 369), (492, 424),
                  (492, 477), (482, 529), (480, 586), (471, 643), (477, 687), (502, 714),
                  (491, 736), (444, 736), (419, 719), (408, 680), (398, 632), (385, 682),
                  (380, 719), (349, 727), (333, 701), (343, 648), (349, 597), (350, 544),
                  (354, 499), (349, 452), (354, 391), (360, 340), (380, 302), (402, 284),
                  (414, 264)], np.int32),
    ]
    guide = np.full((height, width), cv2.GC_BGD, np.uint8)
    for polygon in polygons:
        cv2.fillPoly(guide, [polygon], cv2.GC_PR_FGD)
        inner = np.zeros((height, width), np.uint8)
        cv2.fillPoly(inner, [polygon], 255)
        inner = cv2.erode(inner, np.ones((13, 13), np.uint8))
        guide[inner > 0] = cv2.GC_FGD
    background_model = np.zeros((1, 65), np.float64)
    foreground_model = np.zeros((1, 65), np.float64)
    cv2.grabCut(source, guide, None, background_model, foreground_model, 5, cv2.GC_INIT_WITH_MASK)
    alpha = np.where((guide == cv2.GC_FGD) | (guide == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    alpha = cv2.GaussianBlur(alpha, (5, 5), 0)
    points = cv2.findNonZero(alpha)
    x, y, width, height = cv2.boundingRect(points)
    left_color = np.median(source[:, 20:120].astype(np.float32), axis=1)
    right_color = np.median(source[:, 530:590].astype(np.float32), axis=1)
    ratio = np.clip((np.arange(source.shape[1], dtype=np.float32) - 120) / 410, 0, 1)[None, :, None]
    plate = left_color[:, None, :] * (1 - ratio) + right_color[:, None, :] * ratio
    grain = np.random.default_rng(208).normal(0, 0.7, source.shape).astype(np.float32)
    plate = np.clip(plate + grain, 0, 255)
    repair_mask = cv2.dilate(alpha, np.ones((25, 25), np.uint8)).astype(np.float32) / 255
    repair_mask = cv2.GaussianBlur(repair_mask, (0, 0), 9)[:, :, None]
    clean = np.clip(plate * repair_mask + source * (1 - repair_mask), 0, 255).astype(np.uint8)
    rgba = cv2.cvtColor(source, cv2.COLOR_BGR2RGBA)
    rgba[:, :, 3] = alpha
    debug = TOPIC / "renders" / "review208" / "assets"
    debug.mkdir(parents=True, exist_ok=True)
    Image.fromarray(cv2.cvtColor(clean, cv2.COLOR_BGR2RGB)).save(debug / "shrink_background.png")
    Image.fromarray(rgba).save(debug / "shrink_people.png")
    background = ImageOps.fit(Image.fromarray(cv2.cvtColor(clean, cv2.COLOR_BGR2RGB)), (W, H), Image.Resampling.LANCZOS)
    people = Image.fromarray(rgba).crop((x, y, x + width, y + height))
    people = people.resize((round(people.width * W / source.shape[1]), round(people.height * H / source.shape[0])), Image.Resampling.LANCZOS)
    return background, people, (round(x * W / source.shape[1]), round(y * H / source.shape[0]))


def shrink_tray(t: float, duration: float) -> Image.Image:
    background, people, (left, top) = tray_people()
    background = background.copy()
    progress = min(1.0, t / max(duration * 0.86, 0.01))
    eased = progress * progress * (3 - 2 * progress)
    scale = 1.0 - eased * 0.86
    size = (max(1, round(people.width * scale)), max(1, round(people.height * scale)))
    reduced = people.resize(size, Image.Resampling.LANCZOS)
    start_foot = np.array([left + people.width * 0.5, top + people.height * 0.97])
    target_foot = np.array([425.0, 535.0])
    foot = start_foot + (target_foot - start_foot) * eased
    draw = ImageDraw.Draw(background, "RGBA")
    shadow_width = max(12, people.width * 0.7 * scale)
    shadow_height = max(4, 34 * scale)
    draw.ellipse((foot[0] - shadow_width / 2, foot[1] - shadow_height / 2,
                  foot[0] + shadow_width / 2, foot[1] + shadow_height / 2), fill=(0, 0, 0, round(85 * scale)))
    x, y = round(foot[0] - size[0] * 0.5), round(foot[1] - size[1] * 0.97)
    background.paste(reduced, (x, y), reduced)
    draw = ImageDraw.Draw(background, "RGBA")
    text(draw, (34, 26), "刻度涟漪 · 缩小落盘", 29, WHITE, True)
    for index in range(3):
        radius = 30 + ((t * 85 + index * 75) % 230)
        draw.ellipse((245 - radius, 400 - radius, 245 + radius, 400 + radius), outline=(*AMBER, max(25, 170 - index * 45)), width=4)
    text(draw, (44, 610), "独立人物图层 · 同一托盘空间 · 连续接触阴影", 21, MUTED)
    return background


def operating(t: float, duration: float) -> Image.Image:
    image, draw = base("芯片正在工作", "相机穿层推进 · 信号接力 · 电子漂移")
    camera_z = 480 * min(1.0, t / max(duration, 0.001))

    def project(points: list[tuple[int, int]], depth: float) -> list[tuple[float, float]]:
        scale = 620 / (620 + depth - camera_z)
        return [(640 + (x - 640) * scale, 355 + (y - 355) * scale) for x, y in points]

    for layer in reversed(range(len(PATHS))):
        depth = layer * 140
        path = project(PATHS[layer], depth)
        draw.line(path, fill=(62 + layer * 8, 87 + layer * 6, 99 + layer * 5), width=max(3, 17 - layer * 2), joint="curve")
        draw.line(path, fill=(137, 109, 73), width=3, joint="curve")
        progress = ((t - layer * 0.35) % 3.8) / 3.8
        for step in range(12):
            q = progress - step * 0.012
            if q < 0:
                continue
            x, y = path_point(path, q)
            alpha = 255 - step * 18
            draw.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(*BLUE, max(40, alpha)))
        if layer == 2 and 0.2 < progress < 0.8:
            x, y = path_point(path, progress)
            draw.ellipse((x - 12, y - 12, x + 12, y + 12), fill=WHITE)
        if layer < 3:
            corners = project([(80, 90), (1200, 90), (1200, 570), (80, 570)], depth + 0.2)
            draw.polygon(corners, outline=(45, 63, 76))
    for index in range(16):
        layer = index % len(PATHS)
        path = project(PATHS[layer], layer * 140)
        q = (index * 0.137 + t * 0.015) % 1
        x, y = path_point(path, q)
        x += math.sin(t + index) * 3
        y += math.cos(t * 0.8 + index) * 3
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=AMBER)
    draw.rounded_rectangle((34, 575, 970, 624), radius=12, fill=PANEL)
    text(draw, (52, 589), "冷白蓝：信号变化（示意）   琥珀：电子漂移（示意）   世界坐标不变", 20, MUTED)
    return image


def gaa(shot: str, t: float, duration: float) -> Image.Image:
    on = {"v6_11": 0.0, "v6_12": min(1.0, t / max(duration * 0.65, 0.01)), "v6_13": 1.0,
          "v6_15": min(1.0, t / max(duration * 0.65, 0.01)), "v6_16": 1.0,
          "v6_17": max(0.0, 1.0 - t / max(duration * 0.7, 0.01)), "v6_18": 0.0}.get(shot, 1.0)
    image, draw = base("放大示意 · 同一个开关", "固体结构不动；只改变外部电压")
    draw.rounded_rectangle((110, 165, 1160, 580), radius=34, fill=(12, 25, 36), outline=(52, 74, 88), width=2)
    draw.rounded_rectangle((410, 195, 855, 280), radius=18, fill=(45, 64, 78), outline=(125, 150, 163), width=2)
    draw.rounded_rectangle((410, 480, 855, 555), radius=18, fill=(45, 64, 78), outline=(125, 150, 163), width=2)
    draw.rectangle((410, 280, 855, 305), fill=(220, 233, 237))
    draw.rectangle((410, 455, 855, 480), fill=(220, 233, 237))
    draw.rounded_rectangle((170, 305, 1090, 455), radius=20, fill=(92, 111, 124), outline=(170, 188, 198), width=2)
    draw.rectangle((170, 320, 245, 445), fill=(94, 83, 64))
    draw.rectangle((1015, 320, 1090, 445), fill=(94, 83, 64))
    text(draw, (192, 365), "S", 29, AMBER, True)
    text(draw, (1042, 365), "D", 29, AMBER, True)
    text(draw, (613, 220), "G", 28, WHITE, True)
    text(draw, (613, 505), "G", 28, WHITE, True)
    if on > 0.05:
        for x in (485, 590, 695, 800):
            alpha = int(255 * on)
            draw.line((x, 280, x, 340), fill=(*BLUE, alpha), width=4)
            draw.polygon(((x - 8, 335), (x + 8, 335), (x, 347)), fill=(*BLUE, alpha))
            draw.line((x, 480, x, 425), fill=(*BLUE, alpha), width=4)
            draw.polygon(((x - 8, 430), (x + 8, 430), (x, 417)), fill=(*BLUE, alpha))
    count = 6 + int(48 * on)
    for index in range(count):
        x0 = 265 + (index * 73 % 730)
        y0 = 340 + (index * 37 % 82)
        travel = (t * 6 + index * 11) % 750 if shot == "v6_18" else (t * (20 + 85 * on) + index * 11) % 750 if on > 0.1 else math.sin(t + index) * 4
        x = 255 + ((x0 - 255 + travel) % 750)
        y = 337 + (index * 29 % 85) if on > 0.4 else y0
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=AMBER)
    state = "开：电子更容易通过" if on > 0.65 else "关：仅保留少量漏电" if on < 0.1 else "调压中：电子分布正在改变"
    draw.rounded_rectangle((160, 570, 1110, 618), radius=12, fill=PANEL)
    text(draw, (182, 582), f"{state}   ·   琥珀=电子   冷白蓝=控制电场", 20, MUTED)
    return image


def static_influence(t: float, duration: float) -> Image.Image:
    image, draw = base("不碰到，也能产生影响", "左侧是生活类比；右侧是同一器件示意")
    draw.rounded_rectangle((55, 145, 580, 590), radius=26, fill=PANEL, outline=(55, 81, 96), width=2)
    draw.rounded_rectangle((700, 145, 1225, 590), radius=26, fill=PANEL, outline=(55, 81, 96), width=2)
    text(draw, (185, 170), "静电吸起纸屑", 26, WHITE, True)
    draw.ellipse((225, 250, 420, 445), fill=(63, 112, 149), outline=BLUE, width=4)
    for index, (x, y) in enumerate([(145, 510), (240, 535), (345, 505), (455, 530)]):
        lift = min(95, t * 22 + index * 6)
        draw.polygon(((x, y - lift), (x + 32, y - 4 - lift), (x + 19, y - 25 - lift)), fill=WHITE)
        draw.line((x + 15, y - 28 - lift, x + 15, y - 50 - lift), fill=AMBER, width=3)
    text(draw, (830, 170), "外部电压改变电子分布", 25, WHITE, True)
    draw.rounded_rectangle((785, 285, 1140, 445), radius=20, fill=(93, 111, 124), outline=WHITE, width=2)
    for index in range(28):
        target_x = 830 + (index * 41 % 265)
        start_x = 800 + (index * 83 % 320)
        progress = min(1.0, t / max(duration * 0.65, 0.01))
        x = start_x + (target_x - start_x) * progress
        y = 320 + (index * 31 % 90)
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=AMBER)
    draw.rounded_rectangle((810, 235, 1115, 490), radius=55, outline=BLUE, width=5)
    text(draw, (95, 600), "类比只说明隔空影响；器件里变化的是电子通过的难易", 21, MUTED)
    return image


def switch(draw: ImageDraw.ImageDraw, x: int, y: int, on: bool) -> None:
    draw.ellipse((x - 58, y - 9, x - 42, y + 9), fill=WHITE)
    draw.ellipse((x + 42, y - 9, x + 58, y + 9), fill=WHITE)
    if on:
        draw.line((x - 43, y, x + 43, y), fill=BLUE, width=9)
    else:
        draw.line((x - 43, y, x + 37, y - 42), fill=AMBER, width=9)
    text(draw, (x - 18, y + 24), "开" if on else "关", 21, BLUE if on else AMBER, True)


def lamp(draw: ImageDraw.ImageDraw, x: int, y: int, on: bool) -> None:
    color = AMBER if on else MUTED
    draw.ellipse((x - 42, y - 52, x + 42, y + 32), fill=(*color[:3], 45) if len(color) == 3 else color, outline=color, width=5)
    draw.arc((x - 22, y + 12, x + 22, y + 58), 0, 180, fill=color, width=5)
    if on:
        for dx, dy in ((-70, -40), (70, -40), (-80, 20), (80, 20), (0, -85)):
            draw.line((x + dx * .75, y + dy * .75, x + dx, y + dy), fill=AMBER, width=4)


def circuits(shot: str, t: float, duration: float) -> Image.Image:
    image, draw = base("同样的开关，不同的规则", "先操作一条路径，再只改接法")
    if shot == "v6_19" or (shot == "v6_20" and t < duration * 0.35):
        text(draw, (80, 135), "一条路径：两个都得开", 26, WHITE, True)
        draw.line((100, 380, 240, 380), fill=BLUE, width=8)
        on1 = t > duration * 0.25
        on2 = t > duration * 0.55
        switch(draw, 330, 380, on1)
        draw.line((388, 380, 470, 380), fill=BLUE, width=8)
        switch(draw, 560, 380, on2)
        draw.line((618, 380, 800, 380), fill=BLUE, width=8)
        lamp(draw, 880, 380, on1 and on2)
        text(draw, (90, 590), "电流依次经过两个开关；少一个开，灯都不亮", 23, MUTED)
    else:
        text(draw, (80, 135), "两条并排路径：任意一个开就行", 26, WHITE, True)
        on1 = shot == "v6_21" or t > duration * 0.45
        on2 = shot == "v6_21" and t > duration * 0.7
        draw.line((100, 410, 220, 410), fill=BLUE, width=8)
        draw.line((220, 280, 220, 520), fill=BLUE, width=8)
        draw.line((220, 280, 310, 280), fill=BLUE, width=8)
        draw.line((220, 520, 310, 520), fill=BLUE, width=8)
        switch(draw, 400, 280, on1)
        switch(draw, 400, 520, on2)
        draw.line((458, 280, 720, 280), fill=BLUE, width=8)
        draw.line((458, 520, 720, 520), fill=BLUE, width=8)
        draw.line((720, 280, 720, 520), fill=BLUE, width=8)
        draw.line((720, 410, 830, 410), fill=BLUE, width=8)
        lamp(draw, 910, 410, on1 or on2)
        text(draw, (90, 590), "开关没有换；路径变了，亮灯规则也变了", 23, MUTED)
    draw.rounded_rectangle((875, 120, 1195, 185), radius=12, fill=PANEL)
    text(draw, (898, 139), "规则示意 · 非完整晶体管电路", 19, MUTED)
    return image


def photo_data(t: float, duration: float) -> Image.Image:
    image, draw = base("颜色怎样变成一串通断", "一个像素的绿色分量：180 → 1011 0100")
    draw.rounded_rectangle((60, 145, 1220, 585), radius=28, fill=PANEL, outline=(92, 119, 134), width=2)
    draw.ellipse((105, 290, 185, 370), fill=(76, 180, 113))
    text(draw, (210, 302), "180", 48, WHITE, True)
    draw.line((355, 335, 450, 335), fill=AMBER, width=5)
    draw.polygon(((450, 323), (475, 335), (450, 347)), fill=AMBER)
    bits = "10110100"
    for index, bit in enumerate(bits):
        x = 500 + index * 82
        active = t > 0.5 + index * max(0.35, (duration - 2) / 12)
        color = AMBER if bit == "1" else BLUE
        draw.rounded_rectangle((x, 240, x + 64, 410), radius=12, fill=(*color[:3], 35), outline=color if active else (65, 78, 87), width=3)
        centered(draw, (x + 32, 275), bit if active else "·", font("zh", 35, True), color)
        centered(draw, (x + 32, 335), ("开" if bit == "1" else "关") if active else "待", font("zh", 23, True), WHITE if active else MUTED)
    text(draw, (105, 495), "开记成 1，关记成 0；一串开关就能表示数字", 25, MUTED)
    return image


def photo_rule(t: float, duration: float) -> Image.Image:
    image, draw = base("两个输入经过规则，照片才真正变亮", "同一个简化例子：输入 → 规则 → 数字输出 → 可见结果")
    a = t > duration * 0.15
    b = t > duration * 0.32
    output = a and b
    for x, label, active in [(65, "照片太暗", a), (355, "夜景模式开着", b), (690, "两个都开才通", output)]:
        draw.rounded_rectangle((x, 145, x + 250, 285), radius=20, fill=PANEL, outline=AMBER if active else (65, 80, 92), width=3)
        centered(draw, (x + 125, 175), label, font("zh", 25, True), WHITE)
        centered(draw, (x + 125, 225), "开" if active else "关", font("zh", 29, True), AMBER if active else MUTED)
    draw.rounded_rectangle((990, 145, 1215, 285), radius=20, fill=PANEL, outline=AMBER if output else (65, 80, 92), width=3)
    centered(draw, (1102, 175), "颜色数字调大", font("zh", 25, True), WHITE)
    centered(draw, (1102, 225), "输出" if output else "等待", font("zh", 25, True), AMBER if output else MUTED)
    source = Image.open(SB / "frames/public_pixels_v4.png").convert("RGB")
    photo = ImageOps.fit(source.crop((960, 70, 1490, 480)), (650, 250))
    brightness = 0.3 + min(1.0, max(0.0, (t - duration * 0.48) / max(duration * 0.3, 0.01))) * 0.85 if output else 0.3
    photo = ImageEnhance.Brightness(photo).enhance(brightness)
    image.paste(photo, (315, 355))
    draw = ImageDraw.Draw(image)
    text(draw, (70, 600), "简化规则示例 · 真实照片处理还包含更多步骤", 20, MUTED)
    return image


def atoms(t: float, duration: float) -> Image.Image:
    image = fit(SB / "keyframes/v6_25_native189_v3.png", t, duration, zoom=0.04)
    draw = ImageDraw.Draw(image, "RGBA")
    text(draw, (34, 26), "几十层原子 · 位置示意", 29, WHITE, True)
    progress = min(1.0, t / max(duration * 0.8, 0.01))
    y = 170 + progress * 390
    draw.rectangle((400, y - 4, 1190, y + 4), fill=(*AMBER, 220))
    draw.line((1190, 165, 1190, 565), fill=(*AMBER, 220), width=4)
    draw.line((1178, 165, 1202, 165), fill=(*AMBER, 220), width=4)
    draw.line((1178, 565, 1202, 565), fill=(*AMBER, 220), width=4)
    draw.rounded_rectangle((835, 90, 1225, 140), radius=12, fill=(4, 14, 23, 220))
    text(draw, (856, 102), "逐层扫光 · 数量级为几十层", 21, AMBER)
    draw.rounded_rectangle((32, 585, 840, 626), radius=10, fill=(4, 14, 23, 220))
    text(draw, (48, 595), "球体不是原子真实大小；扫光只突出固定层，不让原子飞走", 19, MUTED)
    return image


def reveal(t: float, duration: float) -> Image.Image:
    image = fit(SB / "frames/nanosheet_r1.png", t, duration, zoom=-0.06)
    draw = ImageDraw.Draw(image, "RGBA")
    text(draw, (34, 26), "从原子层回到同一器件", 29, WHITE, True)
    progress = min(1.0, t / max(duration * 0.75, 0.01))
    for index in range(3):
        if progress > index * 0.18:
            y = 240 + index * 95
            draw.rounded_rectangle((330, y, 990, y + 48), radius=14, outline=(*BLUE, 210), width=3)
    text(draw, (44, 110), "包层与外围连接重新显现", 22, AMBER)
    return image


def camera_frame(path: Path, zoom: float, center: tuple[float, float], vertical_shift: int = 0) -> Image.Image:
    source = ImageOps.fit(Image.open(path).convert("RGB"), (W, H), Image.Resampling.LANCZOS)
    if vertical_shift:
        extended = cv2.copyMakeBorder(np.array(source), 0, vertical_shift, 0, 0, cv2.BORDER_REPLICATE)
        source = Image.fromarray(extended[vertical_shift:vertical_shift + H])
    width, height = round(W / zoom), round(H / zoom)
    left = round(center[0] * W - width / 2)
    top = round(center[1] * H - height / 2)
    left = max(0, min(W - width, left))
    top = max(0, min(H - height, top))
    return source.crop((left, top, left + width, top + height)).resize((W, H), Image.Resampling.LANCZOS)


def return_desk(t: float, duration: float) -> Image.Image:
    progress = min(1.0, t / max(duration, 0.01))
    device = camera_frame(SB / "frames/nanosheet_r1.png", 1.0 + progress * 0.16, (0.52, 0.52))
    giant_tray = camera_frame(SB / "frames/shrink_tray_v3.png", 1.38 - progress * 0.43, (0.59, 0.56))
    desk = camera_frame(SB / "frames/desk_return_v3b.png", 1.16 - progress * 0.16, (0.5, 0.76), vertical_shift=120)
    if progress < 0.34:
        frame = device
        label = "同一纳米片器件"
    elif progress < 0.56:
        blend = (progress - 0.34) / 0.22
        frame = Image.blend(device, giant_tray, blend)
        label = "相机连续拉回：器件在托盘中显现"
    elif progress < 0.7:
        frame = giant_tray
        label = "同一芯片与托盘"
    elif progress < 0.9:
        blend = (progress - 0.7) / 0.2
        frame = Image.blend(giant_tray, desk, blend)
        label = "尺度恢复：桌面与同一只托盘"
    else:
        frame = desk
        label = "回到桌面 · 芯片仍在托盘中"
    draw = ImageDraw.Draw(frame, "RGBA")
    draw.rounded_rectangle((24, 18, 590, 68), radius=12, fill=(4, 14, 23, 190))
    text(draw, (38, 28), "原子层 → 同一器件 → 桌面托盘", 28, WHITE, True)
    draw.rounded_rectangle((30, 574, 620, 620), radius=10, fill=(4, 14, 23, 190))
    text(draw, (46, 586), label, 21, AMBER)
    return frame


def endcard(t: float) -> Image.Image:
    image, draw = base("资料来源与画面说明", "探索 · 芯片：开关没有脑子，手机为什么会算")
    draw.rounded_rectangle((70, 130, 1210, 635), radius=28, fill=PANEL, outline=(66, 91, 104), width=2)
    text(draw, (115, 175), "主要资料", 27, AMBER, True)
    text(draw, (115, 225), "Intel · Sand to Silicon（芯片制造与金属互连）", 24, WHITE)
    text(draw, (115, 270), "本期 research/dossier.md 与 claims.json（事实与限定语）", 24, WHITE)
    text(draw, (115, 330), "画面与声音", 27, AMBER, True)
    text(draw, (115, 380), "含 AI 生成合成画面与 AI 配音；纳米结构与原子位置均为示意。", 24, WHITE)
    text(draw, (115, 425), "颜色用于讲解，不代表材料真实发光；模型尺寸不作产品实测。", 24, WHITE)
    text(draw, (115, 485), "完整来源、生成记录与审查材料见本期交付链接。", 23, MUTED)
    text(draw, (115, 550), "下一期：走进芯片制造现场", 29, WHITE, True)
    return image


def render(shot: str, t: float, duration: float) -> Image.Image:
    if shot in {"v6_05", "v6_06", "v6_07", "v6_08", "v6_09", "v6_10"}:
        return structure(shot, t, duration)
    if shot == "v6_04":
        return shrink_tray(t, duration)
    if shot == "v6_04b":
        return operating(t, duration)
    if shot in {"v6_11", "v6_12", "v6_13", "v6_15", "v6_16", "v6_17", "v6_18"}:
        return gaa(shot, t, duration)
    if shot == "v6_14":
        return static_influence(t, duration)
    if shot in {"v6_19", "v6_20", "v6_21"}:
        return circuits(shot, t, duration)
    if shot == "v6_22":
        return photo_data(t, duration)
    if shot == "v6_23":
        return photo_rule(t, duration)
    if shot == "v6_25":
        return atoms(t, duration)
    if shot == "v6_26":
        return reveal(t, duration)
    if shot == "v6_27":
        return return_desk(t, duration)
    if shot == "endcard":
        return endcard(t)
    raise ValueError(f"没有本地动态渲染器：{shot}")


def build(shot: str, duration: float) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"{shot}.mp4"
    receipt = OUT / f"{shot}.json"
    fingerprint = hashlib.sha256((sha(Path(__file__)) + shot + str(duration)).encode()).hexdigest()
    if target.is_file() and receipt.is_file() and read(receipt).get("fingerprint") == fingerprint:
        return target
    temporary = OUT / f"{shot}.partial.mp4"
    process = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-threads", "2",
        "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporary)], stdin=subprocess.PIPE)
    assert process.stdin is not None
    with process.stdin:
        for index in range(math.ceil(duration * FPS)):
            process.stdin.write(render(shot, index / FPS, duration).tobytes())
            if index % 60 == 0:
                print(f"{shot} {index}/{math.ceil(duration * FPS)}", flush=True)
    if process.wait() != 0:
        raise RuntimeError(f"渲染失败：{shot}")
    temporary.replace(target)
    receipt.write_text(json.dumps({"fingerprint": fingerprint, "duration": duration, "fps": FPS,
        "video_sha256": sha(target), "renderer": "storyboard/episode_vfx208.py"}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("shot")
    parser.add_argument("duration", type=float)
    args = parser.parse_args()
    if args.shot in LIVE:
        raise ValueError(f"{args.shot} 使用已有实际视频，不走本地渲染")
    print(build(args.shot, args.duration))


if __name__ == "__main__":
    main()
