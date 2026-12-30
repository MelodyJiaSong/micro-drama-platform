from compose import *
import zipfile,requests,csv,hashlib
meta=read(V/'preview.json')
film=Path(meta['video'])
assert read(L/'encoded.json')['sha256']==sha(film)==meta['sha256']==read(L/'web.json')['sha']
assert not read(L/'web.json')['missed']
assert len(set(o['camera']for o in rows))==95
text="""# 荷叶水阵 · 机位审看 116

从收刀出林到桃林循声，沿用样片 115 的 95 个剪点及原声。三维布景给调度与构图定位置。各镜是一幅关键状态，人物肢体、衣物、飞溅和石甲碎裂的连续过程留给表演制作。

打开 maze.blend，时间线第 1–95 帧依次对应镜号。数字键盘 0 切到相机，方向键逐镜切换。另有鸟瞰和正北两个总图机位。工程在 Blender 5.2.3 中保存并重开核验。可直接看 atlas.png 或放映本目录的带声审看视频。

| 文件 | 内容 |
|---|---|
| camera | 单镜无标注位置图。蓝块为少年，褐叶载人移动，绿叶原地承重，深灰为石武士，红色为锤头 |
| review | 带编号的对照图。左侧是镜头，右侧是同帧正北俯视与朝向示意，仅供审看 |
| plan | 同帧俯视底图。金色扇面只加在审看图上，用于指明朝向，不代表视锥与水面的精确交线 |
| angles.csv | 每镜对应的 Blender 帧、镜号、机位、瞄准点、方位角、俯角和焦距 |
| calibration.json | 机位标定、固定场景指纹、各镜进出状态、支撑与叙事变化 |

坐标单位为米。八角台为原点，正北为 +Y，正东为 +X，+Z 向上。方位从北顺时针计，俯角为正。六尊位置来自 PAL98 第 18 场实机路线投影，使用 x=(u−1024)×0.05、y=(912−v)×0.10。比例为影视估算，少年站高 1.78 米，石武士高 3.25 米。岸线、堤宽、柱距与机位按摄影需要调整。白玉观音保留，只有六尊武士依次破碎。

建议对照第 13 和 86 镜的暗砖与亮砖，第 29 至 34 镜的莲蓬与回环，第 54 至 59 镜的两座石台及换叶，以及第 70 至 76 镜的锤柄和残石。第 50、79 至 82 镜是回忆，结束后回到插入前的水阵状态。

本包供审看。只有 camera 下对应本镜的一张位置图用于拟提交的空间参考。俯视图、审看卡、旧片混音、工程、地图均留在本地。拟用定妆、环境、道具、声音和逐镜提示词可在 AI Video 切换到「Seedance 镜头与参考」查阅。没有提交生成。
"""
(V/'README.md').write_text(text,'utf8')
file=V/'lotus116.zip'
with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
 for f in [V/'README.md',V/'maze.blend',V/'atlas.png',F/'angles.csv',F/'calibration.json',film,L/'before.png',L/'after.png']:
  z.write(f,f.name)
 for r in rows:
  n=r['index'];k=r['shot'];code=f'{n:03d}_{k}.png'
  for typ,f in [('camera',L/'views'/(k+'.png')),('plan',L/'maps'/(k+'.png')),('review',card(n))]:z.write(f,typ+'/'+code)
with zipfile.ZipFile(file)as z:
 assert len(z.namelist())==293 and z.testzip() is None
 print(len(z.namelist()),file.stat().st_size,flush=True)
for p in [V/'maze.blend',V/'atlas.png',file,film]:
 h=hashlib.sha256();resp=requests.get('http://127.0.0.1:8766/api/media',params=dict(path=p.as_posix()),timeout=30,stream=True)
 for b in resp.iter_content(1048576):h.update(b)
 print(p.name,resp.status_code,h.hexdigest()==sha(p),flush=True)
 assert resp.ok and h.hexdigest()==sha(p)
