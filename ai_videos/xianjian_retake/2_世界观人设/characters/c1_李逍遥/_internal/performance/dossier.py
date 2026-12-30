"""Bind only reviewed-on-disk game recordings and Unity candidates to the native single-skill Markdown."""
from pages import *
from baseline import *
from pathlib import Path
import re, csv

def anchor(n,text,target):
    d=card(n)
    return link(d,d/target,text)
def menu_frame(n):
    k=facts[n-1001][1]
    with Frames(take('menu34')) as v:
        return [(i,mp) for t,e,x,mp,y,i in v.events if e=='cursor' and y==1 and x==k][-1]
def receipt(n,rev):
    p=bundle(n,rev)
    if not (p/'SHA256SUMS').exists():return ''
    checks=list(csv.reader((p/'一致性.tsv').read_text('utf-8-sig').splitlines(),delimiter='\t'))[1:]
    same=[k for k in checks if k[0].endswith('.png') and k[1]==k[2]]
    assert len([k for k in checks if k[0].endswith('.tsv') and k[1]==k[2]])==2
    out=f'独立副本逐帧读取，关节与相机表一致，重绘抽比 {len(same)}/6 张逐字节相同。'
    diff=[k for k in checks if k[1]!=k[2]]
    if diff:out+='差异为'+'、'.join(k[0]+'（'+k[-1]+'）' for k in diff)+'。'
    out+='见 '+link(card(n),p/'一致性.tsv','六帧实测')+'。'
    t=home/f'k{n}_{rev}_原速播放.tsv'
    if t.exists():out+=' '+link(card(n),t,'播放用时')+'。'
    return out+'\n\n'+link(card(n),p/'SHA256SUMS','文件清单')+' SHA-256 '+sha(p/'SHA256SUMS')+'。'
def history_table(n,rows):
    d=card(n)
    lines=['# '+facts[n-1001][2]+' · 逐版复核','', '李逍遥资产组 · Codex 主会话自检。F 指各自录制的原帧，U 指本招 Unity 时间，均从 0 起。实机重走使用原存档的私有副本。','',
           '|版|同版图组|导出后重走|进程|本次 F|施术到结算 ms|结论与修订理由|','|---|---|---|---:|---|---|---|']
    for rev,key,change in rows:
        pack=bundle(n,rev)
        path=pack/'说明.md'
        if not path.exists():
            art=home/'renders'/rev/f'k{n}'
            path=next(iter(sorted(art.glob('angles/Hero_Composite*.png'))),None)
            if path is None:path=next(iter(sorted(art.glob('*.png'))))
        v,m=info(n,key);v.close()
        cap=read(take(key)/'capture.json')
        lines.append('|'+rev+'|'+link(d,path,'对照')+'|'+link(d,d/'ref'/key/'原速记录.md',key)+f'|{cap["pid"]}|{m["first"]}–{m["last"]}|{m["t"]}–{m["end"]}|'+change+'|')
    return '\n'.join(lines)
def make(n,rev,availability,scope,lead,adapt,rows,extra='',blind='',appendix=''):
    d=card(n)
    k,name=facts[n-1001][1:3]
    m,cost=menu_frame(n)
    q=readonly_score(n)
    assert q['sourceSkill']==k
    art=bundle(n,rev)
    main=panel(n,rev)
    if n==1014:main=main.replace('ref/g542_a/g542_a_real.mp4','ref/g542_a_return/g542_a_return_real.mp4')
    gate='本组替身候选，精模与正式批准版均空缺。独立验收和用户确认分别登记。Web 接入未完成。'
    doc(pathmd(n),'\n'.join(['# '+name,'',f'李逍遥 · c1 · 青年 X48B-01 · k{n} · 仙术 {k} · {scope} · 菜单 {cost} MP','',main,'',lead,'',
        '　'.join([link(d,d/'ref/原作观察.md','原作与逐帧依据'),link(d,d/f'ref/menu34_F{m}.png','选单'),link(d,d/'ref/refs.md','初查线索'),'[逐版复核](版本记录.md)',link(d,d.parent/'造型依据.md','人物依据'),link(d,d.parent/'README.md','个人技能目录')]),'',
        '## 习得与适用','',availability,'',extra,'','## 复演要点','',adapt,'','## 验收','',gate,'',blind]).strip())
    lines=[history_table(n,rows),'','## 当前自检','',receipt(n,rev),'',adapt,'',appendix,'','## 独立复审','',blind or '当前版未审。自检、重开与导出后重走均不计独立通过轮次。','',gate]
    doc(d/'版本记录.md','\n'.join(lines).strip())
    print(n,rev,name,m,cost)
def god():
    make(1003,'s03','全敌',
        '本组练级路线从 33 升至 34 级，战后 F342 出现「李逍遥练成剑神」。[习得](ref/习得.png)。34 级从仙术菜单点选并施放，真气 493→429，三敌分别扣 518、511、495。早期梦境、他人的招式和天剑都不能证明此时之前可用。',
        '先看右侧的人。逍遥近脸起式，白发长袖的高大人形渐实，随后骤然压低并向左上并臂。满幅斜剑在这一拍出现，八个画面相位重复三次，三敌在末尾同拍出数。',
        '裸动作 U25–43 进身、合手。手别、迈步、袖口与重心是复演设计。U54 后青年泛白。U60 后另一个主体显现，白袍、浅发、红结和下摆大轮廓来自原画面，眉髯、布料、足位和青色地反光是设计。U117 到 U132 先移足再压身，原画面只给出突变前后。U133 起斜剑以 32 个 Unity 帧为一个循环，沿左上方向经过前后景。上下入画点是为保持原版方向和屏幕覆盖设置的采样位，场内模型数不作原作剑数。U226 三个练习靶分别让肩，U244–301 将画面交还给本人。回位后原片左侧开始下一次敌人行动，右侧停在本人结束姿态。',
        [('s01','shen_post01','近景显形轮廓被裁，手与脸难读，退回。'),('s02','shen_post02','初步露出手和脸。主视觉前景靶脚出框，交接时两层透明图案重合，须修。'),('s03','shen_post03','拉开主机位，三靶入框。调整袖口与双腕高度、银发主体前侧机位、回交遮罩及移足起点。移动期间服摆和脚尖关系仍须独立检查。')],
        '实测 [显形顺序](ref/显形次序.png)　[尺度参照](ref/尺度.png)　[八相](ref/飞剑八相.png)　[再次复现](ref/shen_check/原速记录.md)。场地无现成镜头前提，角色给出可换环境的工作坐标。使用时保留同时交接和全域覆盖，不能剪成逐敌三次攻击。',
        appendix='一根脊柱和两组独立上肢驱动显形主体。发绳、银丝、衣缘和内外层剑光是次级要素。核心层关闭后保留完整青年轨道，包含原作遮挡时段的衔接设计，不能推定本体在原作中做了这套隐蔽动作。')
def heaven():
    make(1016,'t02','全敌',
        '本组 21→22 级战后 F342 获得天剑。[习得](ref/习得.png)。另从 34 级私有档选中施放，真气 493→449。三敌同一拍扣 371、364、348。',
        '一把斜悬大剑先金黄、再亮白，停住后压低，钢色露出来才朝左上飞。它掠过后排，前排也受影响。原画面没有分裂、旋转或回收。',
        'U26 踏入，U42 手近脸。U60 起从我方一侧淡入长剑，U89–119 保留亮白停顿，U132 降色，U144 读取横格和全刃，再从 U146.3 开始沿刃轴出发。U166 后三靶统一作短促反应。U184–241 显回逍遥。厚度、刃面凹槽、金属粗糙程度、短尾雾、地面投影和肩甲照亮是电影设计。固定全景按每 2.5 帧一次原作位置推进，子帧间做线性补间以便三维预演。实机片保留原帧。前排反应保留范围结果，未以剑尖逐个穿过三人解释。',
        [('t01','tian_post01','时序和全景保留。沿剑轴看去正面被压成极小截面，背面近柄切边，修改辅助机位。'),('t02','tian_post02','正面从刃轴略偏下读轮廓，背部相机后退，主机位、轨迹、停顿和反应时刻不改。')],
        '[逐幅位置](ref/掠阵.png)　[再次重走](ref/tian_replay/原速记录.md)　[木剑对照](ref/tian_wood/原速记录.md)。原片中青年和同伴一起淡去。练习场保留本人和三名受方，未代做伙伴的退场轨。',
        appendix='U144 是飞出前，正、侧、背以剑为拍摄主体。另在 U43 留六张本人起手。横格、剑尖和地面参照均可在 Unity 单独检查。白形阶段本就缺少刃纹，不能提前用钢色覆盖。')
