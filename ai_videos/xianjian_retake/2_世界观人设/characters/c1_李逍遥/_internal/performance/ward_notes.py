"""Observed activation, target and follow-up on this installation. Freeze before posing."""
from observations import *
import numpy as np,hashlib,collections
codes={1006:'bing',1008:'gang',1012:'zui',1013:'feng',1015:'protect'}
learned={
1006:([98,206],'余杭 4 级，手卷 293 的使用前后对照。李逍遥的仙术表新增 307 和 377。灵儿在场不等于代学。冰心诀可指向健康的本人，观察健康人施术不能验证异常解除。'),
1008:([640,641],'fight08 胜利结算，7 升 8 后 F641 出现习得行。消耗 13。菜单的「威力加倍」与引擎实际攻击分别列。'),
1012:([1588,1590],'蜀山授艺 m_shu1，以传艺文字和角色清单互证，本人获得 390。战斗界面消耗 22。名称中的醉不代表当场饮酒。'),
1013:([1588,1590],'蜀山传艺 m_shu1，角色清单新增 393，实战可选。消耗 8。身法文字不能直接换算成人物每一步的播放速度。'),
1015:([339,340],'level20 升到 20 级，F340 出现习得。真元护体的受术者可以是同伴。消耗 18。')}
decisions={
1006:'健康自用、健康同伴两种均可选定且扣真气。没有伤害数字，也未观察到战斗中断。菜单列定身、昏睡、疯魔、咒封。健康对象既不算解除，也不算解除失败，异常待另验。表演保留短促呼吸、低肩、腕稳、逐渐聚焦。冰心二字不足以推导冰面、大雪或冰封。',
1008:'gang_probe 在 F147 写入状态 5 的 7 拍计数，F195 轮末仍读到 7，下次出手前读 6，最后一次轮末在 F474 读 1。普通对照 plain_probe 和加持各一次下一回合攻击，同样 roll=90，实扣分别 97 和 282。加持时 F204 的 swing 标记暴击。当前战斗代码在勇状态时强制进入暴击条件并乘三，另有随机取整等处理。不可把菜单「加倍」直接改写成每次伤害严格二倍或三倍。正片保留聚力时肘背压紧与压步，后续近战单独接。',
1012:'zui_probe 的状态 8 首次计数 5，F198 轮末开始递减，下一回合 F206 读 4。一次攻击指令产生两个挥击编号 0、1，F206 和 F215 实扣 94 和 97。未加持的 plain_probe 一次指令只见 0。F426 最后一次轮末读 1。施术时不挥剑，下一指令才两击。G542 里的同伴气剑指也不作为第二击。在共同起手后保持脚踝可转、收势带少量换重，为双击留衔接点。这处重心是表演设计。',
1013:'feng_probe 给角色 0 的状态 7 读到 9，F198 轮末读 9，F205 下一轮身法取值 384，余 8。F566 轮末读 1，归零后取值恢复 128。对照 plain_probe 同装备记录 128。项目运行的经典分支这里为 3 倍，菜单写加倍，保留差异。不能由此推断必躲、瞬移或加快三倍播放。前脚弹性与撤步后衣带的滞后是动作设计。',
1015:'protect_probe 状态 6 计数为 9，F193 轮末开始计减。F227 同一下未自动格挡的来招，护体计算前后 83→41，后续另见 10→5、1→0。F562 最后一拍轮末读 1。这是整数减半的计算环节，最终显示伤害还受最低伤害、格挡等条件影响。持续期间没有一直罩住人的巨盾，收身时略降重心、腰背稳定是改编。'}
def raw(n):
    f,m=info(n);clock=m['t']-520
    t=f.at(clock+1200);pre=f.frame(t-1)[80:175,135:211]
    masks=[];rows=[]
    for u in range(60,108,2):
        i=f.at(clock+u*20);img=f.frame(i)[80:175,135:211]
        delta=np.any(img!=pre,axis=2)
        y,x=np.nonzero(delta);assert len(y)
        masks.append(delta.tobytes())
        rows.append([u,i,f.ts[i],t-1,len(y),min(x)+135,min(y)+80,max(x)+135,max(y)+80,hashlib.sha256(delta.tobytes()).hexdigest()])
    f.close();return rows,masks
def save(n,fn,rows):
    with (card(n)/'ref'/fn).open('w',encoding='utf-8',newline='')as out:
        csv.writer(out,delimiter='\t',lineterminator='\n').writerows(rows)
def eventTable(n):
    k=codes[n]
    times=[['本次进程','原始后继 F','ms','只读观察','A','B','C']]
    for key in [k+'_probe',k+'_rear','plain_probe']:
        with Frames(take(key)) as f:
            for t,e,a,b,c1,i in f.events:
                if i>(245 if key.endswith('_rear') else 612):break
                if e in ('begin_magic','after','status','tick','roll','swing','blow','dexterity','incoming','guard','pre_ward','post_ward','result'):times.append([key,i,t,e,a,b,c1])
    save(n,'施术后续.tsv',times)
def freezeSkill(n):
    k=codes[n];dot=n in (1006,1012)
    base=k+'_base';rear=k+'_rear'
    ids,pre=learned[n]
    learn(n,ids)
    rows,masks=raw(n);ref=1012 if n==1006 else 1006 if dot else 1009
    assert masks==raw(ref)[1]
    save(n,'效果区.tsv',[['U','F','游戏毫秒','同刻前指 F','异点数','左','上','右','下','变化掩膜 SHA256']]+rows)
    eventTable(n)
    f,m=info(n);a=m['t']-520
    at=lambda u:f.at(a+u*20)
    sel=[i for t,e,b,_,z,i in f.events if e=='cursor' and b==m['k'] and z==1 and t<=m['t'] and f.ts[i]==t][-1]
    blocks=[(sel,'菜单',f'本人技能栏，当前选择 {m["k"]}，消耗 {m["mp0"]-m["mp1"]}，目标为本人。'),
        (m['first'],'起步','轮到李逍遥，前移。敌方待机仍在继续。'),
        ([at(42),at(58)],'合手','臂抬向面前，臂端朝上，看不出具体指节角度。不见饮用、换手拿武器。'),
        (at(60)-1,'前送','手臂指向画左。下一幅与这一幅时戳相同。')]
    if dot:
        blocks += [(at(60),'点起','头顶上方 x176–189、y94–101，一共 11 个新像素。没有从手向敌方射出的线。'),
            ([at(64),at(68)],'第一亮','冷灰偏蓝小点展成短十字，局部并在一起。位置略高于发顶。'),
            (at(72),'转暖','银灰与赭黄交替，外缘开始散开。'),
            ([at(76),at(80)],'散下','到达头顶两侧，U80 有 18 处八连通小区，分区不等于确切粒子总数。'),
            ([at(84),at(86)],'第二亮','从上往下，U86 变化最多，为 86 个像素，亮点从发顶跨到肩侧。'),
            ([at(88),at(92)],'低落','近肩、上身到腰下分布不齐，颜色又暖。'),
            ([at(96),at(100)],'下沿退','靠腿的下沿先减，头肩附近仍留稀点。'),
            (at(106),'末点','只在上身附近看清少量灰白或褐黄点。')]
    else:
        blocks += [(at(60),'首圈','约立面圆环从本人周围直接显出，中心靠近腰胯。'),
            ([at(64),at(68)],'亮缘','边缘增厚，米白、暗金与棕赭杂色在一圈上可分。'),
            (at(72),'收内','第一圈收向前身，不是水平朝下落。'),
            ([at(78),at(80)],'两层','出现更大、疏松的外圈和向里收的亮圈。'),
            ([at(86),at(88)],'交替','内层退，外缘稀疏，部分下沿铺到脚前。'),
            ([at(92),at(96)],'归入','断续的点圈靠近身体中央，方向向内。'),
            (at(106),'余点','衣襟前还见末尾细点。没有常驻的光壳。')]
    blocks += [(at(108),'退尽','外放形状已消失。'),
        ([at(110),at(118),at(130)],'泛白','受术轮廓泛白，逐渐退回，敌人与另一个队员没有同步变亮。'),
        (at(132),'还色','身体仍平送。无直接伤害或治疗计数。'),
        (at(152),'撤步','主角放下手回到阵位。下一名行动者独立计时。')]
    f.close()
    snap(n,base,list(range(rows[0][1]-1,rows[-1][1]+2)),'受术区连续帧',cols=6,scale=2.55,crop=(131,75,220,179))
    with Frames(take(rear)) as f:
        r=next(t for t,e,b,x,y,i in f.events if e=='begin_magic' and b==0)-520
        seq=[f.at(r+u*20)for u in [12,42,60,68,78,86,94,106,118,132,152,158]]
    snap(n,rear,seq,'换人受术',cols=4,scale=1.21)
    after=decisions[n]+'\n\n同刻前指作底片，原始坐标 x∈[135,211)、y∈[80,175)。取 U60 至 U106，每 40 毫秒一幅。24 张变化位置的二值掩膜与'+facts[ref-1001][2]+' '+NAMES[ref-1001]+' 逐张相同。仅指这个选区、此底片下的变化位置，颜色和实效仍须各验。[逐帧统计](效果区.tsv)　[同区原帧](受术区连续帧.png)　[目标换成同伴](换人受术.png)。\n\n持续与后续攻击见[只读事件](施术后续.tsv)和[观察器说明](../../_internal/战斗计数.md)。始帧指下一幅提交，数据写回不视为身体接触。'
    freeze(n,pre,blocks,after,[(k+'_probe','施术与后续'),(rear,'同伴对照')])
def note():
    d=c/'skills/_internal'
    a=home/'runtime/meter'
    keys=['long','gang','protect','feng','bing','zui']
    matches=[]
    for k in keys:
        x=take(k+'_measure')/'frames.dat';y=take(k+'_base')/'frames.dat'
        if not x.exists() or not y.exists():continue
        matches.append(f'- {k} 同输入复战，完全相同为 {sha(x)==sha(y)}。04 原始帧流 {sha(x)}，03 帧流 {sha(y)}。')
    doc(d/'战斗计数.md','\n'.join(['# 98 柔情版 · 只读战斗事件与控制组','','本组在人物目录另编 c1_meter04，附加仅读取战斗中间量的记录。正常读档与原生按键。共用游戏、脚本、存档主线与数值不改。后继帧索引可能落在下一张不同毫秒的原画上，时间一律按真实事件读数。',link(d,a/'observers.diff','观察点差分')+'　'+link(d,a/'inputs.json','编译输入')+'　04 SHA-256 '+sha(a/'c1_meter04.exe'),'',
    '对照组 '+link(d,take('plain_probe')/'capture.json','plain_probe')+'　'+link(d,take('plain_probe')/'events.tsv','事件')+'　'+link(d,take('plain_probe')/'inputs.txt','输入')+'。34 级同一入口副本，同伴防御。首轮分别防御或只改变选术与目标，下一轮主动攻击，然后防御观察状态消退。随机数的消费路径可能不同，比较同一计算阶段、同一输入基数，不擅认后续均为同一敌招。','',
    'after 是施术扣费后，status 是本人行动时，tick 是轮末递减前。三者的 A/B/C 为队伍人物编号、状态编号、剩余数。状态 5 天罡、6 真元、7 仙风、8 醉仙。begin_magic 的角色和目标按队伍位置，位置 1 在本档对应角色 2。dexterity 为角色、当前计算身法、仙风剩余数。roll 为攻击者、挥击序号、附加变化前伤害。swing 为攻击者、挥击序号、暴击标记。blow 为攻击者、敌槽、伤害。guard 为目标、代挡索引、自动格挡标记。pre_ward 与 post_ward 为角色、护体步骤前后数值、剩余数。pocket 为敌槽、物品号、剩余数，物品号为 0 时末列为钱。', '',*matches]))
if __name__=='__main__':
    note()
    for n in codes:freezeSkill(n);print('frozen',n)
