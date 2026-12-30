"""One fresh original-game process per changed observation. Compare the actual refresh track."""
from floor import *
from pal import run,inputs
def repeat(key,old,pairs,article='修订后复玩.md',context=''):
    original=raw(old)
    source=digest_take(old)
    lines=(original/'inputs.txt').read_text('ascii').splitlines()
    assert lines[:3]==['V1','R','?'] and lines[-1]=='Q'
    seq=' '.join(s.replace(' ',',')for s in lines[3:-1])
    assert inputs(seq).splitlines()==lines
    assert all(re.fullmatch(r'[.:?,a-zA-Z0-9_+;=\-/ ]{1,2000}|![0-9]{1,5}',v) for v in lines)
    fresh=source['source']=='new'
    if not raw(key).exists():run(key,'new' if fresh else str((original/'1.rpg').resolve()),seq,verbose=False)
    now=digest_take(key)
    assert all(now[v]==source[v] for v in ['exe_sha256','save_sha256','resources','rc'])
    assert now['files']['inputs.txt']==source['files']['inputs.txt']
    assert now['pid']!=source['pid']
    for i in pairs:
        a,b=works[i]['extent'];dest=stage(i);p=dest/'ref';title=works[i]['name']
        with Frames(original)as z,Frames(raw(key))as y:
            same=[(t,z.ts[t],y.ts[t],hashlib.sha256(z.image(t).tobytes()).hexdigest(),hashlib.sha256(y.image(t).tobytes()).hexdigest())for t in range(a,b+1)]
            sameNum=sum(1 for _,x1,x2,h1,h2 in same if (x1,h1)==(x2,h2))
            clip=p/(key+'.mp4')
            if not clip.exists():
                tmp=dest/'_internal/capture'/(key+'.work.mp4')
                assert not tmp.exists()
                y.video(tmp,y.ts[a],y.ts[b+1])
                os.replace(tmp,clip)
            details=dest/'_internal/capture'/f'{key}_复跑.tsv'
            table(details,[['刷新','旧毫秒','新毫秒','旧帧 RGB SHA256','新帧 RGB SHA256']]+same)
        result='原作时钟与画面逐帧一致' if sameNum==len(same) else '对照发现差异，须重看'
        start='从新游戏进入'if fresh else f'复制 {old} 的 1.rpg'
        lines=[f'# {title} · 修订后复玩','',f'{now["utc"]} 启动独立进程 {now["pid"]}。{start}，按相同输入进入原游戏。原盘与旧存档只读。','',
        f'F{a}–{b}，{sameNum}/{len(same)} 次刷新同时满足时标和原帧摘要一致。{result}。', '',
        link(p,clip,'新实录 · 原速静音')+'　'+link(p,p/(old+'.mp4'),'前次实录')+'　'+link(p,details,'逐帧比较'),'',
        '　'.join(link(p,raw(key)/file,label)for file,label in [('inputs.txt','按键'),('capture.json','采集参数'),('console.txt','面板'),('events.tsv','事件'),('frames.dat','完整原始流')]),'',
        '保存点 '+(now['save_sha256']or'新游戏，无起始存档'),'','原始流 '+now['files']['frames.dat'],'','工作片 '+sha(clip),'']
        if source['rc']==23:lines+=['本场结束时触发战败重置，采集器返回 23。所用片段早于重置，未把重置后进度当作新存档。']
        if context:lines[2:2]=[context,'']
        doc(p/article,'\n'.join(lines))
        print(i,now['pid'],result,sameNum,len(same),flush=True)
        assert sameNum==len(same)
if __name__=='__main__':
    for key,old,pairs in [('strike128_c','strike128_b',[2003,2004]),('flee128_c','flee128_b',[2006]),('victory128_c','victory128_b',[2007])]:
        repeat(key,old,pairs)
