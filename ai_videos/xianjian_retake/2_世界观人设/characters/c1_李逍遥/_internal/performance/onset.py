"""New camera studies and explicitly identified corrections, recorded against the previous take."""
from practical128 import explain,stage,pose,home,make_image,field,tools
from counter_stills import environment
from stage_pages import lookup
import traceback,sys
def take(n,view,time,old,version,notes,setting=None,costume=True,refs=None,sole=False):
    key=f'{view}_{time:04}'
    c=stage(n)/'cinema';target=c/version/(key+'.png')
    if target.exists() or (home/f'stills/k{n}'/version/(key+'.txt')).exists():return
    if n>2000:rev=lookup(n)
    else:
        from recap import current
        rev=current(n).name
    cal=pose(n,time,view,'Composite',rev);assert cal.is_file()
    former=c/old/(key+'.png') if old else None
    if setting is None:
        setting=environment(n)
        if n in (2001,2002):
            setting=field[n]+tools[n]+'两名成年男子，米衣高马尾青年，及一位深蓝色短袍、束深色头巾口鼻蒙黑布、灰布中袖黑腕套的年轻武者。衣物与武器完好。双方排练，不见血，不留伤痕，无发光、刀风或火花。只按图三的相对位置和摄影机视角。'
        else:setting+='只拍米衣青年这一个演员，从头到靴的全身。没有武器，没有其他人。腰结只在本人右前，后背腰带平整。'
    if refs:refs=[c/q if isinstance(q,str)else q for q in refs]
    if sole:refs=[former,cal] if not refs else refs
    explain(n,target,cal,notes,former)
    make_image(n,version,key,None if sole else cal,setting,notes,refs,False if sole else costume)
def film(job):
    known={
    'thirtyfive':(2001,'Wide',35,'g02','g03','全景横拍。画面左侧是蓝衣人，竖起双拳，两手空。画右米衣青年左手收腰，右手在前胸高度握铜格剑，右肘还弯曲着，右肩尚未完全转开。钢剑呈一条清楚的斜线向左上方高挑，和水平线成三十五度，剑尖比对方的头顶还高一点点。剑尖在两人中间偏左的空中，在胸前一臂之外。全剑与双方身体之间能看见完整的雪山背景空隙。剑尖不接触对手和衣服。两人都能看全双脚，站位错开。'),
    'contact':(2001,'Contact',38,'g01','g02','取图三的越肩反打近景。米衣青年在画面最左边面朝画面右方，右肩右手离摄影机最近，持剑从左往右平掠到画面右侧蒙面蓝衣人腰带上方的外袍。画面右侧是蒙面人左肩、面罩与上身，正对画面左方，双手空拳在自己胸前。剑锋贴近蓝色短袄下缘，在腰带上方三指处，尖端完整清晰，停在衣料前面。摄影机只拍两人腰部以上。'),
    'three':(2001,'FieldThree',38,'g01','g02','高位、由蓝衣男子背后向米衣青年的斜前方取景。山脚雪地占据大半幅。蓝衣人全身的背、后脑和两肩在画面下方偏左前景，双拳空，后脑和背部对着摄像机。米衣青年站在右上方远一点的位置，半弓步，胸前交领大面积朝镜头，左手弯到髋旁，右手握细长钢剑，剑尖几乎指向镜头，透视缩短，擦向近处蓝衣人腹部外侧，位于腰带上边三指，剑尖被腰侧挡住一部分。二人从头到靴清楚完整，呈明显前后纵深。'),
    'herb':(2005,'FieldFront',55,'g01','g02','正前方稍高位看这个青年，肩线平行画幅。完整全身在画面中间，身高只占画高一半，周围留足雪地。额前有零散发丝，眼睛落向手心，自己右手在画面左侧放在胸骨前拢着一撮干绿草叶。左臂弯在腰前，左掌贴着自己腹部。衣襟贴草叶处只有一小片拳头大小的暖白柔亮反光，图三同一部位。没有圆形，没有火星或光带。')
    }
    take(*known[job])
if __name__=='__main__':
    for item in sys.argv[1:]:
        try:film(item)
        except Exception:traceback.print_exc()
