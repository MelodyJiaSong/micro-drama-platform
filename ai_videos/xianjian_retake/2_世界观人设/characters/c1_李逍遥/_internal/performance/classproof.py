"""Trace the first fight in each local route from the genuine learn/checkpoint save.
This supplement never replaces the frozen animation inputs or a reviewer's verdict.
"""
from pathlib import Path
from functools import lru_cache
import json, os
from PIL import Image
from recap import card, pathmd, doc, link as existing, idx, home, LEARN, facts, titles
from baseline import info, picked
from pal import repo,sha

RUNS = [
    [1004,"first_01_class","first_01_classcheck"],
    [1001,"first_03_class","first_03_classcheck"],
    [1005,"first_04_cb","first_04_cbcheck"],
    [1006,"first_04_icecb","first_04_icecbcheck"],
    [1007,"first_07_class","first_07_classcheck"],
    [1008,"first_08_cb","first_08_cbcheck"],
    [1009,"first_10_class","first_10_classcheck"],
    [1002,"first_12_class","first_12_classcheck"],
    [1010,"first_17_friend","first_17_friendcheck"],
    [1011,"first_17_join","first_17_joincheck"],
    [1012,"first_18_zclass","first_18_zclasscheck"],
    [1013,"first_18_fclass","first_18_fclasscheck"],
    [1014,"first_18_class","first_18_classcheck"],
    [1015,"first_20_c","first_20_d"],
    [1016,"first_22_c","first_22_d"],
    [1017,"first_26_f","first_26_g"],
    [1003,"first_34_a","first_34_b"],
]
VIA = {
    1004:['first_01_guests','first_01_offer','first_01_town1','first_01_town2',
          'first_01_village','first_01_ill','first_01_isle'],
    1005:['first_04_checkpoint'],1006:['first_04_checkpoint'],
    1002:['first_12_checkpoint'],
    1011:['first_17_checkpoint','first_17_manor','first_17_butterfly','first_17_market'],
}
CUTS = {
 1004:(201,220,'李逍遥本人从 148 恢复到 150。','客栈醒来时已会。沿途未进战，仙灵岛遇敌后先防御等待受伤，再给自己施术。画面报 2，不能把菜单的 75 当成每次实加值。'),
 1001:(4356,4367,'双敌同场，只有被选中的一人由 350 降到 271。','传艺后的客栈一战。斜行剑影连续越过同一人，另一人仍为 350。区别于万剑诀的三目标覆盖。'),
 1005:(905,909,'弹窗写明获得 333 文钱。','林月如被触及时短闪，体力保持 600。F909 的钱数属于这次探取。战后金钱、其他对手的物品与此分记。'),
 1006:(925,941,'目标是李逍遥自己，画面从点光过渡到淡影。','与飞龙探云手从同一个读卷后的存档分开进入。灵儿先用回梦，轮到李逍遥由本人施放冰心诀。这次没有待解除的异常，单凭白影不能证明解除了某一状态。'),
 1007:(576,587,'单敌符光显形，体力由 630 降到 476。','李逍遥从仙术菜单选中天师符法。竖符与环在对面蛇身前显现，消耗体现在施术者的真气。'),
 1008:(284,304,'李逍遥身前出现圆环，敌方两处悬光未被选中。','菜单注明七回合。这次记录验证初学后的自施和扣气。持续回合与武器增伤须另查连续回合。'),
 1009:(169,192,'灵儿由 228 恢复到 264，实加 36。','施术者真气减少，收环与数字落在灵儿身上。菜单写 220，本次只差 36 点便满。'),
 1002:(6171,6178,'三敌同场，均出现伤害数字。','三名敌人起始体力各 32。落剑后同时显示 213、210、211 三个伤害值。结算按目标分别登记，体力低于零的中间数值不能当作还剩体力。'),
 1010:(145,168,'月如由 325 恢复到 412，实加 87。','选己方第二位。画面中的受术者是林月如，人物编号 2，菜单的目标序位为 1。施术和受术在两个位置完成。'),
 1011:(2153,2182,'成功出手，收取失败。另有 18 级成功实例。','京城获得紫金葫芦后，第一战对上林天南。浅色魂影浮起后显示“失败　没有效果”，对方体力仍为 10000。该次不能计作收取成功。'),
 1012:(636,657,'月如在后，李逍遥自施后身形转淡。','传艺后的雪地战，从同一蜀山存档单独开始。这里验证选中与出手，连击与回合长度另看实战记录。'),
 1013:(642,655,'点光围身，李逍遥转为淡影。','本次真气只扣 8 点，之后另有酒神。这里只截取李逍遥自施仙风云体术至数值回写，敌人的饮酒姿势不算召唤效果。'),
 1014:(674,701,'菜单显示 1 点，本次 316 点真气全部耗尽。','酒神显形后举起巨坛，左侧两名饮酒者均结算。传艺对话所说的次数上限和这次实际耗用分开取证。'),
 1015:(124,137,'李逍遥自施，真气由 339 降到 321。','20 级战后存档进下一战。此段只证明初学后可以施放。随后另使酒神，不能将后来的真气变化归给真元护体。'),
 1016:(130,151,'剑身横贯三敌前方，三者体力各自回写。','第一名敌人 600→259，第二名 900→565，第三名 650→330。随后使用酒神，表中只列天剑自己的消耗。'),
 1017:(121,131,'队伍脱离战场，返回雪地地图。','敌方三者体力未变。战斗结果码 65535，F131 回到地图，停在地图 163 的坐标 736、336。此段没有把回场后的第二次遭遇拼进来。'),
 1003:(163,191,'剑神先显形，随后飞剑覆盖三敌。','第一名敌人 600→82，第二名 900→389，第三名 650→155。剑神出手时三敌均未倒下，战后胜利还包含后续行动。'),
}

def read(a):
    return a.read_text('utf-8-sig')

def link(at,dst,caption):
    if dst in {idx/'初学实测.md',idx/'_internal/初学实测.json'}:
        return '['+caption+']('+Path(os.path.relpath(dst,at)).as_posix()+')'
    return existing(at,dst,caption)

def take(key):
    return home/'takes'/key

@lru_cache(None)
def checked(key):
    a=take(key)
    metadata=json.loads(read(a/'capture.json'))
    assert metadata['take']==key and not metadata['rc'] and metadata['owner']=='c1',key
    assert metadata['edition']=='98 柔情版'
    verify={'inputs.txt','events.tsv','console.txt','frames.dat','2.rpg'}
    if metadata['source']!='new':
        verify.add('1.rpg')
        assert metadata['save_sha256']==metadata['files']['1.rpg']==sha(repo/metadata['source']),key
    for fn in verify:
        assert sha(a/fn)==metadata['files'][fn],(key,fn)
    events=[l.split('\t')[5:] for l in read(a/'events.tsv').splitlines()]
    assert not any(t[0] in ('reset','key_error','suspend') for t in events),key
    p0=[tuple(map(int,t.split()[1:])) for t in read(a/'console.txt').splitlines() if t.startswith('p0 ')]
    assert p0
    return metadata,p0[0],p0[-1],events

def route(n):
    return ['inn128_b' if n==1004 else LEARN[n-1001],*VIA.get(n,[])]

def record(n,a,b):
    k,name=facts[n-1001][1:3]
    trail=route(n)
    origin,start,after,_=checked(trail[0])
    if n==1004:assert origin['source']=='new' and k in start[11:]
    else:assert k not in start[11:] and k in after[11:],(n,trail[0])
    previous=trail[0]
    for section in trail[1:]+[a]:
        prev=checked(previous)
        meta,initial,end,events=checked(section)
        assert repo/meta['source']==take(previous)/'2.rpg' and meta['save_sha256']==prev[0]['files']['2.rpg']
        assert initial==prev[2] and initial[0]==after[0] and k in initial[11:],(section,initial,prev[2])
        assert meta['resources']==origin['resources'],(n,section)
        if section!=a:
            assert not any(t[0]=='battle' for t in events),section
        previous=section
    second=checked(b)[0]
    assert (meta['utc'],meta['pid'])!=(second['utc'],second['pid'])
    for prop in ['source','save_sha256','resources','exe_sha256']:
        assert meta[prop]==second[prop],(a,b,prop)
    for fn in ['1.rpg','inputs.txt','console.txt','events.tsv','frames.dat']:
        assert meta['files'][fn]==second['files'][fn],(a,b,fn)
    x=(take(a)/'2.rpg').read_bytes()
    y=(take(b)/'2.rpg').read_bytes()
    assert len(x)==len(y)
    delta=[i for i,(a1,b1)in enumerate(zip(x,y)) if a1!=b1]
    battles=[t for t in events if t[0]=='battle']
    results=[t for t in events if t[0]=='result']
    assert len(battles)==len(results)==1,(n,battles)
    assert int(results[0][1])=={1017:65535,1011:0}.get(n,3)
    v,m=info(n,a)
    cost,selected=picked(v)[k]
    q,w,headline,note=CUTS[n]
    assert int(battles[0][-1])<=selected<m['first']<q<w<=m['last']<=int(results[0][-1])
    assert m['mp0']-m['mp1']==(m['mp0']if n==1014 else cost)
    assert any(t[0:4]==['player','0','3',str(k)] and int(t[-1])==m['first']for t in events)
    def hp(slot):
        return [int(next(x[2]for x in events if x[0]==flag and x[1]==str(slot)and x[4]==str(m[phase])))for flag,phase in [('hp_pre','first'),('hp_post','last')]]
    if n in (1004,1009,1010):
        slot,values={1004:(0,[148,150]),1009:(1,[228,264]),1010:(2,[325,412])}[n]
        assert hp(slot)==values
    if n in (1001,1002,1005,1007,1011,1016,1017,1003):
        assert [(h,j)for _,_,h,j in m['foes']]=={
            1001:[(350,271),(350,350)],1002:[(32,-181),(32,-178),(32,-179)],
            1005:[(600,600)],1007:[(630,476)],1011:[(10000,10000)],
            1016:[(600,259),(900,565),(650,330)],1017:[(600,600),(900,900),(650,650)],
            1003:[(600,82),(900,389),(650,155)]}[n]
    return dict(n=n,key=a,check=b,k=k,title=name,level=initial[0],cursor=selected,show=cost,head=headline,note=note,
        battle=int(battles[0][-1]),result=int(results[0][-1]),offsets=delta,markers=[selected,q,w],m=m),v
def fingerprint():
    """Read the local recorder's Win95 save layout. No editing, no masking changes."""
    from build_input import engine
    q=engine/'global.c'
    segment=read(q).split('typedef struct tagSAVEDGAME_WIN')[1].split('DWORD')[0]
    declarations=[line.split('//')[0].strip() for line in segment.splitlines() if line.strip().startswith('WORD ')]
    assert sum(1+line.count(',')for line in declarations[:-1])==17
    assert 'rgwReserved2[3]'in declarations[-1]
    return dict(file=q.relative_to(repo).as_posix(),sha256=sha(q),format='tagSAVEDGAME_WIN',words=17,unused=[34,35,36,37,38,39])

def stage_line(at,key,matter):
    dest=take(key)
    record=checked(key)[0]
    links=' · '.join(link(at,dest/filename,label)for filename,label in [
        ('capture.json','采集与摘要'),('inputs.txt','按键'),('console.txt','队伍'),
        ('events.tsv','事件'),('frames.dat','原帧流指纹')])
    return f'|{matter}|{key}|{record["pid"]}|{links}|'

def screen(at,v,number,label):
    path=at/'初学实测'/f'{v.folder.name}_F{number}.png'
    path.parent.mkdir(exist_ok=True,parents=True)
    image=v.image(number)
    if not path.is_file():
        image.save(path)
    with Image.open(path)as img:
        assert img.mode==image.mode and img.size==image.size and img.tobytes()==image.tobytes()
    return path,link(at,path,f'{label} · F{number} · {v.ts[number]/1000:.3f} 秒')

def show(o,v):
    n,key,nm=o['n'],o['key'],o['title']
    lv=o['level']
    m=o['m']
    at=card(n)/'ref'
    hops=route(n)
    pics=[screen(at,v,num,label)for num,label in zip(o['markers'],['本人菜单','动作与效果','本次结果' if n in (1004,1005,1009,1002,1010,1011,1017) else '后续画面'])]
    page=[f'# {nm} · {lv} 级初学实测','',
        link(at,pathmd(n),'回到技能')+'　'+link(at,idx/'初学实测.md','17 招并查')+'　'+link(at,at/'原作观察.md','对照正式动作依据'),'',
        '**'+o['head']+'**','',o['note'],'',
        '|本人选中|出手事件|回写事件|菜单 MP|本人 MP|首次遇敌|本战结束|',
        '|---|---|---|---:|---:|---|---|',
        f'|F{o["cursor"]}|F{m["first"]} · {m["t"]/1000:.3f} 秒|F{m["last"]} · {m["end"]/1000:.3f} 秒|{o["show"]}|{m["mp0"]} → {m["mp1"]}|F{o["battle"]}|F{o["result"]}|','',
        '以下三幅保留 320 × 200 原帧。本次入场采集的第一帧记为 F0，出手与数值回写是事件位置，动作的落点仍看画面。','',
        '|'+ '|'.join(label for _,label in pics)+'|','|---|---|---|',
        '|'+ '|'.join('!'+label for _,label in pics)+'|','']
    o['pictures']=[dict(file=p.name,sha256=sha(p))for p,_ in pics]
    if n==1011:
        success=at/'hu_forest'
        page+=['## 何时真正收走','',
            '18 级的双目标森林战中，第一只体力由 17 归零，第二只仍为 15。原作分拍记录了收取、数值回写和退场的先后。另一次虽把对手打到 26，仍未收走。','',
            link(at,success/'hu_forest_real.mp4','查看森林成功实例')+'　'+link(at,at/'结算后退场.png','退场原帧')+'　'+link(at,at/'失败仍显.png','失败时也有显形'),'']
    page+=['## 从哪一份存档进入','',titles[n-1001],'',
        '从这一条路线的'+('全新游戏'if n==1004 else '习得后存档')+'继续。中途存读档只用于分段。逐段核对前份出档与后份入档的完整 SHA-256、本人等级、装备与技能清单，直到下列首战，途中没有其他战斗记录。两次实测从同一份最后的入战前存档分别启动。','']
    if n==1004:
        page+=['村中曾尝试装备编号 209，游戏报告物品缺失，装备未改变。入岛时已装备编号 201 与 236，沿途清单中均有气疗术。','']
    if n in (1005,1006,1012,1013,1014):
        page+=['同一事件新增的招式分别读档验证。各条记录是不同分支，每条只统计本页展示的施放。','']
    page+=['|节点|采集名|进程|证据|','|---|---|---:|---|']
    page.extend(stage_line(at,t,('新游戏'if n==1004 else '习得')if i==0 else f'续存 {i}')for i,t in enumerate(hops))
    page.extend([stage_line(at,key,'首战'),stage_line(at,o['check'],'同档复玩')])
    page+=['','两次进程的入档、按键、控制台、战斗事件、原始帧流均逐字节一致。'+
        ('战后另存的差异只在未用保留区，偏移为 '+ '、'.join(map(str,o['offsets']))+'。两份均按原样保留。' if o['offsets']else '两份战后存档也一致。'),'',
        link(at,idx/'_internal/初学实测.json','各段摘要与回写值')+'　'+link(at,at/'复玩索引.md','动作取材索引'),'']
    doc(at/'初学实测.md','\n'.join(page))
    row=link(idx,at/'初学实测.md',nm)
    return f'|{lv}|{row}|'+link(idx,pics[0][0],'F'+str(o['cursor']))+f'|F{m["first"]} → F{m["last"]}|{m["mp0"]} → {m["mp1"]}|{o["head"]}|'

def build():
    layout=fingerprint()
    rows=[];report=[]
    for item in RUNS:
        o,v=record(*item)
        try:
            assert set(o['offsets'])<=set(layout['unused'])
            rows.append(show(o,v))
            hops=route(o['n'])
            o['segments']=[dict(key=tag,**{k:checked(tag)[0][k] for k in ['pid','utc','source','save_sha256','exe_sha256','files']})for tag in [*hops,o['key'],o['check']]]
            report.append(o)
            print(item[0],o['title'],len(hops),'段',o['level'],'级',o['offsets'],flush=True)
        finally:v.close()
    assert len(rows)==17 and sorted(r['n']for r in report)==list(range(1001,1018))
    delta=[r['title']for r in report if r['offsets']]
    detail=idx/'_internal/初学实测.json'
    doc(detail,json.dumps(dict(scope='各路线习得后首战与同档复玩，非全局最早',layout=layout,checks=report),ensure_ascii=False,indent=1))
    page=['# 李逍遥 · 初学后的第一战','',link(idx,idx/'习得时间线.md','返回习得时间线')+'　'+link(idx,idx/'README.md','个人技能')+'　'+link(idx,detail,'存档与帧流核对')+'　'+link(idx,home/'classproof.py','复核程序'),'',
          '**17 招均在本路线习得等级由李逍遥本人选中并出手。** 点招名可以查看三张原帧、前后相接的存档和同档复玩。点菜单帧可直接看当时的可选项。','',
          '飞龙探云手有取钱弹窗。灵葫咒在 17 级能用，林天南身上仍显示失败，18 级森林战才录到成功收取。酒神的菜单显示 1 点，本次实际耗尽 316 点真气。','',
          '|等级|技能|菜单原帧|出手 → 回写|本人 MP|画面与数值|','|---:|---|---|---|---:|---|',*rows,'',
          '## 如何判断“第一战”','',
          '选定的每条分支都从角色初始清单、习得事件或战后升级的原存档开始。取途中未发生其他战斗的第一场，先看本人菜单，再对照李逍遥的出手事件与该动作后的回写。同场可以先防御、由同伴先动或等到受伤再施术。','',
          '同一次传艺新增几招时，分别读档进入同一战，不能把分支拼成一次连续通关。这里没有推定所有玩法的最早时刻，也不按显示特效推定收取、解状态或持续回合已达成。','',
          f'17 对独立启动的实测均核对到相同的入战存档、操作、事件、控制台与原始帧流。{len(delta)} 对战后另存文件在偏移 34–39 的未用保留区有差异，涉及'+'、'.join(delta)+'。差异位置、原始摘要和程序结构依据均保留，未改写存档。','',
          '这一组补充初学阶段的使用条件。每招的表演时钟、五向视图和已签复审仍对应技能卡所列的正式实机基线。']
    doc(idx/'初学实测.md','\n'.join(page))
    print('checked',len(report),'pairs,',len(delta),'different saves,',len(checked_keys(report)),'unique sessions')
def checked_keys(records):
    return {segment['key']for r in records for segment in r['segments']}
if __name__=='__main__':build()
