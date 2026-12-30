"""Stage references from spray03. No transfer of the retired padded-rod study."""
from exchange_stills import *
from release import sha
import json,datetime as dt
beats_now={
2:'三步外戒备。青衣人右手在腰侧提着扁圆朱红色小酒坛，嘴闭合。青年弯着右肘提起剑，还没有交锋。',
29:'青衣人抢进，仰头举起暗红酒坛，右手从下托坛颈，唇碰坛口，喉结吞咽；没有飞溅。青年只略抬高剑，没有主动刺。',
38:'深蓝衣的来人放下朱红小坛，右手把坛子撤到身侧偏后的低处。他的脸还在向前探，口前喷出一小道白色混着飞珠的酒液，直达米色青年的左腕处。能看清酒液的起点就是嘴，绝不能画成酒坛口出水。李还没有后仰，剑在右手里。',
45:'深蓝衣人嘴前的白流收成零散飞沫，朱红小坛仍在举坛者右手并已离开嘴。青年吃力，眼睛闭住，收胸后让，左臂护腹，右手仍然握剑。两人离得近。',
83:'深蓝衣人已经退回原地，右手的红酒坛放低。近处青年沉肩收肘重新提剑，护住自己的中线。地上酒液未干，空中没有水滴。'}
def shoot(b,v='Wide'):
    n=2003
    key=f'{v}_{b:04}'
    primary=stage(n)/'cinema/g02/Wide_0038.png'
    record=home/'stills/k2003/g02'/f'{key}.txt'
    if record.exists():return
    ref=pose(n,b,v,'Composite','spray03')
    proof=home/'_internal/电影修订原由.jsonl'
    notes='旧版 cuts05 的软锤被独立复核退回。实机 F142 举坛，F143 口前白流。改用已复审的 spray03 标定，不复用旧衣架、旧图或旧动作。'
    with proof.open('a',encoding='utf8')as output:
        output.write(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),item=n,check=notes,reference=sha(ref),output='cinema/g02/'+key+'.png'),ensure_ascii=False)+'\n')
    env=field[2003]+'武打排练的真实电影画面，两位成年男性。米衣青年持一把八十厘米青钢剑，深蓝衣的粗壮男人面色红润，鬓发凌乱，穿蓝色短袄，扎灰布头巾，能看清嘴，右手只有一只巴掌大的朱红陶酒坛，绝无手柄。保持视轴、脚步、接触和后让。只有两人、一把剑和一只收口小坛。'
    extra=[]
    if b!=38 or v!='Wide':
        assert primary.exists()
        env+='第四张只取衣服、陶坛质感、雪地和光照。曝光不变，动作、相机及构图看图三。'
        extra=[primary]
    text=beats_now[b]+angle.get(v,'固定机位，两人从头到脚。米色青年在画右，正面朝画左，右手持剑，左手空。')+'无血迹，不加额外神光。腰结在本人右前方，垂下一长一短两带。'
    make_image(n,'g02',key,ref,env,text,extra)
if __name__=='__main__':
    if sys.argv[1]=='lead':shoot(38)
    else:
        for b in [2,29,45,83]:shoot(b)
        for v in angle:shoot(38,v)
