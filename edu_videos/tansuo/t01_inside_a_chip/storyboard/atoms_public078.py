"""Original illustrative 3D atom-position drawing; no generated raster is edited."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math
P=Path(__file__).resolve().parent
im=Image.new('RGB',(1600,900)); d=ImageDraw.Draw(im)
for y in range(900):
    t=y/900
    d.line((0,y,1600,y),fill=(int(12+8*t),int(22+12*t),int(33+17*t)))
# Diamond-Si [001] projected atomic planes at a/4. Forty-four planes are
# a small illustrative crop, not hard-sphere diameters or the entire sheet.
basis=[[(0,0),(.5,.5)],[(.25,.25),(.75,.75)],[(.5,0),(0,.5)],[(.75,.25),(.25,.75)]]
points=[]
for layer in range(44):
    for ix in range(20):
        for iy in range(5):
            for ox,oy in basis[layer%4]:
                x,y=ix+ox,iy+oy
                px=430+x*37-y*23
                py=680-x*7-y*15-layer*7
                points.append((x+y+layer*.01,px,py,layer,iy))
for _,x,y,layer,depth in sorted(points,reverse=True):
    # One illuminated layer is a planned scan state; positions stay fixed.
    lit=layer in (19,20)
    r=4.3
    color=(232,169,75) if lit else (95+depth*8,130+depth*8,153+depth*7)
    d.ellipse((x-r,y-r,x+r,y+r),fill=color)
    d.ellipse((x-r*.55,y-r*.65,x+r*.1,y-r*.05),fill=(255,226,164) if lit else (172,201,216))
font=ImageFont.truetype(str(P.parents[3]/'projects/rank_scroll/assets/fonts/NotoSansSC-Variable.ttf'),25)
d.text((70,825),'原子位置示意 / Illustrative atom positions',font=font,fill=(155,175,189))
im.save(P/'frames/atoms_public_v4.png')
print('atoms_public_v4.png')
