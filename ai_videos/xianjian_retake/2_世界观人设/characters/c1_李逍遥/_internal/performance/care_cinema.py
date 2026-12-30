"""Staged film-reference studies. Only explicit beats present in the current rehearsal; no movies."""
from sky_cinema import *
from progress import peaks
import sys,traceback
editions={1004:'life03',1009:'life03',1010:'life04',1006:'ward03',1008:'ward03',1012:'ward03',1013:'ward03',1015:'ward03'}
angles={
'FieldFront':'正面，摄像机从施法者前方沿手臂方向看过来，脸、前腿、手指有明显透视压缩。',
'FieldBack':'从角色背后沿其视线方向望去，画面看见背、肩、后脑及马尾的根部，保留手臂方向。绝不能再画正脸。',
'FieldTop':'镜头垂直九十度朝下，画面只有地面、足印与投影，只见头顶、肩和前后的脚。让光点在水平面上压缩成疏密不同的窄带，绝对不出现完整的圆，不能看见地平线。',
'FieldThree':'三分之四正侧角度，近侧手臂朝镜头左边外伸。衣褶、前膝和两手关系清楚。严格按本幅透视。',
'FieldSide':'垂直于身体朝向的横侧全景，真实负重，保持脚和头全部在画内。两脚距离和站位以标定图为准。'}
lighting={
1004:'雨后初晴的崎岖山道，布满湿苔的石阶和平坦的黝黑岩面，水洼反光极淡。溪涧冷绿散射光，远处竹叶和银灰的山影虚化。云缝侧光落在领缘。',
1009:'林间结着薄霜的湿岩平台。日落将至，侧后方有冷色天光和一抹茶金，雪线上松林层叠，山雾压低地平线，反光有分寸。',
1010:'深蓝山谷前的乱石坪，地上碎石、白霜和折草，暮色的漫反射。人物只有两位。左边是男主，右边是身心俱疲的成年同伴，深靛麻布窄袖，深褐腰带，扎发。用普通练习替身，不模仿主角。景深要同时读清两个人。',
1006:'晨雾还未散尽的雪岭，深灰褐色的山壁和低云朦胧，近处是压实的洁白薄雪。微风使发带向后飘。眼神由迟疑转为明静。',
1008:'偏冷的林间山口，薄雪覆盖石径边缘，地面深色碎石与落叶，左前方低角度日光雕出手肘、腰背和脚踝。肩胛下沉聚力。',
1012:'将亮未亮的雪地，石坡背后有薄雾和淡月。重心在两脚间有灵活换向余地，腰带尾随步子迟半拍。神志清楚，手上没有酒具。',
1013:'暗青色针叶林间，两侧暗岩挤出一条有风的落雪窄道。逆光只在衣料细绒上一层。前脚轻灵，外袖和系带被风向身后拉起。',
1015:'雪地山梁，后方有悬崖与低云，远处霜蓝色的山峦。停雪后日出前的金属蓝影，身体微沉、下腹收住，背部和手臂形成紧密稳定的支撑。'}
ring='发光的介质是琥珀色半透明细屑、如打磨过的薄篾与细碎云母，明暗沿环周起伏，有细小间断和空间厚度，少数白金碎屑掠过衣服产生局部光影。圆环在受术者的前后两侧近似竖直，近平行于身体侧面，环心在腰腹，向中间收的力量要看得清。薄如发丝的流动，不要实心粗环、法阵、符文、光柱或护盾。'
flower='细小赭金光屑在人物腰与胸前形成数段向内收的短辐条，像空气中的暖金针屑。向心的、不均匀的、边缘细碎，一小片映亮右侧袖口和腰间麻布。没有闭合环、放射线、光球或其他武器。'
motes='光点是一片清冷的银灰短十字反射和微量赭金色闪点，像雨后冰屑在光下突然折射，有纵深，实体极为细小。不能是四角星图标、珠子、法阵、雪花造型、烟火或大型光球。'
gesture='施法者前脚踩实，腰胯微沉，右臂向面前平伸，食指、中指并拢，其他三指屈收。左肘折在身侧，左手收至腰间。双手空。'
def keys(n):
    if n==1004:return [44,60,72,86,98,110,141]
    if n in (1006,1012):return [43,60,68,86,102,118,146]
    if n==1010:return [45,60,74,80,96,120,134,154,162]
    return [43,60,72,78,94,120 if n==1009 else 118,147 if n==1009 else 146]
def scene(n,beat,view):
    at=peaks[n];wide=view=='Wide'
    ambient=lighting[n]
    if n!=1010:ambient+='此幅只有定妆青年一人，单人自施，保持全身入画。'
    if not wide:ambient+=angles[view]+'构图和空间遮挡只依本幅标定图，以前的全景只取材质与色光。'
    else:ambient+='保持机位，在同一位置看向画面左方，身体与全身脚下位置用标定图。参考图中已有的光效和动作不得照搬到别的时刻。'
    if n==1010:
        if beat<=144:ambient+='右边同伴单膝半跪，脊背弯曲，两手低垂，头偏低，尚未站起来。'
        elif beat==154:ambient+='右侧同伴此时才撑起身体，从低姿向上，背仍弯，两脚正在蹬地。'
        else:ambient+='右边的同伴已站直，略有戒备，身体仍有负重。'
        ambient+='可见光效只随右侧同伴，不能包住左边施法者。'
    if beat<60:return ambient,'起势，双手抬至口鼻前，右手并指，左手近腕，注意力聚在眼前。画面没有任何光效，先让肩、手和眼可读。'
    if beat>=146 or (n==1004 and beat==141):return ambient,'撤手复位，双手下行回腰间，前脚向后收步。画面内不留发光颗粒和光环。'
    if beat==134:return ambient,gesture+'光效已经散净，右侧同伴仍压低站位，吸气、开始抬头。'
    if beat>=110:return ambient,gesture+'这次只有受术者脸、肩、衣服短暂泛起一层珍珠白的漫反射，五官和手指仍清晰自然。其他区域曝光不变。没有任何外放形状和光点剩余。'
    if n==1004:
        detail={60:'第一批极稀薄的光粒刚刚在身侧约一臂远处显出来，身体中心保持暗。',72:'第一束短促收至腰间，第二批更小的粒子刚亮起。',86:'三次向内收束的第三次。侧腰及腰带前方近处交会出弧形小短线，一条略亮，最外两三片仍留空，衣褶内有一点温暖的漫反光。',98:'只在下腹到肋边余下两三粒极短金色细点。'}[beat]
        return ambient,gesture+flower+detail
    if n in (1006,1012):
        detail={60:'只有头顶略高一掌处排着十来粒灰白针点，其他地方没有光点。',68:'头顶的光点第一次闪亮，聚拢在比肩略窄的一片，刚开始散开。',86:'从头顶下落的光点此刻向两边张开，约十六到十八点，头发上方稀疏，两肩有几处亮起，最下面只到胸前，冷暖交错。避免遮眼。',102:'仅在手臂上方和腰侧见三五粒将暗的微光，头顶已空。'}[beat]
        return ambient,gesture+motes+detail
    detail={60:'只见第一圈，完整但很细弱，略低于人体身高。',72:'一圈向里收缩到胸腰，亮缘变厚。尚未有第二圈。',74:'只一圈向同伴胸前收拢。',78:'严格两层。内层柔亮细密，已收至半身高。外层直径约一个人稍高，恰好略高于头顶，下缘遇地面转到脚前，仍是断续、清疏的薄碎金屑。',80:'只在半跪同伴身上有两层正在收拢的环。内圈暗金的细亮边收至胸腰，外层断续星星点点，约一人高度，脚下光屑顺着地面铺开。',94:'内圈已退，只余外缘向内收。细点断续，颜色转暗，手臂仍平伸。',96:'只在低姿同伴周围有一道断断续续变小的疏点圈，向内归并。'}[beat]
    return ambient,gesture+ring+detail
def capture(n,tag,edition='g01'):
    primary=peaks[n];num=str(tag).isdigit()
    b=int(tag)if num else primary;view='Wide'if num else str(tag)
    if view=='Wide_Body':
        cal=pose(n,b,'Wide','Body',editions[n])
        h=card(n)/f'cinema/g01/Wide_{primary:04}.png'
        if n==1012:h=card(n)/f'cinema/g03/Wide_{primary:04}.png'
        if not h.exists():raise FileNotFoundError('尚缺同版主图')
        make_image(n,edition,f'Wide_Body_{b:04}',cal,lighting[n]+'末图只取衣料与环境，使用图三的无效层。',gesture+'人物数量和服装同末图，固定全身镜头。山间自然日光，不要任何特效、亮斑、光点、圆环或发光物体。',[h])
        return
    style='Composite'if 60<=b<=110 else 'White'
    if view.startswith('Field'):style='White'
    cal=pose(n,b,view,style,editions[n])
    if not cal.is_file():raise FileNotFoundError(cal)
    ambient,descr=scene(n,b,view)
    h=card(n)/f'cinema/g01/Wide_{primary:04}.png'
    if n==1012:
        h=card(n)/f'cinema/g03/Wide_{primary:04}.png'
        if not h.is_file():raise FileNotFoundError('等待腰带修订已核图')
        descr+='腰带从右腰同一个小结垂下长短两股，其他地方没有余带。'
    extra=[h] if h.exists() else []
    if extra:ambient+='图四仅作同一环境、演员服装和光色参考，图三决定当前相机。'
    make_image(n,edition,f'{view}_{b:04}',cal,ambient,descr,extra)
if __name__=='__main__':
    for text in sys.argv[1:]:
        ids=text.split(':');n=int(ids[0])
        order=ids[1:] if len(ids)>1 else [peaks[n]]+[b for b in keys(n) if b!=peaks[n]]+list(angles)
        for tag in order:
            try:capture(n,tag)
            except Exception as exc:
                print('stopped on',text,tag,repr(exc),flush=True)
                break
