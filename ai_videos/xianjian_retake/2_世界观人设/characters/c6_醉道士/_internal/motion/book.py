"""c6 的读者页。只投影原有证据和 Unity 实测产物，不写登记与审批。"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
from evidence import (BASE,C,dest,ROOT,HOME,HOME_R,stamp,names,decode,load,digest)
from visible129 import rows,proofs,path as visible_path
import os,csv,hashlib,json,math,re,datetime
from chart import plot
M=HOME
HOST='http://127.0.0.1:8766'
def local(p):
    p=Path(p).absolute()
    assert p.is_relative_to(C) and '..' not in p.parts,p
    return p.relative_to(ROOT).as_posix()
def web(p):return HOST+'/file/'+local(p)
def media(p):return HOST+'/api/media?path='+local(p)
def ref(p,txt):return f'[{txt}]({web(p)})'
def filelink(p,txt):return f'[{txt}]({media(p)})'
def inline(p,txt,width=884):
    assert p.is_file(),p
    thumb=M/'web'/(p.relative_to(C).as_posix()+f'.{width}.jpg')
    pic=thumb if thumb.is_file() and thumb.stat().st_mtime>p.stat().st_mtime else p
    return f'[![{txt}]({media(pic)})]({web(p)})'
def unite(mp):
    return '　·　'.join(ref(p,k) for p,k in mp)
def textfile(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    s=s.strip()+'\n'
    if not p.exists() or p.read_text(encoding='utf-8-sig')!=s:
        tmp=p.with_name('.'+p.name+'.'+str(os.getpid())+'.tmp')
        tmp.write_text(s,encoding='utf-8',newline='\n')
        tmp.replace(p)
def alias(src,dst):
    assert src.resolve().is_relative_to(C) and dst.resolve().is_relative_to(C)
    assert src.is_file()
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.is_file():
        if digest(src)!=digest(dst):raise ValueError(f'版本路径已存在，禁止覆盖 {dst}')
    else:os.link(src,dst)
def cover(i,img,version):
    d=dest('k600'+str(i))
    target=d/f'{d.name}_peak_v{version}.png'
    alias(d/'ref'/'film'/img,target)
    return target
def head(cue):
    d=dest(cue)
    return d/(d.name+'.md')
def source_set(cue):
    return list(dict.fromkeys(k for a,k,t,fields in rows if a==cue))
def proof(cue):
    lines=['## 原作证据','',
           'F 从 0 计。图下记变化帧的实际显示时间。对白取读得清的画面，触发帧另见事件表。点图看全幅。原声未录，查看版保持上一幅直到下一次画面变化。','']
    for i,(c,key,title,fields) in enumerate(rows,1):
        if c!=cue:continue
        frames,labels=decode(fields)
        src=visible_path(i)
        movie=HOME_R/'baseline'/key/'play.mp4'
        lines+=[f'### {title}','','**'+ref(movie,names[key]+' · 连续原速')+'**　'+ref(HOME_R/'repeat'/key/'play.mp4','独立复现')+'　'+ref(C/'实机索引.md','各轮与操作')+'','',inline(src,title),'']
        for j in range(0,len(frames),4):
            lines+=['　·　'.join(f'F{f} {stamp(key,f)} {label}' for f,label in zip(frames[j:j+4],labels[j:j+4])),'']
    return '\n'.join(lines)
def archive_main():
    intro=f"""# 酒剑仙 · 实机复玩索引

{unite([(C/'behavior.md','表演与连戏'),(C/'skills/README.md','技能目录'),(C/'交付核对.md','交付核对')])}

**每个片名都能在正式管理界面打开原速画面。** 此处是 Pal98 本机游戏素材。固定机位的 Unity 排演和电影美术在各自的动作页。

## 先选剧情

| 事件 | 基线 | 再入档 | 起始场景 / 地图 | 可操作队伍角色号 | 存档副本来源尾段 |
|---|---|---|---|---|---|
"""
    body=[];entries=[];state=[]
    for k,name in names.items():
        bp=HOME_R/'baseline'/k
        r=load(bp/'receipt.json')
        start=r['initial']
        ref1=ref(bp/'play.mp4','从头播放')
        ref2=ref(HOME_R/'repeat'/k/'play.mp4','复现')
        short='/'.join(r['source'].split('_internal/')[-1].split('/')[-3:])
        body.append(f"| {name} | {ref1} | {ref2} | {start['scene']} / {start['map']} | {'、'.join(start['party'])} | "+chr(96)+short+chr(96)+' |')
        seq=' → '.join(r['inputs'][3:-4])
        state.extend([f"### {name}",'',f"在场景 {start['scene']} 的 ({start['x']}, {start['y']})，面向 {start['direction']}。操作 "+chr(96)+seq+chr(96)+'。',''])
        for id,src in start['party'].items():
            state.append(f"- 角色 {id}，等级 {src['level']}，体力 {src['hp']}/{src['maxhp']}，真气 {src['mp']}/{src['maxmp']}。装备栏顺序 "+'／'.join(map(str,src['gear']))+'。')
        state.extend(['',f"存档 SHA-256　{r['save']}",''])
    meta=load(HOME_R/'baseline'/'teach'/'receipt.json')
    text=intro+'\n'.join(body)+f"""

从项目已保留的触发前原档复制到 c6 独立目录，读 1 档、输入、另存 2 档。使用原版 98 柔情版数据和项目 SDLPAL 采集器。程序为 {meta['engine']}，SHA-256 为 {meta['exe']}。每个副本独立记录可执行程序、数据包与存档摘要。这里只证明所走的剧情、选择和战场。

- G 带方向数字、停留点和交互键 x。U 为物品，C 为对话选择。战斗用采集器按顺序给出 A 指令，实际执行看 player、对象与场上结果。没有拍到逐格翻菜单，不能据此证明所有术的最早可选节点。
- 主角色号 0 为逍遥，1 为灵儿，2 为月如。队列位置和人物编号分读。醉道士未在这些可操作位出现。first、trial 专门用于查弟子能力。森林自动或指定战斗行动和战后剧情出手分别认定。
- 原始 320 × 200 变化帧用毫秒表计时，帧间隔不固定。F 号不能除以 50 换算。连续查看版为 640 × 400、50 fps、H.264、无声，按 20 ms 取最近已经显示的一帧。开头与过场黑场、场景溶变、等待对话的静帧保留。未插值、重演或补帧。
- 每条的原件在本人物目录下 """+chr(96)+'_internal/motion/replay/批次/代号/'+chr(96)+"""。frames.dat 和 scan.csv 是原始画面与时钟，inputs.txt 为完整按键，events.tsv 与 selection.tsv 为引擎记录和事件摘录，receipt.json 保留来源、起止状态、装备、技能、物品、时间及完整性摘要，video.json 标出查看片的码流和 SHA-256。仅供本机取证。各动作的证据条来自基线，另轮时间须独立读取。

## 受控对照

| 改动 | 观看 | 观察到的差异 |
|---|---|---|
| 门前不交桂花酒 | """+ref(HOME_R/'control/drink/play.mp4','同档再问')+""" | 保留物品 272，没有随后的饮尽与起身。 |
| 河边先答不救 | """+ref(HOME_R/'decline/canal/play.mp4','停在第一次答复')+""" | 不能当作角色死亡分支。基线再触发后改答救。 |
| 禁地第三轮换普攻 | """+ref(HOME_R/'control/trial/play.mp4','同队同场')+""" | 前两术照旧，保留酒。能见武器连击。对手行为、后续指令和结算不作严格单变量推断。 |

## 各次原片和工作参考

按开录时刻排列。此表记录可回看的采集次数，审稿轮次另见各页。日期和时刻用本机时区。摘要显示前 12 位，完整值保留在每条随附记录。

| 批次 | 存档代号 · 播放 | 开录 | 原件 F | 查看版秒数 | 画面摘要 | MP4 摘要 |
|---|---|---|---:|---:|---|---|"""
    for p in HOME_R.glob('*/*/video.json'):
        clip=load(p);q=p.parent;key=q.name;batch=q.parent.name
        info=load(q/'scan.json');r=load(q/'receipt.json')
        assert clip['source']==info['raw']
        entries.append((r['start'],f"| {batch} | {ref(q/'play.mp4',key)} | {r['start'][5:19].replace('T',' ')} | 0–{info['frames']-1} | {float(clip['stream']['duration']):.3f} | {info['raw'][:12]} | {clip['sha256'][:12]} |"))
    text+='\n'+'\n'.join(line for _,line in sorted(entries))+'\n\n## 基线存档与操作\n\n'+'\n'.join(state)
    textfile(C/'实机索引.md',text)
    print('原片',len(entries))
def qload(rev,cue):return load(M/'takes'/rev/cue/'quality.json')
def outpath(rev,cue,base=None):return dest(base or cue)/'ref'/'unity'/rev/(cue if base else '')
def prep(rev,cue,title,base=None):
    take=M/'takes'/rev/cue
    out=outpath(rev,cue,base)
    q=qload(rev,cue)
    assert q['cue']==cue
    out.mkdir(exist_ok=True,parents=True)
    for file in ['Master.png','Front.png','Side.png','Back.png','ThreeQuarter.png','Top.png','Detail.png','Contact.png','bare.png','core.png','white.png','color.mp4','white.mp4']:
        src=take/file
        if src.suffix=='.mp4':assert digest(src)==q['tracks'][src.stem]['sha256']
        alias(src,out/file)
    if not (out/'analysis.png').exists():plot(take,title,q['peak'],out/'analysis.png')
    for p in sorted(take.glob('f????.jpg')):alias(p,out/p.name)
    print('投影',rev,cue,q['frames'])
    return out
if __name__=='__main__':archive_main()
