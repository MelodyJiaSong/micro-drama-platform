from stills import *
sys.path.insert(0,str(root/'Pal98/_capture'))
from frames import Frames
for name in ['bag02','grove02','canal02','ring03','moon02']:
    r=root/d/'0_research/game_capture/_internal/_internal/arc10_scout'/name
    f=Frames(r)
    for j,i in enumerate([i for i in f.logs if i.k=='page'],1):
        f.still(i.n-1).save(r/f'p{j:02}.png')
    f.close()

