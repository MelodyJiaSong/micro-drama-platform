from code import *
d=Path(__file__).resolve().parents[4]/'2_世界观人设/_internal/stages'
edit(d/'views04.py',('    o.hide_render=hide',"""    if cut and base=='yuhang':
     if z<2 and n.startswith('二层细作'):hide=True
     if z>2 and n.startswith(('一层细作','大堂 ·')):hide=True
    o.hide_render=hide"""))

