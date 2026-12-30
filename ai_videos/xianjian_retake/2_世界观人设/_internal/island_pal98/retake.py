"""按各次独立审查修订定装。只通过已有图片委托入口，逐条验收来源，留存每次原件。"""
from stock import file,sha,root,verify,render,directions
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import json,sys

camera='一张横版16:9影院写实实景摄影，严谨复原同一建筑，无边框、无文字、无人、无水印、绝不是示意图或拼图。看得到材料天然的纤维与毛孔，光比细腻，电影摄影而非游戏画面。'
hall='这是一条九米长、只有九米长的室内门厅，通向横向更宽的正殿。前半部是宽3.71米的短方厅，无窗。画面中部有一道极其明确、近在眼前、占画面六成宽度的二道石门框，左右墙体各突然向内凸出65厘米，厚重矩形双线石门楣低垂，净宽2.41米高3.01米，框后仅有4米长的较窄走道，净宽2.59米。前宽后窄，阶梯式收口，不是等宽长廊。走道尽头没有门扇，没有台阶，进入横厅。所有墙壁为略暖的石青灰色细砂岩高大立板、浅浮起的竖向窄框、凸踢脚与门枋，包浆和开裂极轻，前段墙从顶到底实心。仅窄段的左右墙各三方窄小方格暗高窗，在3米以上，不用通长白亮天窗。顶为深木，地面必须换成明亮浅暖象牙米色磨砂大砂岩板，几乎无缝。居中铺一条鲜明低绒朱红毯，毯宽1.89米，左右各镶两道紧靠的极细浅金丝线，中间红色一指宽，素面无纹。窄处毯边距墙仅35厘米，宽处91厘米。红毯北端要在进殿前提前结束，距正殿门口还差约70厘米，露出干净的米白石地。墙脚微灰尘，主光从深处左上，保留暗部。'
hall_views={
 'front':'借原图青石、朱毯的质感，彻底重构建筑透视和光比。镜头在外门槛内，面向北方，视高1.51米，24毫米正平视。左右画边各五分之一是宽厅无窗暗墙和正对镜头的转角立框，中部二道石门像近景画框，石楣贴上缘。透过门只见短短数步的有窗窄廊和远端空旷浅色横厅，横厅比内廊亮，最远处深青灰竖向分格石墙，不出现任何神像陈设。近处朱毯下边占画幅约四成。去掉原图多余的砖缝与前厅高窗。',
 'reverse':'图一是新定的前向室内风格，图二只提供向外拍的方向。现在镜头反打180度，在殿口外两米看回南边的室外，站在狭窄走道一侧，眼高1.63米，29毫米。最前方是窄段有方格高窗的两壁，中景一层横梁通到宽一些的门厅。远端小矩形石门占画宽约14%，门内朱毯突然结束，门外绝无毯，能看见明亮阴天的卵石小路向画左方弯去、路外浓绿草坪、灌丛、远处整排开淡粉花的桃树，枝下见水和青山，不见建筑。不可做成密林山道。室内无树、无植被。',
 'side':'严格保持图一的建筑和材料，图二仅表示斜拍方向。摄影者贴紧左边实心墙面，从宽门厅内左侧，高1.25米，24毫米，偏向右约24度，看向窄廊对面的墙。画面最左1/5是贴近眼前的石框和立板，右侧一半是短廊三片连续高立板和顶上的小窗，透过偏左的二重门框能看到横厅地面和远墙右边一处窄长方通道。镜头离第二道门仅两米，门楣露一角，不能把透视拉长。朱毯自底边往画面左边去，毯北端截在门洞之前。无神像或家具。',
 'wide':'把图一的门厅用极广角15毫米矫正建筑摄影重新拍摄，低机位离地1.15米，微微仰拍。左右各约三分之一是宽厅实墙，低浮起的石青灰色竖边框延至地面，立板特别高，门内窄廊显得短。厚实的第二道门楣、上方两重小檐口和深色梁底完整入镜。中央透视的消失点偏左一点，毯边双线靠拢。远处只见横殿的浅米地和石墙，不拍到佛像。避免畸变。',
 'plan':'只取图一的表面质感与光色，另拍一张精确正上方剖开屋顶的垂直俯拍。不可见天花和梁顶，不用透视。北上南下。横幅一共宽22米、高12.45米。顶部20%是贯穿画面左右两边的横向浅暖米白色石地宽殿的南侧边缘，横殿主体被画面上边裁切在画外。下部80%居中一条竖直的狭道，侧墙笔直，有一个清晰的扩宽台阶，形如凸字，靠北的上半是净宽2.59米的狭廊，占图宽12%，靠南的下半是净宽3.71米的方厅，占图宽17%，两截各长4.4米。两壁是深色厚墙切面。正中朱红毯自下朝上延伸，不超过画高63%，宽占图宽8.55%，两侧各两根极细平行金线。毯上端距大殿地面尚有一段米灰色石地。下端衔接小门，门外露一截小径。走道左右两片均为很暗的建筑周边低草绿地与墙的阴影，无墙外房间、无屋瓦，也无供桌、雕像、家具。真实电影场地正射航拍质感，禁止平面图纸、数字标注。',
}

def shoot(name,view,edition,brief,refs):
    dest=file(name,view,edition)
    assert all(p.is_file() for p in refs) and dest not in refs
    if dest.is_file() or dest.with_suffix('.log').is_file():
        raise FileExistsError('原任务已留痕，请核实原委托 '+str(dest))
    print('委托',name,view,edition,[str(p.relative_to(root))for p in refs],flush=True)
    render(name,view,camera+brief,refs,'hd%02d'%edition)
    return dest

def group(jobs,limit=2):
    errors=[]
    with ThreadPoolExecutor(max_workers=limit)as pool:
        taskmap={pool.submit(shoot,*job):job[:3]for job in jobs}
        for task in as_completed(taskmap):
            try: task.result()
            except Exception as e:
                errors.append((taskmap[task],str(e)[:220]))
                print('待核实',errors[-1],flush=True)
    if errors: raise RuntimeError(errors)

def hallway(views,edition=8):
    jobs=[]
    for v in views:
        refs=[file('hallway','front',2 if v=='front' else 8)]
        if v in ('side','reverse'): refs.append(file('hallway',v,2))
        jobs.append(('hallway',v,edition,hall_views[v]+(hall if v!='plan'else ''),refs))
    group(jobs)

if __name__=='__main__':
    area,*shots=sys.argv[1:]
    if area=='hallway': hallway(shots)
    else:raise ValueError(area)
