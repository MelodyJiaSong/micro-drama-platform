"""c1 actor tracks, editorial view of the existing rehearsal library. Work prints are silent."""
from recap import doc,link,home,c
from release import stage,bundle,sha,table,checked,readonly_score
from frames import Frames
import re,sys,datetime as dt,math,json,hashlib,os,traceback
from floor_notes import works,shelf
from pathlib import Path
from PIL import Image
def folder(n):
    w=works[n];x=shelf/f'k{n}_{w["name"]}';x.mkdir(parents=True,exist_ok=True);return x
def raw(k):return home/'takes'/k
def digest_take(key):
    path=raw(key);d=json.loads((path/'capture.json').read_text('utf-8'))
    for nm in ['frames.dat','inputs.txt','events.tsv','console.txt']:
        assert sha(path/nm)==d['files'][nm],(path,nm)
    if d['source']!='new':assert sha(path/'1.rpg')==d['save_sha256']
    assert d['owner']=='c1' and d['edition']=='98 柔情版' and d['rc'] in (0,23),(key,d['rc'])
    return d
def lines_of(p):
    a=[r for r in (p/'console.txt').read_text('utf8',errors='replace').splitlines() if r.startswith(('p0 ','@0 '))]
    return '　'.join(' '.join(v.split()[:4]) if v.startswith('@0 ') else ' '.join(v.split()[:12]) for v in a[:2])
def track(w):
    k=w['take']
    with Frames(raw(k))as z:
        return [(t,z.ts[i],i)for t,i in w['timing']]
def raw_time(n,score,out):
    w=works[n];map0=track(w);assert w['take']==score['take']
    assert map0[0][0]==0 and map0[-1][0]==score['end'],(map0,score)
    assert all(a[0]<b[0]and a[1]<=b[1]for a,b in zip(map0,map0[1:]))
    markers=dict(zip(score['beats'],score['captions']))
    rows=[['Unity U','表演毫秒','原片刷新 F','原片毫秒','U 标记','对位依据']]
    with Frames(raw(w['take']))as z:
        for frame in range(score['end']+1):
            a,b=next((a,b) for a,b in zip(map0,map0[1:])if a[0]<=frame<=b[0])
            t=round(a[1]+(b[1]-a[1])*(frame-a[0])/(b[0]-a[0]))
            source=next((i for u,ms,i in map0 if u==frame),z.at(t))
            # Several distinct refreshes may share a clock tick. Stay within
            # the two anchors. Keep the earlier game still until the next cue.
            if n in (2025,2027,2028,2029):
                source=max(a[2],min(b[2],source))
                if a[1]==b[1] and frame<b[0]:source=a[2]

            rows.append([frame,frame*20,source,z.ts[source],markers.get(frame,''),'明确对位'if frame in {a[0],b[0]}else'分段读时，非游戏补帧'])
    table(out/'逐帧对照.tsv',rows)
def evidence(n):
    x=folder(n);w=works[n];r=x/'ref';r.mkdir(exist_ok=True)
    take=w['take'];again=w['again']
    a,b=w['extent'];clock=w['beats']
    lock=['# '+w['name']+' · 冻结实录','','98 柔情版 · SDLPAL · 本组隔离存档。原始刷新从 F0 计数，同毫秒更新分别保留。原始画面与键盘输入分开存放，无混音、无插帧。','']
    linklist=[]
    shots=[]
    for key in (take,again):
        d=digest_take(key);p=raw(key)
        with Frames(p)as z:
            assert a>=0 and a<b<z.n,(a,b,z.n)
            start=z.ts[a];end=z.ts[min(z.n-1,b+1)]
            assert end>start and not any(event[1]in ('key_error','suspend')and event[-1]<=b for event in z.events)
            if d['rc']==23:
                assert z.events[-1][1]=='reset' and z.events[-1][-1]>b and any(r[1]=='result'and r[2]==1 for r in z.events)
                lock+=['本局最后战败，记录器在 F'+str(z.events[-1][-1])+' 收到剧情重置并以 23 结束。这里只取此前的完整动作段，保留重置和返回码，不使用重置后的存档。','']
            clip=r/(key+'.mp4')
            if not clip.exists():
                tmp=x/'_internal'/'capture'/(key+'.work.mp4')
                tmp.parent.mkdir(parents=True,exist_ok=True)
                if tmp.exists():tmp=tmp.with_name(tmp.stem+str(os.getpid())+'.mp4')
                z.video(tmp,start,end);assert tmp.stat().st_size>6000
                os.replace(tmp,clip)
            index=[]
            for i in range(a,b+1):
                img=z.image(i)
                index.append((i,z.ts[i],hashlib.sha256(img.tobytes()).hexdigest()))
            shots.append(index)
            t=x/f'_internal/capture/{key}_F.tsv';t.parent.mkdir(parents=True,exist_ok=True)
            table(t,[['F','毫秒','320×200 RGB SHA256']]+index)
            if key==take:
                z.sheet(r/'原作分解.png',clock,3,1.25,title='c1  ·  '+w['name']+'    '+key+'    F0 起')
                if n>=2008:
                    region=(79,21,245,165)if n<=2011 else(53,20,264,170)
                    z.sheet(r/'近部.png',clock,3,2.15,region,title='同帧人物与附近物件 · 原生刷新')
                elif n<2005:
                    region=(36,30,282,162) if n!=2002 else (62,27,272,161)
                    z.sheet(r/'近部.png',clock,3,2,region,title='同一刷新放大，未插帧')
                timegrid=['|刷新|实机秒|观察锚点|','|---:|---:|---|']+[f'|F{i}|{z.ts[i]/1000:.3f}|{title}|'for i,title in clock]
            lock+=['## '+key+' · '+str(d['pid']),'',f'{d["utc"]} 启动。原始流共 {z.n} 次刷新。保留 F{a}–{b}，原片 {start/1000:.3f}–{end/1000:.3f} 秒，工作片 {math.ceil((end-start)/20)} 帧，960 × 600，50 fps。原画面为 320 × 200 变帧率，按实机时钟取每 20 毫秒已显示的画面。','',
            link(r,clip,'连续原速 · 静音')+'　'+link(r,t,'每帧时标和像素摘要')+'　'+link(r,p/'inputs.txt','操作顺序')+'　'+link(r,p/'console.txt','角色面板')+'　'+link(r,p/'events.tsv','事件')+'　'+link(r,p/'capture.json','版本与源记录')+'　'+link(r,p/'frames.dat','完整原始流'),'',
            '存档来源 '+str(d['source'])+'，SHA256 '+str(d.get('save_sha256')or'新游戏')+'。','',
            '首行依次为进度、地图与坐标。角色 0 一行依次为等级、体力和上限、真气和上限及六槽装备对象号。','',
            '`'+lines_of(p)+'`','','- 采集器 '+d['exe_sha256'],'- 原始流 '+d['files']['frames.dat'],'- 事件 '+d['files']['events.tsv'],'- 输入 '+d['files']['inputs.txt'],'- 原速工作片 '+sha(clip),'']
            linklist.append(link(r,clip,'首遍'if key==take else'复玩'))
    matched=sum(l==h for l,h in zip(*shots));assert len(shots[0])==len(shots[1])
    compare=f'两份隔离采集，本段 {matched}/{len(shots[0])} 次刷新同时满足原帧号、时标、RGB 摘要一致。'
    lock+=['## 复现','',compare]
    doc(r/'冻结实录.md','\n'.join(lock))
    doc(r/'原作观察.md','\n'.join(['# '+w['name']+' · 演员与原作','',w['era']+'　'+ '　'.join(linklist)+'　[复玩凭据](冻结实录.md)','',
        '![原作时序](原作分解.png)','',*timegrid,'','## 实机可见','',w['source'],'',compare,'','## 影视新增','',w['direction'],'','## 证据边界','',w['limits'],'','[同帧放大](近部.png)'if(r/'近部.png').exists()else'']))
    doc(r/'复玩索引.md','# '+w['name']+' · 复玩索引\n\n'+'　'.join(linklist)+'　[输入、版本及摘要](冻结实录.md)　[拆解](原作观察.md)\n\n'+compare)
    print(n,compare,flush=True)
def open_readout(n,rev,ctag):
    from playcheck import view
    pr=home/f'runtime/open_{ctag}/C1Motion';out=bundle(n,rev)
    if not (out/'SHA256SUMS').exists():
        checked(n,rev,ctag,rev,ctag,pr.parent/'_internal/performance',pr)
    view(n,rev,pr)
    return readonly_score(n,pr)
if __name__=='__main__':
    for k in sys.argv[1:]:
        try:evidence(int(k))
        except Exception:traceback.print_exc()
