"""由两张新拍定帧统一机位。按几何与服装重新取景，断线请求另留核对记录。"""
from onset import take
from counter_stills import mark,stage,lookup
import sys,json
from pathlib import Path
from release import home
woods='图四是同一秒的另一机位，取它的演员、光线、手势与衣物，图三是摄影机的新位置和姿势依据。林边阳光柔和，沙土与细卵石，远处绿树，桥墩虚焦，米色衣衫、黑护腕与腰封完好、两根腰带尾在本人右前。全身完整入镜，仅此一人，无伤口。'
def shot(label):
    n=2024 if label in ('front','end') else 2025
    assert mark(n,stage(n)/'Unity'/lookup(n))==('通过',)*3
    if label in ('front','high'):
        history=json.loads((home/'_internal/林边原请求取回记录.json').read_text('utf8'))
        record=next(a for a in history['items'] if a['item']==n and '/Field' in a['image'])
        assert not record['process_match'] and not record['found'] and len(record['downloads404'])==2
        assert not (home.parents[1]/record['image']).exists()
    if label=='front':
        take(2024,'FieldFront',37,'g01','g04',
            '还站着，向前弓腰缩腹，双腿没有任何一条跪地。摄影机从青年正前方稍高处向下俯拍，拍到他的额头、胸前整个交领、正面打结的腰封。青年头朝正前方，略微低头，右前臂在画面左半边弯成横向，手指紧贴本人肚子，左臂在画面右侧朝后伸，露出左手指。两膝弯到相同高度，小腿与地面近乎垂直，两只黑靴的脚尖都朝着相机站在一条线上，左右相隔一尺。画面左侧前景一把窄剑柄，不见持剑者，剑尖朝着远处的青年，与他还有两尺距离。人物头顶和脚前留一圈空间。',
            setting=woods,refs=['g04/Wide_0037.png'])
    if label=='end':
        take(2024,'Wide',106,'g01','g03',
            '他正靠坐在土坡上，腰略微靠向身后。眼睛朝画右看，忍住不适想回答，双脚都落地。保持图四的右手按在腰间和收住的左手姿态，远处的左手始终在左腿旁边很低的位置，只露出一点。双手都不得高过肘部。没有武器。腰带结下两根尾带落在右髋处。全身侧面清楚可辨，头在画面左边，面朝画右。',
            setting=woods,refs=[stage(2025)/'cinema/g01/Wide_0017.png'])
    if label=='high':
        take(2025,'FieldTop',84,'g01','g04',
            '图四为刚刚直躺的一瞬。相机移到他正上方朝下俯拍，平面俯视。头枕地闭眼，脸朝天，头在画左，脚在画右，身体的中轴水平，鞋尖朝镜头。图四贴在右边短衫下摆上的手在画幅下半，手指向画右，另一只手在画面上半屈肘贴着裤子外侧。两胳膊的肘尖支在泥地上。近镜右膝和右脚在画幅下半边，膝盖上抬露出右靴短小的鞋面，下边这只靴子在水平方向比上面的靴子更靠近脸一点。两脚尖都指向镜头。没有树林立面或天空。人横躺占画幅宽度的三分之二。没有道具或兵器。',
            setting=woods,refs=['g03/Wide_0084.png'])
    if label=='knees':
        take(2025,'FieldTop',84,'g04','g05',
            '只修照片下方的两条小腿和布靴。头在左，双臂、五官、衣服和垂带原样不变，人物仰躺在地面。原照里画面上方腿弯，下方腿直。要让它们反过来。请把画面上方的膝盖放下，画面上方那条腿往画幅正右伸展，让这只靴子后跟落在地上、脚尖朝摄影机。把画面下方那条原本伸得笔直的腿屈膝，膝盖向正上方镜头抬起一掌，画面下方的靴子从原处往画左收回半只脚的距离，脚尖朝镜头，这只鞋比另外一只更靠画面左边。这两条腿都朝着画面右侧，互相平行，脚踝相隔一掌。阳光照住两膝之间的布纹，双臂、短褐与地面保持一致。不要变动人物整体朝向。',
            setting='这是垂直俯拍的剧照局部调整，尽量保留其它部分原样。',sole=True,refs=['g04/FieldTop_0084.png'])
    if label=='quiet':
        take(2025,'Wide',125,'g02','g03',
            '保持图四同一个青年仰面闭眼，手腕和脚的高度原样不变，右前臂屈肘，右手松松地落在自己右胯处的麻衣下摆。后脑和左脚后跟压着沙土，近处右脚的靴跟微微悬起，低处露出一个拳头高的空隙。从他的右侧水平看去，身体是从左到右几乎水平的一条线，近处右膝较高，两膝弯曲，右脚较近。发带落在地面，衣角已停下来。没有兵器或道具，背景被风吹动的叶子摇晃。头在画面左，脚在画面右。全身。',
            setting=woods,refs=['g03/Wide_0084.png'])
if __name__=='__main__':
    for job in sys.argv[1:]:shot(job)
