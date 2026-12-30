"""Build the in-game evidence under each native skill directory. Lossless raw stream remains in takes."""
from catalog import *
from frames import folder
from pathlib import Path
import csv,sys,subprocess, itertools
# before and after relative to onset, milliseconds. Onsets are engine event cues, not impacts.
NAMES="yu_base wan_base shen_base qi_hurt long_base bing_base fu_base gang_base ning_hurt yuan_hurt hu_forest zui_base feng_base g542_a protect_base tian_base escape_base".split()
LEARN="m_yu1 level12 level34 new_c1 m_book1 m_book1 fight07 fight08 fight10 level17_b m_hulu1 m_shu1 m_shu1 m_shu1 level20 level22 level26".split()
CASES={1001:['yu_dawn','yu_second','yu_3'],1002:['wan_3'],1003:['shen_replay'],1004:['qi_base'],1005:['duel_base'],1009:['duel_base','ning_base'],1010:['yuan_base'],1011:['hu_success','hu_fail'],1012:['g542_a'],1013:['g542_a'],1014:['wine_direct']}
# F0 in production is 0.52 s before the engine magic cue. Raw references include menu and recovery handles.
def info(n,key=None,occurrence=0):
    k,title=facts[n-1001][1:3]
    key=key or NAMES[n-1001]
    p=folder(key)
    f=Frames(p)
    ev=f.events
    magic=[row for row in ev if row[1]=='begin_magic' and row[2]==0 and row[3]==k]
    try:t,_,_,_,target,first=magic[occurrence]
    except: f.close();raise
    end,_,_,hp1,mp1,last=next(row for row in ev if row[0]>=t and row[1]=='hp_post' and row[2]==0)
    _,_,_,hp0,mp0,_=next(row for row in ev if row[0]==t and row[1]=='hp_pre' and row[2]==0)
    foes=[(idx,kind,hp,next((new for ts,et,j,ki,new,b in ev if ts==end and et=='enemy_post' and j==idx),None)) for tt,e,idx,kind,hp,fr in ev if tt==t and e=='enemy_pre']
    begin=max(row[0] for row in ev if row[0]<=t and row[1]=='key' and row[2]==0 and row[3]==108)
    leave={1003:1820,1016:1820,1014:(3400 if mp1==0 else 2350),1017:1230,1011:1740}.get(n,700)
    start=max(0,min(t-1200,begin-480));stop=min(f.events[-1][0],end+leave)
    if key=='yu_dawn':start=min(start,t-3700)
    return f,dict(key=key,n=n,title=title,k=k,t=t,end=end,first=first,last=last,target=target,hp0=hp0,hp1=hp1,mp0=mp0,mp1=mp1,foes=foes,start=start,stop=stop)
def picked(v):
    ans={}
    for tt,e,a,b,z,i in v.events:
        if e=='cursor' and z==1 and i<v.n and v.ts[i]==tt: ans.setdefault(a,(b,i))
    return ans
def menu():
    with Frames(take('menu34')) as v:
        selections=picked(v)
        assert sorted(selections)==sorted(x[1] for x in facts)
        rows=[]
        for n,k,title,_,mp,*_ in facts:
            cost,i=selections[k]
            if mp:assert cost==mp,(n,cost)
            rows.append((i,f'{title}    MP {cost}'))
            v.image(i).save(card(n)/'ref'/f'menu34_F{i}.png')
        v.sheet(c/'skills/_internal/menu34.png',sorted(rows),3,1.6,title='李逍遥    /    34 级    原版战斗菜单   ·   以下为本组按键停留帧，选中项为黄色')
    return selections
def write_raw(n,key=None,slow=True,occurrence=0,suffix='',start=None,stop=None):
    f,meta=info(n,key,occurrence)
    k=meta['key'];clip=card(n)/'ref'/(k+suffix)
    clip.mkdir(parents=True,exist_ok=True)
    raw=take(k); t0,t1=meta['start'],meta['stop']
    if start is not None:t0=start
    if stop is not None:t1=stop
    assert 0<=t0<t1<=f.events[-1][0]
    source=read(raw/'capture.json')
    assert source['rc'] in [0] or not any(x[1] in ('key_error','suspend') and x[0]<t1 for x in f.events)
    assert sha(raw/'frames.dat')==source['files']['frames.dat']
    lines=['# '+meta['title']+' · '+k+suffix,'', '李逍遥 · c1 · 98 柔情版 · 320 × 200 · 有变帧率与同时间戳连帧。帧从 0 起。', '',
        ' · '.join(link(clip,raw/fn,txt) for fn,txt in [('capture.json','本次录制与摘要'),('inputs.txt','完整输入'),('console.txt','触发前后'),('events.tsv','时钟事件'),('frames.dat','原始流')]),'',
        f"角色对象 0，个人仙术 {meta['k']}，目标槽 {meta['target']}。−1 是全体。施术前后 HP {meta['hp0']} → {meta['hp1']}，MP {meta['mp0']} → {meta['mp1']}。伙伴先行或敌人动作须另查事件。", '',
        f"施法指令 {meta['t']} ms，下一幅上屏 F{meta['first']}。结算记录 {meta['end']} ms，下一幅 F{meta['last']}。两个事件均不代表接触时刻。",'',
        '战前至战后对照为本次施术两端的系统读数。负数保留引擎的有符号差额。','',
        '|敌槽|敌对象|施术前|施术后|','|---|---|---:|---:|']
    lines+=[f'|{a}|{b}|{q}|{s}|' for a,b,q,s in meta['foes']]
    lo=f.at(t0);hi=f.at(t1-1)
    lines+=['',f'原始流 F0–F{f.n-1}，SHA-256 {source["files"]["frames.dat"]}。工作片取 [{t0}, {t1}) ms，F{lo}–F{hi}。50 fps 按游戏时钟取最后一幅已上屏画面。慢速为 1/4，均无音轨、无补帧。单独核查同毫秒的过渡帧请查下表和全画面图册。','','[时间与帧对照](frames.tsv)','']
    with (clip/'frames.tsv').open('w',encoding='utf8',newline='') as tx:
        out=csv.writer(tx,delimiter='\t')
        out.writerow(['F0','game_ms','duration_ms','relative_to_cue_ms','unity_frame_50fps','same_tick_next'])
        for i in range(lo,hi+1):
            hold=(f.ts[i+1] if i+1<f.n else f.events[-1][0])-f.ts[i]
            out.writerow([i,f.ts[i],hold,f.ts[i]-meta['t'],round((f.ts[i]-meta['t']+520)/20,2),int(hold==0)])
    for speed in ([1,4] if slow else [1]):
        vid=clip/f'{k}{suffix}_{"real" if speed==1 else "quarter"}.mp4'
        if not vid.is_file():f.video(vid,t0,t1,50,speed)
        else:
            from math import ceil
            real=int(subprocess.check_output(["ffprobe","-loglevel","error","-select_streams","v:0","-show_entries","stream=nb_frames","-of","csv=p=0",str(vid)]))
            assert real==ceil((t1-t0)*speed*.05),(vid,t0,t1,real)
        lines+=['- '+link(clip,vid,'原速' if speed==1 else '四分之一速')+f' · 960 × 600 · {sha(vid)}']
    lines+=['','## 全画面索引','']
    for j in range(lo,hi+1,24):
        upper=min(j+23,hi)
        sheet=clip/f'F{j:04d}-{upper:04d}.png'
        if not sheet.exists():f.sheet(sheet,list(range(j,upper+1)),4,1,title=f'{meta["title"]}   /   {k}   ·   原帧   {j} – {upper}')
        lines.append(link(clip,sheet,sheet.stem))
    doc(clip/'原速记录.md','\n'.join(lines))
    f.close()
    print(n,k,meta['first'],meta['last'],t0,t1,flush=True)
def scan_n(n):
    k=NAMES[n-1001]
    with Frames(take(k))as v:
        if not (take(k)/'scan.json').exists():v.scan()
def all_baselines():
    menu()
    for n in range(1001,1018):write_raw(n)
    for n,variants in CASES.items():
        for key in variants:write_raw(n,key,False)
    write_raw(1011,'hu_forest',False,1,'_B')
    for n in range(1001,1018):scan_n(n)
if __name__=='__main__':
    all_baselines()
