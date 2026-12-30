"""Produce c1's individual cards in the existing skills/k... layout."""
from build_input import repo,home,sha
from pal import g
from frames import Frames
from pathlib import Path
import json, collections, os, re
c=home.parents[1]
assert c.name=='c1_李逍遥'
drama=g.parents[2]
episode=drama/'episodes/ep01'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def rel(a,b):return Path(os.path.relpath(b,a)).as_posix()
def link(folder,path,txt):
    if not path.is_file():raise FileNotFoundError(path)
    return f'[{txt}]({rel(folder,path)})'
def doc(path,txt):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(txt.strip()+'\n',encoding='utf8')
def take(k):return home/'takes'/k
def control_path(folder,k):return link(folder,take(k)/'capture.json',k)
def game_link(i):return f'[G{i:03}](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=game&scene=G{i:03})'
def shot_link(key):return f'[{key}](http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2F{key})'
facts=[]
for row in """1001|345|御剑术|102|10|单敌|山神庙，醉道士示范后|m_yu1|3 级触发前仅气疗术，事件后新增 345，等级未变。|追踪立剑从何处显现、变向、穿过目标的残影与末帧。更换后排目标确认是否随目标偏移。|ep05_s6|ST4–7 逍遥看剑、请求拜师。悬剑的主体归醉道士。EP05 S7 ST2 为听诗。
1002|346|万剑诀|103|25|全敌|战胜结算，12 级|yu_base|原路线 11→12 跨赤鬼王之战。须回查加入时点，不能提前拍。|数剑尖进入画面的时刻与成列方式，分离高速残影和新一批剑，逐目标核对覆盖。|extra_s6|ST5 写剑群，未署技能名。ST6 才见土灵珠。若沿用该次升级路线须核查是否提前。
1003|363|剑神|-|-|待菜单验证|战胜结算，34 级|yu_base|战后等级检查出现 363，18 级列表中无此招。须看到正式加入、可选及施展。|同帧人物为尺，分别找躯干、手、头、兵器与受方，逐帧核查显现顺序及作用域。||当前主版未检出署名施放。不能借剑圣、天剑或梦中飞行替代。
1004|296|气疗术|96|6|我方单人，说明为 HP +75|山庙前已见|menu18|山神庙授剑前存档已有。初始、新游戏及早期实战需分别核对。|控制伤量与满血两种状态，区分施法者送手与受方回血上限，查能否治疗队友。|ep03_s1|早版林战装备说明写过调息，查主版是否保留，不能把吃果子算作施术。
1005|377|飞龙探云手|106|9|敌单人，偷物或钱|余杭，阅读家传手卷|m_book1|G085 与冰心诀同获。取到包袱和读卷分开。|看本体位移、手伸到何处、偷得与落空回报，不能把无物可偷写成伤害。|extra_s13|ST3–5 对应七剑情境，未点明偷取。EP07 S12 ST3–6 读卷。
1006|307|冰心诀|100|7|我方单人，解定身、昏睡、疯魔、咒封|余杭，阅读家传手卷|m_book1|4 级用手卷 293 新增 377 与 307，灵儿在事件前已有 307。|同名异人分开，正常目标与真实异常解除分开，先找异常结束的状态帧。|ep07_s12|ST3–6 读卷、停笑、回望。没有解除异常的镜头。
1007|349|天师符法|104|18|单敌|战胜结算，7 级|yu_base|7 级出现判定。检查天师符存量及无符反馈。|对照 66 号符前后数量，核对符体朝向、短闪和敌人动摇。背包直接用符另记。||没有本招署名镜。
1008|311|天罡战气|101|13|我方，菜单称七回合内武器攻击威力加倍|战胜结算，8 级|yu_base|8 级战后检查，G553 是实战线索，伤害差需要同一目标对照。|施术和紧跟的第一次物理攻击分两段，查能否改为队友，不能把增幅拍成即时剑击。||当前主版未明说天罡战气。
1009|298|凝神归元|98|18|我方单人，说明为 HP +220|战胜结算，10 级|yu_base|10 级判定。后园七剑分别记录每回合的疗伤与林天南的下一次进攻。|看在来剑前还是之后回复，数字单独标记，不能给被动防守补格剑。|extra_s13|ST3–5 守到最后，G465 的具体疗伤次数需对片。
1010|299|元灵归心术|99|40|我方单人，说明为 HP +500|战胜结算，17 级|yu_base|16→17 的既有路线包含连续三战，须定位到具体战次。|以不足 500 的伤量检查封顶，和凝神归元比较生效落点、色层和余韵。||当前主版未出现署名治疗。
1011|384|灵葫咒|107|24|敌单人，说明为体力低于四分之一时收入葫芦|京城，宋氏赠葫芦|m_hulu1|G422 对话后新增 384。领取、读取、尝试、成功分别登记。|同一妖物高血与低血比较，查文字、主体消失、位置及所得，收妖与击杀分离。|extra_s11|ST4 葫芦底咒文，只证习得情境。
1012|390|醉仙望月步|108|22|我方，五回合使用武器可连击两次|蜀山，临别传艺|m_shu1|G539 同次传三招，G542 是另一份战斗证据。|起效和随后连击拆开，分别看脚底、手部、残影、第二次落点。|extra_s16|ST5–6 临行与并列招名，未等同禁地复战原速。
1013|393|仙风云体术|109|8|我方，身法加倍九回合|蜀山，临别传艺|m_shu1|G539 与 370、390 一起加入，G542 第二次逍遥施术。|区分环身视觉、下一回合行动先后和摄像机位移。加速效果不能用全片变速替代。|extra_s16|ST5–6 为传招和组合预演。
1014|370|酒神|105|1|全敌，菜单显示 1，传艺说耗尽真气|蜀山，临别传艺|m_shu1|授艺页称酒神咒，菜单称酒神。师父说明九次和用酒，需与实际酒量、真气和累计次数分证。|区分施法者与显形主体，查是否真有举壶动作。逐个记录月如及敌人之间的插拍。|extra_s16|ST5–6 仅述三招。G542 是耗用独立支线，不能改写主线。
1015|310|真元护体|-|-|待菜单验证|战胜结算，20 级|yu_base|判定表有 310，当前 18 级菜单未见。|防护须用同一敌人的相同出招比对，查施加者和防护落点。||未找到主版署名施放。
1016|348|天剑|-|-|待菜单验证|战胜结算，22 级|yu_base|判定表有 348，与 346、363 分卡，18 级不可据此宣称可用。|记录最先可见的形状、相对人物尺度、剑群从属与落点，不以放大御剑术代替。||主版未检出署名天剑。
1017|392|金蝉脱壳|-|-|待菜单验证|战胜结算，26 级|yu_base|判定表有 392。可选场合、是否作用于全队及首领战限制需实测。|把法术和普通逃跑对照，检查场地恢复、我方离场顺序、战果与是否保留奖励。||没有署名退场镜。""".splitlines():
    n,k,name,fr,mp,*rest=row.split('|')
    facts.append((int(n),int(k),name,int(fr) if fr!='-' else None,int(mp) if mp!='-' else None,*rest))
def card(n):
    row=next(r for r in facts if r[0]==n)
    return c/'skills'/f'k{n}_{row[2]}'
def pathmd(n):
    p=card(n)
    return p/(p.name+'.md')
def menu_info():
    with Frames(take('menu18')) as m:
        for n,k,name,fr,mp,*rest in facts:
            if fr is None: continue
            _,_,obj,cost,enabled,idx=next(z for z in m.events if z[1]=='cursor' and z[-1]==fr)
            assert (obj,cost,enabled)==(k,mp,1)
            out=card(n)/'ref';out.mkdir(parents=True,exist_ok=True)
            m.image(fr).save(out/f'menu_F{fr}.png')
        m.sheet(c/'skills/_internal/menu18.png',[(r[3],r[2]) for r in sorted((r for r in facts if r[3]),key=lambda r:r[3])],cols=3,scale=1.6,title='李逍遥   /   蜀山禁地  ·  18 级战斗仙术选单    |    原帧按下标从 0 计')
def history(k,name):
    a=read(g/'_internal/s020_s119/action_frames.json')
    b=read(g/'_internal/s120_s219/action_frames.json')
    z=read(g/'_internal/field220/actions.json')
    rows=[(int(j['scene'][1:]),j['turn_ms']) for j in a if '逍遥' in j['title'] and j['title'].endswith(' · '+name)]
    rows += [(int(j['scene'][1:]),j['at']) for j in b if j['who']=='逍遥' and j['name']==name]
    rows += [(j['g'],j['ms'])for j in z if j['actor']==0 and j['kind']==3 and j['num']==k]
    return sorted(rows)
def write_first():
    menu_info()
    out=['# 李逍遥 · 个人技能目录','', '当前造型 **c1_X48B-01**，青年。只用定妆正脸及入选三视图定身份。角色卡与表情板限审看。角色动作由 Unity 制作，环境只读引用已选实例。','',
    '## 首次盘点','', '13 项已在禁地战斗菜单逐一选中。另 4 项由本次胜利后引擎实际执行的升级条件检查发现。共 17 项，保留判定候选，不提前记作能用。后续进展见逐招卡与人物总览。','',
    '[同一份菜单原帧对照](_internal/menu18.png) · [合击占位](合击待协作.md) · [取材与控制记录](../_internal/performance/takes/yu_base/capture.json)','',
    '|独立档案|对象号|首次盘点证据|剧情或等级|目标或提示|旧出手索引数|','|---|---:|---|---|---|---:|']
    for n,k,name,fr,mp,what,stage,ev,detail,test,shot,why in facts:
        sd=card(n); ref=sd/'ref';ref.mkdir(parents=True,exist_ok=True)
        hits=history(k,name)
        seen=f'菜单 F{fr} · MP {mp}' if fr else '战后条件检查'
        out.append(f'|[k{n} {name}]({rel(c/"skills",pathmd(n))})|{k}|{seen}|{stage}|{what}|{len(hits)}|')
        panel=f'[查看菜单原帧](ref/menu_F{fr}.png)' if fr else '初查菜单无此项'
        txt=f"""# {name}

李逍遥 · c1 · k{n} · 游戏对象 {k} · 青年 X48B-01

{panel}　[原作证据](ref/refs.md)　[返回个人技能](../README.md)

## 身份与进度

{stage}。{detail}

初查记录为{seen}。{what}。{'剧情别名为酒神咒。' if k==370 else '别名未另证。'}正式批准版与用户确认均空缺。

## 对照重点

{test}

## 剧情与分镜

{shot_link(shot) if shot else '零明确署名施放'}　{why}

## 版本与验收

初查时主视觉、五向图、固定全景、特效层、Unity 轨道与独立审查未齐。没有已批准的送拍输入。版本修订在本招目录独立保存。"""
        if not pathmd(n).exists():doc(pathmd(n),txt)
        lines=[f'# {name} · 原作定位','', f'《仙剑奇侠传》98 柔情版 · SDLPAL 项目录制时钟。{control_path(ref,ev)} · {link(ref,take(ev)/"inputs.txt","按键")} · {link(ref,take(ev)/"events.tsv","事件")} · {link(ref,take(ev)/"console.txt","队伍前后")}。','',detail,'',f'条件复核用 {control_path(ref,"yu_base")} 结束时的 level_check 事件。三项数值依次为技能对象号、条件等级、当前等级。条件成立、已学和首次出手分别记。']
        if fr:
            lines+=['',f'蜀山禁地，李逍遥回合向左选仙术、确认再移动光标。{control_path(ref,"menu18")} · {link(ref,take("menu18")/"inputs.txt","逐键输入")} · [F{fr} 原图](menu_F{fr}.png)。菜单显示 {mp}，{what}。全程 320×200 可变帧率，帧号从 0 计，原始画面 SHA-256 为 '+sha(take("menu18")/'frames.dat')+'。']
        lines+=['','## 既有记录交叉索引','',f'从 G020–119、G120–219 动作索引和 G220–558 逐次出手表查得 {len(hits)} 条本角色同招标记。以下均为各段局部毫秒，索引行仅供定位。不同复战与剪辑不得据此累加为本人复玩。','']
        byscene=collections.defaultdict(list)
        for ii,t in hits:byscene[ii].append(t)
        lines.extend(f'- {game_link(i)}　'+ '、'.join(map(str,t)) for i,t in byscene.items())
        if not hits:lines+=['无旧出手标记。不得据此认定未学或没有动画。']
        doc(ref/'refs.md','\n'.join(lines))
    out+=['','## 边界','', '2026-12-29 初查。梦中踩剑、教者示范、受招、物品效果及剧版手势独立登记。个人技能不按场次、造型或攻击目标重复计数。合击按本轮用户要求移出个人技能分母。未开放的剧情、未持有的装备与没有署名的动作仍须追查。']
    doc(c/'skills/README.md','\n'.join(out))
    doc(c/'skills/合击待协作.md',"""# 合击 · 等待其他人物

按本轮指令暂缓。仅保留逍遥为发起者的既有实测，不建合击预演，不计本轮个人技能或动作验收。

|合击|条件|本组留档|仅作接续线索|
|---|---|---|---|
|合体气功 386|铁护腕，同行月如|[实战](../_internal/performance/takes/combo_a/capture.json)|两人各减 9 HP，0 号敌人 540→431。后续战败。|
|雷神 320|佩雷灵珠 264|[实战](../_internal/performance/takes/thunder_a/capture.json)|两人各减 68 HP，双敌同时列入结算。|
|山神 336|佩土灵珠 267|[实战](../_internal/performance/takes/earth_a/capture.json)|两人各减 66 HP。|
|其他装备或其他发起人|因队伍与装备而异|[换装对照](../_internal/performance/takes/gear_check/console.txt)|待队友就绪再查。|

多人轨道、对方反馈、适用限制与独立担当待协作。没有把灵珠效果记为学得仙术。""")
if __name__=='__main__':write_first()
