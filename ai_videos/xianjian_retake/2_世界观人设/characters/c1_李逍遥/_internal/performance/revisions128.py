"""New photographed arrangements after checking both the original call and its recovery.

Not a retry loop. Each approved new arrangement is named once. Preserve all old
images, requests, service responses, and freeze the reason / reference change first.
"""
from cinema import home,card,make_image,sha
from release import stage
from sky_cinema import pose
import care_cinema as ca, effect_stills as fx
import sys,datetime as dt,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.service_request import RequestLog
# old edition, revised beat, new edition, staging note
changes={
'back':(1004,'g01','FieldBack',86,'g02','用同一刻的彩色背机代替白模定层。严格正背，能看见黑发束背侧、米色罩衫背缝、腰封，脸不可见。金色粒从后腰两边向内卷，粒子和左近山溪之间有清楚的景深。'),
'top':(1004,'g01','FieldTop',86,'g02','举升到头顶正上方，地面是画面全部背景。用同刻彩色空间标定替换白模。顶视只见发束顶、肩头和两臂、两靴之间的石板，金色细屑集中向身周。'),
'heal':(1004,'g02','Wide',98,'g03','固定平视，男主还在弓步，并未退回。前臂向画左探，左手压在腰侧。金屑已灭，只有两缕极淡的金线在衣带结下方交叉。背后岩壁与靴边都没有发光形状。'),
'paper':(1007,'g02','Wide',97,'g03','已改用 mark04 的全新符纸位置。纸在近侧蓝衣防守者腹前，与他的双肘留出空气。竖直窄长米白纸片、朱砂纹，外沿三道断开的赤金圆弧。所有蓝衣人维持双拳戒备，不后仰。右边的米色青年保持指向画左的剑指。'),
'raise':(1007,'g01','Wide',43,'g02','按 mark04 的新版左下轮廓。起势，右手食中二指垂直立在自己口鼻前，左掌贴腕，双肘曲。离出手尚早。蓝衣人拳未动。全幅无符纸、无光效。'),
'belt':(1012,'g02','Wide',86,'g03','衣饰continuity。腰封深黑粗布横裹，右前腰打一个小结，结下面仅有一长一短两条扁黑布带，分别能看清两个末梢，腹部中央不要余带。沿用标定图的弓步并指。头顶和肩上方是疏星，无闭合大环。'),
'breath':(1015,'g01','Wide',43,'g02','画面切在出手之前。男女群演都不出现，只有演员本人。右肘必须弯曲，右手剑指向上竖在自己鼻尖前，左手托住手腕，两手都收在自己的脸前，未向前伸出。全幅无光效。'),
'inner':(1015,'g01','Wide',72,'g02','第一圈金线已在向内压缩，黄金细屑聚成比前一阶段厚的环，中心对着腰以上，面积明显小于参照图四的环，只占从上臂至腰封之间。切勿覆盖头顶或双膝。右臂平伸。'),
'step':(1009,'g01','Wide',60,'g02','保留前脚刚踩实和右手刚发出的瞬间。双脚前后错开，膝盖略低，眼神随指尖向前。'),
'soft':(1010,'g01','Wide',45,'g02','左边同伴在低处，右侧男主未伸手，两手靠近自己的口鼻，右手食中二指向上，左掌护腕。身体重心向前脚移动。无光环。'),
'wind':(1013,'g01','Wide',43,'g02','石面微湿，衣带下垂将动未动。起手两手在眉眼之前，右手两指朝上，左掌在右腕。没有可见发光图案。'),
'shrink':(1015,'g01','Wide',94,'g02','内圈消失了。只余不足一圈、很细的赭金小碎点，紧贴肩与腰，范围不超过两侧肩宽，眼睛随平伸的手向左。没有整圆。'),
'wine':(1014,'g01','Wide',239,'g02','固定远景。本拍不要地面上的敌人。用新的酒神补光带出体量，地面前景清洁，左方保留波退后的湿痕。'),
}
def audit(target):
    events=[]
    for block in RequestLog(target).path.read_text('utf-8-sig').split('\n{')[1:]:
        if target.name not in block:continue
        row=json.JSONDecoder().raw_decode('{'+block)[0]
        if Path(row.get('target',''))==target:events.append(row)
    return events
def proof(target,receipt):
    rows=audit(target)
    first=[e for e in rows if e['operation']=='image_gen'and e['event']=='request']
    assert len(first)==1
    code=first[0]['request_id']
    if target.exists():
        assert 'rc=0' in receipt and sha(target) in receipt
        return code+' 旧图保留；按已签意见修订。'
    failed=next(e for e in rows if e['request_id']==code and e['event']=='error')
    item=next(e for e in rows if e['operation']=='download_original' and e.get('request',{}).get('original')==code)
    lookup=next(e for e in rows if e['request_id']==item['request_id'] and e['event']=='error')
    assert '404' in lookup['error'] and 'rc=1' in receipt
    assert ('timed out after 1800' in receipt and 'HTTP 409' in failed['error']) or ('failed' in receipt and '请求' in receipt)
    return code+' 原兼容命令以错误结束，原输出下载记录 '+item['request_id']+' 返回 404。旧请求保留；以下另做新取景。'
def revised(choice):
    n,old,view,b,v,note=changes[choice]
    stem=f'{view}_{b:04}'
    original=stage(n)/f'cinema/{old}/{stem}.png'
    fresh=stage(n)/f'cinema/{v}/{stem}.png'
    local=home/f'stills/k{n}'
    if fresh.exists()or(local/v/(stem+'.txt')).exists():return
    prior=proof(original,(local/old/(stem+'.log')).read_text('utf8'))
    peak=fx.peaks[n] if n in fx.poses else ca.peaks[n]
    ref=stage(n)/f'cinema/g01/Wide_{peak:04}.png'
    if choice=='inner':ref=ref.with_name('Wide_0060.png')
    if choice=='belt':ref=home.parents[1]/'_internal/recast_X48/eye_review/X48B.png'
    if choice=='heal':ref=ref.with_name('Wide_0060.png')
    if n in fx.poses:
        cal=pose(n,b,view,'Composite',fx.versions[n])
        ambient=fx.settings[n]
        if choice=='wine':ambient=ambient.split('对面')[0]
        descr=fx.poses[n][b]
    else:
        cal=pose(n,b,view,'Composite',ca.editions[n])
        ambient,descr=ca.scene(n,b,view)
    assert cal.is_file() and ref.is_file(),(cal,ref)
    if choice in ('belt','heal','paper','breath','inner','raise','soft','wind','shrink'):descr=''
    with (home/'_internal/电影修订原由.jsonl').open('a',encoding='utf8') as out:
        out.write(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),item=n,original=str(original.relative_to(stage(n))),check=prior,change=note,reference=sha(cal),output=str(fresh.relative_to(stage(n)))),ensure_ascii=False)+'\n')
    make_image(n,v,stem,cal,ambient+'末图仅作服装色调与环境参考，前一张标定图确定机位和动作。',descr+note,[ref],actor=choice!='wine')
if __name__=='__main__':
    for job in sys.argv[1:]:
        try:revised(job)
        except RuntimeError as exc:print('保留本次回执，待核对。',exc,flush=True);break
