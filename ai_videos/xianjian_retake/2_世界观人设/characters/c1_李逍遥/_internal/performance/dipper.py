"""Rephotograph the starred and clean take at the same phase. Keep belt, timing, and view recoverable."""
from practical128 import stage,pose,explain,make_image,home
import sys,traceback
sleeve='年轻男子米麻衣，压边交领，腕套，米白布带系高马尾。全身，黑布靴全入镜。一条平贴的褐黑色宽腰封。衣摆光洁平整，腰间绝无刀剑、细绳、背带。'
tails='腰带打在他本人右前方，有且只有一对扁平的黑布带尾，一长一短，短尾垂到髋，长尾垂到大腿中部。清除多余带尾，去掉所有斜条褶皱。让这两根宽扁布带之间露出一点干净的米色衣服。'
fingers='右手食指和中指平直并在一起，指缝与两个指尖清楚分开，余指弯收，左手成拳收在靠近腹部的位置。'
stars='十几颗近身的香槟金四芒星，明亮温暖，周围一层小而柔的光晕。颗颗分离，主要在发髻上方一掌、耳边、肩头、前臂下和腰封两侧，与衣襟和脸颊前后交错，恰好从发顶稀落到腰。星尖十字清楚，每颗四芒星直径接近演员一只眼睛的长度。让星点靠近并有三四颗亮在衣服表面与轮廓前，不要远景星空来代替，不画连线，不画光圈。'
field={
'FieldBack':'从他的正后方拍，全背面。后脑与发束、双肩同高，肩胛骨中线和脊背正对镜头。右拳向画面最深处伸，肩和背部完全挡住前臂与手指。左肘收近腰。只能看见一条横平腰封，腰带结和带尾全部在前面，看不到。两只脚跟朝观众，右脚在远处，左脚在近处。画面中没有任何侧脸或五官。',
'FieldFront':'镜头正对胸骨，略有俯角。肩线横贯画面，两只眼睛、整张脸和前襟都能看清。右手向摄影机正前伸出，手臂在透视里极短，手指靠画面中央。右脚一大步在前，左脚在后。',
'FieldSide':'摄影机在角色左侧，与男子面向成九十度，男子完整侧脸朝画面左边，能看见一只眼睛和一个耳朵。右手朝左伸出，左肘弯在腰前，左拳近腹。肩和胯都在侧面重合，两足前后分开。人物身高只占图高约三分之二。',
'FieldThree':'镜头高于人物，朝地面倾斜二十五度。稍微斜向拍他的正面，两眼都看得见，两肩有明显的前后关系，胸前的斜襟清楚。演员朝向镜头偏左四十度，前脚在画面左下，后脚在画面右上。右臂伸向镜头左下角，视觉长度缩短。大半幅都是雪地。'}
beats={
'43':'两臂已折在脸前，食中二指直立，指尖正好在眉毛附近，前后脚弓步。人周围仍没有星点或光效。',
'60':'右手朝画面左方伸平。只在发髻正上方约一掌高出现一小撮非常小的暖金星点。身边没有别的特效。',
'68':'右手朝左方伸平。暖白的十字星点此刻只在发髻正上方，贴近头发上缘，密集成拳头大的一团。脸、肩和手臂附近暂时都没有任何光效。清除散落在天边的星点。',
'86':'保持向画面左侧伸到最远的一拍。双臂和身形如第二图的剪影。'+stars,
'102':'疏落的六七颗香槟金四芒星，分别在头顶、手腕下、身后腰部、衣摆前和后腿膝盖外。亮点彼此分开，像细小温暖的十字，悬浮在人物周身一掌宽处。不要长光线和烟。',
'118':'所有星点消失，只有演员全身轮廓受到非常浅的白光洗亮，从发端、脸颊、指尖到袍角与靴都要有一层短暂柔和的银白反射。雪地和远山还暗。没有法阵、光带。',
'146':'这是从伸臂到收回的中间一拍。身子和脸仍朝画左，肩放松。右手还在自己腰部前方约一前臂远的位置，掌心斜向下，手肘已有弯曲。左拳停在腹部。双脚间距仍和出手时一样大，前膝微弯，后脚在画面右边离前脚整整一步，后跟刚微抬。不要把手垂在身侧。星点和白光完全消失。'}
def one(x):
    c=stage(1012)/'cinema';view=x if x in field else 'Wide';t=86 if x in field or x=='body'else int(x)
    style='Body' if x=='body' else 'Composite'
    key='Wide_Body_0086' if x=='body' else f'{view}_{t:04}'
    out=c/'g05'/(key+'.png')
    if out.exists()or(home/'stills/k1012/g05'/(key+'.txt')).exists():return
    cal=pose(1012,t,view,style,'ward03')
    prior=c/('g03' if x=='86' else 'g01')/(key+'.png')
    if x in field:
        lead='一位成年男演员站在月夜青蓝山谷的浅雪地上。背后是苍茫的山影，冷色月光斜照。图三的空间、视角和近身星点是取景坐标。只依图三换机位，重拍剧照。'+sleeve+(tails if x!='FieldBack'else'')
        desc=field[x]+(''if x=='FieldBack' else fingers)+stars
        explain(1012,out,cal,desc,prior)
        make_image(1012,'g05',key,cal,lead,desc,None,True);return
    prev=c/'g01'/(key+'.png')
    if x=='body' and (c/'g05/Wide_0086.png').exists():prev=c/'g05/Wide_0086.png'
    if x=='146':prev=c/'g01/Wide_0118.png'
    lead='保留图一写实电影场景、同一演员的脸、发际、四肢比例、镜头、景深、雪地、右上角月牙、天空与山石。逐项局部修正。图二仅作身形、手势和效果分布的标定。'+sleeve+tails
    desc=('只清掉人物四周所有金色四芒星和辉光。保留右手朝左伸到最远的一拍，衣着、风景、明暗与人物动作不变。没有任何特效。' if x=='body' else beats[x])
    if x not in ('43','146'):desc+=fingers
    explain(1012,out,cal,desc+tails,prior)
    make_image(1012,'g05',key,None,lead,desc,[prev,cal],False)
if __name__=='__main__':
    for x in sys.argv[1:]:
        try:one(x)
        except Exception:traceback.print_exc()
