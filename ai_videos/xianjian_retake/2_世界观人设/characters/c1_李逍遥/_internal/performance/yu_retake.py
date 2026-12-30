from yu_cinema import *
from sky_cinema import pose
def fix(k):
    ref=card(1001)/'cinema/g01/Wide_0103.png'
    anch='图四只还原服饰、表演者身份、场地、冷暖环境光与相机全景，动作装备以图三为准。'
    if k==127:
        task='空中已没有剑。左侧深蓝灰蒙面武人双脚钉在原处，屈膝，头略后仰，视线不离男主。两手仍然握紧拳头！双肘仍然弯曲，一只拳头停在肩前、另一只手在胸前；胸口像一瞬间被推了三厘米，侧面衣料拉紧，领口罩住一阵细冷反光，避免夸张仰身和张开双臂。年轻男主继续右手食中指向左平伸，左手成拳收腰，不提前放松，眼睛盯住蒙面人。'
    elif k==156:task=beats[k]
    elif k==103:task='电影光效关闭的实拍底片。与图四同一姿态、同一场地、同一时刻、同一机位和曝光。取图三全部动作，男主食指中指一起向对手平伸，左手收腰。右侧高马尾随风扬起，两人身上及场景中都没有任何实物武器或剑影，没有任何发光现象，双方之间留出清冷透明的空间。'
    elif k=='Hand':
        task='向主角右手和小臂拍的近景。准确保持图三的紧景别与机位，主体是受力的右手，食指与中指并拢直伸，另外三指折回，感受手背筋络、深褐棉布缠臂与衣袖褶皱、边缘冷光和虎口的力度。手上不持物，不穿出剑，不发光。武器和受方均在画外。'
    else:raise ValueError(k)
    close=k=='Hand'
    label='Hand_0103' if close else ('Wide_Body_0103' if k==103 else f'Wide_{k:04}')
    src=pose(1001,103 if close else k,'Hand' if close else 'Wide','Composite' if close else ('Body' if k==103 else 'White'),'v07')
    return make_image(1001,'g02',label,src,(anch+frost if not close else '图四为同一时刻远景，仅提供环境色、人物、落日和雪峰氛围。'),task,[ref])
if __name__=='__main__':
    for k in sys.argv[1:]:fix(int(k) if k.isdigit() else k)
