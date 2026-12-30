"""Wine episode. Signed replacements use the precise original-view projection, never the earlier shot geometry."""
from practical128 import explain,stage,pose,home,make_image
from effect_stills import settings,poses
import traceback,sys
changes={
"mist":("Wide",76,"第一眼就能看出巨像未完全现身。巨人的脸、身体、酒瓮、衣料和双腿大面积半透明，远山和石阶的边沿应能清楚透过胸口、裤腿和酒坛看到。像反射在玻璃上的淡薄人影，巨人只有约四成不透明度，正在积聚而非实体。两名对手必须完全实在、清晰，不要把整个镜头泛白。"),
"clay":("Wide",126,"定格瓮底刚刚破碎的一瞬。巨人两手压住一个刚落地的赭色陶质半球，只有暗釉半壳自身的局部有两三道浅裂和极少陶屑，地面仍是一整片平静光滑湿润的玄武岩。巨人左右掌的重量压在瓮体两侧，没有砸穿岩石，绝不在地上出现任何黑线、分叉裂纹、坑洞或隆起。"),
"hit":("Wide",166,"米白披袄的巨人仍深蹲，手前只有散落棕陶残片。两名深靛蒙面练习者刚刚同时被余波顶得明显向后仰，鼻尖下巴都仰起，后背向后倾斜，手肘向两边失控松开。在每个人胸前衣服上分别落着一块清晰的暖金白冲击反光。两个人的反应均清楚可读，脚尚在湿石上，冲击过后无火光无烟。"),
"vanish":("Wide",239,"这块空旷的石坪上严格只有一人。固定侧面远景，画右一名身披象牙白布衣、青裤、白布绑腿的光头成年巨人，弯腰半蹲，指尖仍触地，腰背开始呈半透明，有落日逆光透过衣料。地面散落数片粗陶碎片。整幅左侧空旷无人。没有围观者，没有完好的罐子，没有任何光环。"),
"front":("FieldFront",117,"镜头完全在两位灰衣成年武者身后，沿着他们视线正对巨人胸口。巨人占中央偏上方，脸正对镜头，双肘对称，高举的陶瓮圆底正对摄影机，半遮脸，双脚左右分开，肩膀与胶片平行。前景两位身高相近的防守者都露出完整的背影，全身一左一右居近景，朝画面深处。三人形成前二后一的三角形。"),
"back":("FieldBack",117,"摄影机站在巨人正后方高处俯看，巨人正对远方，光头后脑、双肩、米色披布的背缝、腰背居画面正中，圆肚酒瓮的上半部分露在他头顶。两名小比例的对阵者身材被他遮住一半，在他前方远处靠中间，从巨人左肩外侧和右肘外侧各露出头和一点上身。近处绝不能有武者，近景只有巨人的背。"),
"three":("FieldThree",117,"前侧斜拍。巨人居画面中间偏右，面朝画幅左前方和镜头，露出胸口，双臂举酒瓮到唇。两位灰蓝衣防守者密集站在左下方的同一条纵深斜线上，最近一个人的背和后肩明显大一些，侧挡住前面一人的近侧手臂，前面一人仅露出背侧和四分之一侧脸。两人的身影有部分交叠，脚下位置前后错开，均为全身，禁止一字平排。")}
def work(k,ver='g02',former='g01'):
    v,u,detail=changes[k]
    c=stage(1014)/'cinema';label=f'{v}_{u:04}'
    target=c/ver/(label+'.png')
    if target.exists()or(home/'stills/k1014'/ver/(label+'.txt')).exists():return
    guide=pose(1014,u,v,'Composite','jug06')
    old=c/former/(label+'.png')
    assert guide.is_file()
    explain(1014,target,guide,detail,old)
    base=settings[1014].split('对面')[0] if u==239 else settings[1014]
    base+='画面满幅。以图一为唯一空间关系和机位依据。酒坛直径接近巨人胸宽，酒坛下方偏右手掌和左手掌朝上托举。' if u==117 else '实拍质感。'
    base+='光头壮年巨人约常人的1.8 倍高，粗犷古铜肤色，豁开前襟的象牙白粗布外套下暗褐色背心，青黑灯笼裤，白色绑腿布靴。没有少年或兵器。'
    refs=[]
    if k=='clay':
        refs=[old]
        base+='图二专取人物材质服装和寺外远山，不取地面。'
    elif u==117:
        base+='双手托着一只深栗色球腹陶瓮，仰头正喝。完整瓮体，没有裂纹和碎片，光线清楚。'
    make_image(1014,ver,label,guide,base,detail,refs,False)
if __name__=='__main__':
    for k in sys.argv[1:]:
        try:work(k)
        except Exception:traceback.print_exc()
