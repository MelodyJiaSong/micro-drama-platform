"""Restore two visible fingers on the approved depth/blocking; change only this hand."""
from onset import take
import sys,traceback
def fix(s):
    view='Field'+s
    label=view+'_0080.png'
    guide='请对图一做一次非常小的局部修复，只改米衣男主伸向前方的右手。严格保留图一的宽高比、完整取景、人物位置和大小、视角、光线、脸、头发、青灰同伴和他身上的金光轮廓。图二仅用作并指的手型参考，绝不切换到图二摄影机。'
    notes='把图一右手上现有的一根指向前方的食指，改成食指与中指同时向前并直，指腹相邻，两个指尖之间分开极小一条缝。中指比食指略长。两个指节与两片指甲都清楚可辨。不要做成 V 手势。无名指和小指蜷向手心，拇指压在这两指上。整手只有五根手指。'
    extras={'Front':'手掌微转一点点，露出相邻的两个指尖正面，左右并排、两颗清楚分离的指腹，透视明显缩短。','Three':'斜前视角看见两根长指相并指向画面左下角，微转手腕使两根长指都能分辨。','Top':'仍然垂直俯拍，能看见手背，两根并排细长的手指向画面正左平伸。保留灰衣人前方一窄条横向光点，中间紧凑的一段和外围稀点有微小间隙，不能连成环。'}
    take(1010,view,80,'g03','g04',notes+extras[s],guide,refs=['g03/'+label,'g01/FieldSide_0080.png'],sole=True)
if __name__=='__main__':
 for x in sys.argv[1:]:
    try:fix(x)
    except Exception:traceback.print_exc()
