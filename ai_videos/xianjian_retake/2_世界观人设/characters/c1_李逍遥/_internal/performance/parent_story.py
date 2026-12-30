"""卧房的转身起点和侧角度，用同场固定全景统一床栏、斜阳。"""
from listen_frames import *
from onset import home
import json
style='床前的暖灰晨光，取图四相同光线、米色衣料、床架桌椅样式与人物定妆。改变机位与朝向，人体姿态与机位只按图三。情绪安静，两膝松弛微弯，全身只占画幅高度一半。两臂放得很低，五根手指都在腰封之下。'
samples={
 'early':('Wide',3,'机位平视，画左是垂帘木床，画右是小桌和栏杆。开头还没回身。男主本人面朝左前方，胸口往画面左边转去近半圈，脸、膝盖与鞋尖向画面左下侧，视线还落在床沿方向，眼睛朝左，两手自然垂落近裤边。'),
 'side':('FieldSide',63,'全侧面远景，摄影机平视，左脸靠近镜头。人向画面左方站着，画左是空白，只露出一点旧木栏杆，画右是帘子，背景是格窗墙面。额头、鼻子和眼睛朝画面左边，两个靴尖都指向画面左边。近处左臂屈在左腰旁，远处右臂垂在身前，右手指尖刚刚微抬，手腕还在大腿前。'),
 'three':('FieldThree',63,'斜上方全景，摄影机在离地两米半，往下看。右边远处只见床头和木栏杆，大片暖灰色粗糙木板。青年在中间，呈左边四分之三侧脸，可以看见交襟和左肩，鼻子朝向画面左下角，眼睛微抬在听画左边的人说话。双膝略弯，左脚在画右，右脚朝画左前，腰封两条带尾在画左，手指想抬却又缩回大腿前，手臂向下。')
}
def photo(job):
    assert lookup(2018)=='turn05' and mark(2018,stage(2018)/'Unity/turn05')==('通过',)*3
    v,t,desc=samples[job]
    records=[json.loads(x) for x in (home/'_internal/电影修订原由.jsonl').read_text('utf8').splitlines() if 'closed_timeout_no_artifact_cost_unknown' in x]
    assert any(q['item']==2018 and q['source'].startswith(v+'_')for q in records)
    take(2018,v,t,None if t==3 else 'g01','g03',desc,setting=up+person+style,refs=['g01/Wide_0084.png'])
if __name__=='__main__':photo(sys.argv[1])
