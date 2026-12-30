"""灵葫咒 · 单帧修订采用同一工程的机位，不把主镜头拿来代替轴向透视。"""
from practical128 import explain,stage,pose,home,make_image
from effect_stills import settings
import sys,traceback
aim='米衣青年以右手并拢食指中指向近处的青灰衣武者点出，余下三指弯曲，左拳守腰，两脚分开压低重心。'
glow='只有近处武者胸部发出三根杏黄色透明丝线，根部贴胸，线之间留出深色缝隙，远端合并成一个温润的小圆头。'
curve='线长过人，像三根柳条先向画面右边弓出再向左收，圆头在受术者正上方偏左。'
shots={
'ready':('Wide',44,'固定侧面全景。右边的米衣青年身体朝左，两条手臂屈起，手肘在肩膀前面，左右两只手都提到自己眼前，手腕不低于嘴唇，手掌与鼻尖相距约一拳，一掌略高，最高的指尖在眉毛之上。两个对手才是双拳架在胸口的姿势。场中毫无光效。'),
'rise':('Wide',104,'固定侧面全景。'+aim+glow+'正在起升的短尾阶段，亮头只高过人头约一个头，位置在受术者的右肩上方，偏画面右边。光尾在右肩前向右上方挑起，如三根细草略向右弯。总长度为身高一半，绝不高耸到画面上沿，不向左翻折。'),
'front':('FieldFront',117,'摄影师在蒙面武者的背后，沿双方之间的连线拍正对镜头的男主。画面正中心，一个背对相机的青灰色武者用自己的背遮住他身后米衣男主的大半条腿和部分胸口，只见米衣男主的双眼肩膀和向镜头伸出的右手。两人前后重叠。另一个蒙面武者居左偏远。'+aim+glow+'从这个机位看，亮丝几乎竖直，顶过头一倍，高度方向在画面正中。必须遵照图三的遮挡。'),
'angle':('FieldThree',117,'镜头沿竖轴旋至米衣青年斜正面。米衣青年在中景右后方，胸前衣领和腰结都朝向镜头，右手往镜头偏左一点的位置点来，手臂因透视显得短。较近的蒙面武者在正中前景，比李逍遥大约一成，只露后脑与背部，第二个在画左远景。两眼清楚可见的三分之四脸，不得出现纯侧脸。'+aim+glow+curve),
'top':('FieldTop',117,'正上方向下垂直俯拍，没有天际线和立面，三人看见头顶和肩膀，按照图三的三角站位。米衣人居右。'+aim+glow+'从正上方看，光丝的高度彻底消失，在画面下方中央蒙面者的前肩旁挤成一小撮水平的杏色短线，末端小圆头靠画面左边，横向总长度只与肩同宽。长方向平行于画框的下边，三根光线重叠。光线绝不往画面上方或远处延伸，绝不触及另两人。')}
def take(k):
    n=1011
    view,frame,note=shots[k]
    key=f'{view}_{frame:04}'
    cal=pose(n,frame,view,'Composite','trail04')
    root=stage(n)/'cinema'
    dest=root/'g02'/(key+'.png')
    if dest.exists()or(home/'stills/k1011/g02'/(key+'.txt')).exists():return
    src=root/'g01'/(key+'.png')
    assert src.exists() and cal.is_file()
    body=settings[n]+'图三是构图标定，三个成年人的站位、大小和朝向一一照此布置。两名青灰色衣服的武者双拳护胸，双脚站稳。发尾和腰间仅两条短长不同的黑飘带自然下垂。电影宽银幕取景，天光从树林斜照。'
    explain(n,dest,cal,'spirit03 复验后重做。'+note,src)
    make_image(n,'g02',key,cal,body,note,[])
if __name__=='__main__':
    for k in sys.argv[1:]:
        try:take(k)
        except Exception:traceback.print_exc()
