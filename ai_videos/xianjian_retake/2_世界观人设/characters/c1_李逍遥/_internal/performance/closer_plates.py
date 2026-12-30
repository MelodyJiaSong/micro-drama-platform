"""Separate staging for confirmed failed captures. Never resubmit a pending job."""
from practical128 import explain,make_image,stage,pose,home,field,tools,angle,ca,swords
import sys
revisions={
 'herb-top':(1004,86,'FieldTop','g02','g03','替换空间参照为同刻的白模俯视，保持山道青石纹理。镜头完全向下，束发俯视在最上层，有发顶、两肩、两臂和张开的前后脚。少量细金色短针形碎光贴着腰侧向里流，不可补圆环。只有本人。'),
 'garden-three':(2002,42,'FieldThree','g01','g02','转到另一侧更靠前的四分之三机位。米衣青年腰略后收，左手紧护胸前，不要放下，右手虎口握剑。对手的右臂直伸，两把剑中上段斜交。保持标定图的身高差和相机位置。')}
def exposure(code):
    n,b,view,old,new,note=revisions[code]
    key=f'{view}_{b:04}'
    prior=stage(n)/'cinema'/old/(key+'.png')
    target=stage(n)/'cinema'/new/(key+'.png')
    local=home/f'stills/k{n}'
    if target.exists()or(local/new/(key+'.txt')).exists():return
    ref=stage(n)/'cinema/g01'/f'Wide_{b:04}.png'
    source=pose(n,b,view,'White',ca.editions[n]if n<2000 else 'cuts05')
    assert ref.exists()and source.exists()
    explain(n,target,source,note,prior)
    brief=ca.lighting[n]if n<2000 else field[n]+'后园青石，青衣成年陪练和米衣青年，陪练以灰蓝布巾半遮面，青年露面。两把实物青钢剑，绝无神光、碎片或额外人物。'
    make_image(n,new,key,source,brief+'图四只参考纹理与服装，不沿用机位和上肢姿势。',note,[ref])
if __name__=='__main__':
    for key in sys.argv[1:]:exposure(key)
