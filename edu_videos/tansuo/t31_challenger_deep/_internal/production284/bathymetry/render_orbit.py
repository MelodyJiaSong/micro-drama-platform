"""A local, data-derived terrain orbit for the silent R19 model-viewing passage."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / '.cache/production281_python'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
TOPIC = BASE.parents[2]
source = BASE / 'grid_mesh_metric.json'
grid = json.loads(source.read_text(encoding='utf-8'))
x, y = np.array(grid['x_east_m'])/1000, np.array(grid['y_north_m'])/1000
z = np.array(grid['elevation_m'])/1000
xx, yy = np.meshgrid(x, y)
fig = plt.figure(figsize=(12.8, 6.2), dpi=100, facecolor='#06111b')
ax = fig.add_axes([-.04, -.08, 1.08, 1.15], projection='3d')
ax.set_facecolor('#06111b')
ax.plot_surface(xx, yy, z, cmap='viridis', rstride=2, cstride=2, linewidth=0, antialiased=True, shade=True)
ax.plot_wireframe(xx, yy, z, rstride=9, cstride=9, color='#80c9d4', linewidth=.32, alpha=.55)
ax.set_box_aspect((np.ptp(x), np.ptp(y), np.ptp(z)*3))
ax.set_axis_off()
font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 25)
small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 17)
fps, duration = 12, 12
paths = []
for i in range(fps*duration):
    u = i / (fps*duration-1)
    smooth = u*u*(3-2*u)
    ax.view_init(elev=43-8*smooth, azim=-62+48*smooth)
    fig.canvas.draw()
    body = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert('RGB')
    for lang in ['zh', 'en']:
        folder = TOPIC / 'assets/preview_v2/terrain_orbit' / lang
        folder.mkdir(parents=True, exist_ok=True)
        canvas = Image.new('RGB', (1280, 720), '#06111b')
        canvas.paste(body, (0, 0))
        draw = ImageDraw.Draw(canvas)
        title = '海底立体巡游' if lang == 'zh' else 'Exploring the seafloor model'
        note = 'ETOPO 2022 · 纵向放大3倍' if lang == 'zh' else 'ETOPO 2022 / vertical scale x3'
        limit = '区域数据模型 · 非现场实时扫描' if lang == 'zh' else 'Regional data model / not a live sonar scan'
        draw.text((42, 35), title, fill='#ffffff', font=font)
        draw.text((42, 77), note, fill='#d7e9ec', font=small)
        draw.text((42, 108), limit, fill='#d7e9ec', font=small)
        label = '本地地形演示 · 非Seedance成片' if lang == 'zh' else 'LOCAL TERRAIN DEMO / NOT A SEEDANCE FILM'
        width = draw.textbbox((0, 0), label, font=small)[2]
        draw.rectangle((1280-width-27, 7, 1274, 35), fill='#06111b')
        draw.text((1280-width-20, 10), label, fill='#e9cc89', font=small)
        path = folder / f'{i:04d}.png'
        canvas.save(path)
        paths.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    if i % 24 == 0:
        print('Terrain orbit', i, '/', fps*duration, flush=True)
plt.close(fig)
(BASE/'orbit_receipt.json').write_text(json.dumps({'source':source.relative_to(ROOT).as_posix(),
    'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(), 'duration':duration, 'fps':fps,
    'vertical_exaggeration':3, 'scene':'s5', 'shot':'R19', 'method':'camera orbit of an unchanged regional raster model',
    'new_sonar_acquisition_simulated':False, 'paid_video_generated':False, 'frames':paths}, ensure_ascii=False, indent=2), encoding='utf-8')
print('Completed 12-second data-derived local orbit in both languages')
