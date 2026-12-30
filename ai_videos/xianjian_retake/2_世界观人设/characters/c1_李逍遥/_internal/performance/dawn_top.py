from practical128 import stage,pose,home,make_image,explain
from pathlib import Path
import sys,traceback
def trace(n):
    if n==1007:
        peak=97;ver='mark04';prior='g04';edition='g05'
        brief='只编辑第一幅图中那一条过细的橙色线。图中人物位置和服装、视角、景物、白色小符纸边、亮度和光向保持原样。'
        repair='删除原来笔直的一条线。沿原线同样的倾斜角，借鉴第二幅图和白模示范中的环形，用两条相对弯曲的橘红铜色火弧，组成中空、细长的断开椭圆。它的左端偏低，右端偏高。能一眼看清下面的弧向下鼓出，上面的弧向上鼓出，两弧到左右两端都回弯，接近闭合。弧的总体宽度占画面宽度约 37%，总高度约占画面高 17%。在离两头一样远的中部，两道亮弧纵向间隔约一只拳头再加一个半头，空隙内能清楚看到深色石面。上下弧各留一个错开的小缺口，一小块浅色符纸恰好在下边弧的缺口处。铜色环本身有很薄的边与窄金色高光，不出现直的线段，不要画出多层圆环或填满椭圆。位置与白模一致。'
    else:
        peak=86;ver='ward03';prior='g01';edition='g04'
        brief='新取垂直俯拍的动作核对图。背景和衣饰遵从第四幅定帧，构图、方位和所在光点逐个按第三幅图。月色下的山崖平地，一层薄雪和露出雪面的深色岩石，冷灰蓝月光。'
        repair='天顶正下九十度俯拍，以地面为全部背景，只有米麻短衣的高马尾青年一人。马尾位置、细布带、下摆、衣袖依照定妆。演员朝画面左方深弓步，前脚在左，右手食中指并向左平伸，左手握拳收腰。俯视只能看到头顶、肩线、胳膊、腰侧和两只布靴。大幅留空，人物及周围光点落在画面中央。同第三图，少量金白色十字小星点，晶芒短而细，围绕身体向右后方断续散开。头顶上方有两三点，身后和落脚点有几颗，不组成闭环，不画拖影、发光带、圆球或文字。'
    name=f'FieldTop_{peak:04}'
    c=stage(n)/'cinema';out=c/edition/(name+'.png')
    if out.is_file() or (home/f'stills/k{n}'/edition/(name+'.txt')).exists():return
    prev=c/prior/(name+'.png')
    cal=pose(n,peak,'FieldTop','Composite',ver)
    explain(n,out,cal,brief+repair,prev)
    if n==1007:
        make_image(n,edition,name,None,brief,repair,[prev,cal,pose(n,peak,'FieldTop','White',ver)],False)
    else:
        make_image(n,edition,name,cal,brief,repair,[c/'g03/Wide_0086.png'])
if __name__=='__main__':
    for a in sys.argv[1:]:
        try:trace(int(a))
        except Exception:traceback.print_exc()
