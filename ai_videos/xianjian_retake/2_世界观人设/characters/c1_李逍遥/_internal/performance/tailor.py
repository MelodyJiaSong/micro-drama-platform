"""Targeted costume continuity corrections. Use only the recorded previous frame."""
from practical128 import stage,pose,home,make_image,explain
import sys,traceback
issues={
 'iceback':(1006,'FieldBack',86,'只修腰封背面和绑头发的浅布。后背正中的结和两条黑色带尾全部去掉，补齐原来被遮住的米色布褶。腰封变成一整条连续、平坦的深褐色厚棉布，背后左右两侧也看不见垂条。米白色发带从发髻伸出，严格只有一对，长一条短一条，绝无第三条。发带以外的雪峰、水雾、足印和白色星光完整保留。'),
 'gangback':(1008,'FieldBack',78,'只修腰封背后。画面左下、他左腰后垂到袍摆的深色长带和那个结完整去掉，以原本米麻短衫的布褶接续填满。身体背面与两侧只能看见没有任何凸起的平整腰封，后腰以下没有一条带子。不要碰头发白发带和金色光丝、雪林、光影。'),
 'iceend':(1006,'Wide',146,'只修腰带，保留前腰的黑结和从它垂下来的一长一短两条黑布带。去掉贴在另一条带后面的第三小截和任何分叉或浮出的黑布角。两根带尾沿不同角度自然垂下，末端间露出清楚的一指宽的米色布料，每根末端均整，带尾都不超过袍摆。侧身动作和无光效的雪景不能变。'),
 'gangend':(1008,'Wide',146,'只修腰带。最短一截和最长的一条保留，删掉夹在两者中间、从长带背后露出来的多余黑色带尾，补出下层米麻衣物。只可出现两条平整不分叉的带尾，一长一短，带尾的根都连去同一个结，两条之间有浅色布料空隙。其余景别、无光的天气、动作与相貌都不改变。'),
 'gangmid':(1008,'Wide',94,'只换特效。移除原图拳头下的小半圈，改成以人物的皮腰封中心为圆心的大圈金色微粒。图二是光粒位置的空间图。上沿在额头的高度，下沿落在靴筒中部，左右两端都离身体一个肩宽。大圈的直径约演员身高的百分之七十五，底部略稀。许多细小而明亮、带有几根很短拖尾的香槟色碎光，已在消散，围着人的腰腹，散成圆周。必须看见后背以右一侧和头部上方的碎光。前手在圈外。腰封、两根深色带尾、手指、脸与背景完全沿用图一。')}
def edit(n,key,u,fix,version='g03',old='g02',style='ward03',anchor=False):
    label=f'{key}_{u:04}'
    root=stage(n)/'cinema'
    prev=root/old/(label+'.png')
    out=root/version/(label+'.png')
    if out.is_file() or (home/f'stills/k{n}'/version/(label+'.txt')).exists():return
    assert prev.exists()
    picture=pose(n,u,key,'Composite',style)
    explain(n,out,prev,'复核原画后对该处单独修复。'+fix,prev)
    refs=[prev]+([picture] if anchor else [])
    make_image(n,version,label,None,'对图一原画做局部修图，保持同一名成年男性角色、相同动作、表情、头身比例、构图、镜头、色温和明暗层次。严格保留未点名的原图内容。',fix,refs,actor=False)
if __name__=='__main__':
    for name in sys.argv[1:]:
        try:edit(*issues[name],anchor=(name=='gangmid'))
        except Exception:traceback.print_exc()
