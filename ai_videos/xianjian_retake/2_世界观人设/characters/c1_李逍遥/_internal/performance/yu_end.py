from yu_retake import *
from yu_angles import forms
def side():
    # Prior camera request ended explicitly FAILED before generating; retain its logs.
    p=pose(1001,103,'FieldSide','White','v07')
    return make_image(1001,'g02','FieldSide_0103',p,'与图四是相同的黄昏雪地、演员、衣物、气氛、武器、同一拍的另一个角度；严格以图三正侧面机位的透视和站位为准。真侧面要看清双脚间距。'+frost,forms['FieldSide']+yu,[card(1001)/'cinema/g01/Wide_0103.png'])
def returning():
    # A separate beat: this shows the rearward transfer BEFORE the actor stands still.
    return make_image(1001,'g01','Wide_0146',pose(1001,146,'Wide','White','v07'),'延续图四的同一背景、同一空间、同一机位和同样服饰。'+frost,'这一拍正在撤步收势，保持图三的腿部姿势，青年后脚着地负重、前脚正在收回，前臂稍稍下垂、食指和中指从平直的剑指刚放松，手自然放下，衣角在腿后留有微小的惯性。左边的深蓝蒙面人身体回正，保持屈膝和握拳，视线仍紧盯对方。剑影与冷光早已退尽，整个画面里没有剑、武器和任何发光描边。收手的同时青年抬眼确认对方位置。',[card(1001)/'cinema/g01/Wide_0103.png'])
def clean():
    return make_image(1001,'g03','Wide_Body_0103',pose(1001,103,'Wide','Body','v07'),'图四用于还原人物、服饰、摄影和场地，此次只拍没有特效加成的底片。'+frost,'两名演员的姿势必须与图三一致。男主食中指伸直，左手半握收腰、前脚屈、后侧腿撑稳，两人彼此对望。雪粉从左侧对手衣衫拂落，背景山壁清晰可读。清空所有剑、光迹、雾效，不允许任何物体出现在两人之间，无武器。',[card(1001)/'cinema/g01/Wide_0103.png'])
if __name__=='__main__':
    for item in sys.argv[1:]:
        if item=='side':side()
        elif item=='return':returning()
        elif item=='clean':clean()
        elif item=='hand':fix('Hand')
        else:raise KeyError(item)
