from pathlib import Path
# Reuse the exact cut traversal, only replace illumination in this staging proof.
p=Path(__file__).with_name('render3.py')
code=p.read_text(encoding='utf8').replace("if mode not in ('bench','white','geo')","if mode not in ('variation','bench','white','geo')").replace("s.display.shading.color_type='OBJECT'","s.display.shading.color_type='MATERIAL'").replace('s.render.resolution_x=1920;s.render.resolution_y=1080','s.render.resolution_x=640;s.render.resolution_y=360')
exec(compile(code,'render3.py','exec'))