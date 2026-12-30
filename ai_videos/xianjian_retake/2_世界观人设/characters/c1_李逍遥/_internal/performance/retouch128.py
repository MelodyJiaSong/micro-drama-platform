"""人工指定单张退回项，对照同拍重制。保留旧版和全部原回执。"""
from cinema import *
from sky_cinema import pose,env
import sys
def film(n,beat,desc,v,refs,where='',actor=True,edition='g02',view='Wide'):
    cal=pose(n,beat,view,'Composite',v)
    target=card(n)/'cinema'
    make_image(n,edition,f'{view}_{beat:04}',cal,where+'末图仅取衣料、场地与光影，时刻、人数、手脚位置严格使用本拍的空间校准图。',desc,[target/r for r in refs],actor)
if __name__=='__main__':
    from care_cinema import lighting
    from effect_stills import settings,poses
    for item in sys.argv[1:]:
        if item=='high':
            film(1016,61,'右侧仍为真人青年，右脚实踏在前、左脚蹬在身后、双膝微屈，保持明显的弓步。青年右手食指和中指并拢直立，指尖高过眼眉，离鼻梁前约一个拳的距离。左手在腕下托住右小臂。绝对不能合掌或抱拳。脸、鼻前立指、脚点全部清楚。身躯开始轻微泛起一轮冷白的折光，仍清晰可辨。此刻没有实体剑，没有任何人前冲。','b08',['g01/Wide_0043.png'],env[1016].replace('人和空中巨剑','人'))
        elif item=='heal':
            film(1004,98,'只一位米衣成年青年，右臂向左平伸，右手食中指并拢，左手守腰。光已熄灭，腰带结前只留两根极短细的金线相交，长不超过半个掌宽，手腕以上完全没有任何特效，天地恢复安静。必须保留同一个山道、同一个弓步位置。','life03',['g01/Wide_0060.png'],lighting[1004])
        elif item=='paper':
            film(1007,97,'正中人物笔直站在双脚掌上，拳头握紧守胸，腰背笔直，绝不后仰或张手。严格按校准图，米白长方纸符悬在近侧人物胸腹前景，挡住部分胸口，金色符纹抽象，符纸从脸下到大腿。符外三重近同心的断续红橙环微薄发亮，每一重断开处一一对应。后排蓝衣人也举拳，两人保持同一种防守姿势，不受冲力。男主并指向前，脚下踩实。','trail04',['g01/Wide_0097.png'],settings[1007])
        elif item=='sky':
            film(1002,108,'画面的最上沿仅三枚剑尖向下垂入，头顶冷空气中三条极细小的折光。上半截和剑柄留在画框外。剑还没有落下。地上没有任何剑，雪地上没有冲击，防守者举拳。青年平伸右臂并指指向左侧。','b08',['g01/Wide_0099.png'],env[1002])
        elif item=='belt':
            film(1012,86,'同一张定帧精修。严格保留图四人物的脸、位置、姿势、白发带与头肩上方少量星屑，人物右臂平伸并指、左手在腰。唯一需要整理的是腰封。黑色横向围裹宽腰封在本人右前腰侧打一个结，从同一个结下方只有两条扁平黑布带垂下，一个长一个短，能清楚数到两个末端，末端不分叉。其余腰腹完全干净，没有第三条深色带子或黑色衬布。','ward03',['g01/Wide_0086.png'],lighting[1012])
        elif item=='step':
            film(1004,141,'撤手过程。双脚前后距离明显，仍在弓步里，重心已向后腿走，青年双腿都略弯。右臂从伸直向前的姿势正在收回，右手腕还悬在胸前半空中，肘关节弯曲。左手还在腰前，眼睛仍注视画左。头顶、肩、腰、地上没有任何光屑和环。不能并腿站直或垂手。','life03',['g01/Wide_0060.png'],lighting[1004])
        else:raise ValueError(item)
