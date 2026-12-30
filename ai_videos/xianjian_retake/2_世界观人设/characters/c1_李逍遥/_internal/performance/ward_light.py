"""Film pickups keyed to the reviewed 3D camera, with a fresh composition per setup."""
from practical128 import explain,stage,pose,home,make_image,ca
import traceback,sys
returning='动作尚未结束。侧面全身，面朝画左，前脚偏左、后脚偏右，脚距约肩宽的一倍半，前膝微弯，两腿分开。右肘刚刚放松，带皮革护腕的右前臂仍悬在胸口下缘高度，手指在半空朝画面左边自然半曲，远离胯侧。左肘朝后，左拳轻握仍悬在腰封前。绝不合脚或自然垂手。天地清静，一点神光都没有。'
ice='周身只有约十来颗单独的微小白金色星芒，晶亮、冷冽，有疏有密，从膝上到发束上方。星点散开没有任何光环或光柱。'
hero='右臂平伸食指中指并拢，另三指收起，另一手握于腹旁，屈腿定住。'
oblique='这是专门从正面向侧面转约 36 度的斜正面机位。人朝向相机略偏画左，同时看清两只眼睛、两侧眉毛、交领的正中央和腰封前结。指尖朝镜头左前方，右臂透视缩短至侧面总长度的约一半。不能画成侧脸。人物两脚有明显前后纵深。'
strand='画内只有零散的香槟金色光质微粒和几段极细的金丝，被透视压成一股发亮的狭长缎带。绝不画面向镜头的圆形或闭环。亮带有颗粒的远近散焦与肢体遮挡。'
fix={
'glint':(1006,'Wide',68,hero+'正侧面全身。十几粒白色小十字星光集中聚在发顶正上方一掌高的空气中，最大闪点正对头顶，仅有这一个很小的星团。手指方向、手臂、腰间及头顶左右其余天空都没有任何光点。'),
'iceback':(1006,'FieldBack',86,'完全正背。机位在他背后正中，视线正对后脑和脊背垂直中心线，两肩对称，脸不可见。右手往画面深处正前方伸出去，透视让整条右前臂都被右肩遮挡。双脚前后错开，脚尖朝画面深处。'+ice),
'icetop':(1006,'FieldTop',86,'摄影机在头顶正上方九十度向下，严格正俯视地面。正中央看到头顶发髻和短小的两侧肩头，脸、下巴、前胸、腰封与腿部大半均被遮挡。右手从右肩朝画面左边伸出，两只靴尖前后错开，衣摆压在大腿上。无地平线。'+ice),
'clean':(1006,'Wide_Body',86,'以第四张真人照片为底严格保留人头高度、双脚落点、脸和构图，去掉所有星点。横幅内人头在画高约四分之一处，靴底在画高约九成处。黑带尾只有两根。自然光下，空气和衣服周围干净，没有任何魔法特效。'+hero),
'iceend':(1006,'Wide',146,returning),
'iceangle':(1006,'FieldThree',86,oblique+hero+ice),
'begin':(1008,'Wide',43,'施术前，没有任何光效。侧面全身。右手立在本人鼻尖前，肘朝下，食指中指并在一起指向正上方的天，手腕微曲，特别注意指向是竖直向上。左掌横在自己胸口托住右手腕，双臂都弯曲收在脸前，不能朝外伸。'),
'first':(1008,'Wide',72,hero+'正侧面全身。只有一个由细密的明亮金色颗粒构成的正圆，围绕胸腹，顶端在眉骨附近、底端在膝盖上方，直径是人物高度的约七成。头巾和两脚明确在圈外。没有第二个环。'),
'last':(1008,'Wide',94,hero+'正侧面全身，环已大幅向内收拢。只在胸腹前剩下一个小的残缺金圈，稀疏、断裂、将要熄灭。上沿至多到眼睛附近，下沿高于膝盖，直径是人物身高的约六成。腿边、靴子、发束周围无光，绝对没有包围全身的大圈。'),
'gangend':(1008,'Wide',146,returning),
'front':(1008,'FieldFront',78,'正前方平视，演员胸口、眉眼正对镜头，手指正指向相机，透视压缩。'+hero+strand+'金色窄带在演员左肩一侧沿身前直立，基本垂直，顶部高于头顶，落在脚边。'),
'back':(1008,'FieldBack',78,'完全正背，后脑马尾背影，不能见到脸。两肩水平等宽，从脊背正后方沿手臂看，食指指向镜头远处，双脚朝远处。'+strand+'窄带竖直，居中略偏画左，从头顶上方一直延伸到靴边。'),
'top':(1008,'FieldTop',78,'用无人机正交俯拍，镜头垂直地面，只看到头顶发髻、双肩上缘、向画左伸出的手指、脚尖与地面投影。地平线和正脸都不可见。'+strand+'稀薄窄光带横向穿过地面上方，略斜，从画面约三成宽处经过角色腰旁到画面七成宽处。'),
'three':(1008,'FieldThree',78,oblique+hero+'两组由细密金色颗粒构成的瘦长竖椭圆，一大一小，长轴竖直。外圈从头顶上方到脚下，内圈从肩膀到大腿，两环真实透视遮挡。')
}
for alias in ['first','last','gangend','front','back','top','three']:
    _,v,t,note=fix[alias]
    fix['spirit'+alias]=1009,v,147 if t==146 else t,note
def shoot(k,edition="g02",old="g01",extra=""):
    n,v,u,note=fix[k]
    key=f'{v}_{u:04}'
    cinema=stage(n)/'cinema'
    out=cinema/edition/(key+'.png')
    if out.exists() or (home/f'stills/k{n}'/edition/(key+'.txt')).exists():return
    image=pose(n,u,v.split('_')[0],'Body'if v.endswith('_Body')else'Composite',ca.editions[n])
    prev=cinema/old/(key+'.png')
    assert prev.exists() and image.exists()
    src=ca.lighting[n]+'只有米色衣服的男主一个人，全身构图。腰间一只结，结下刚好一长一短两根布带。无兵器。把图三当作取景器，完全沿用机位和该秒动作，不改变视角和手臂。'
    if n==1009:
        image=pose(n,u,v,'Composite','life03')
        src+='远处冷蓝褐色山脊，近处一棵老松和结霜的湿岩。'
        if u==72:note+='禁止画围着腰带的横弧。金色小星芒都附着在单独竖圈上。'
        if u==94:note+='胸前的微小残弧只看见三成。画面外圈没有任何大光圈。'
    explain(n,out,image,'依实看意见纠正摄影机方向、裸动作景别或招式时序。'+note+extra,prev)
    make_image(n,edition,key,image,src,note+extra,[cinema/'g01/Wide_0086.png']if k=='clean'else[])
if __name__=='__main__':
    for k in sys.argv[1:]:
        try:shoot(k)
        except Exception:traceback.print_exc()
