from replay import *
from collections import defaultdict, Counter
def stamp(t):
    m,ms=divmod(int(t),1000)
    return f'{m//3600:02d}:{m//60%60:02d}:{m%60:02d}.{ms:03d}'
def clean(t):return re.sub(r'[$~]\d{2}|["@\-\'()]','',t).strip()
def safe(t):return re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',str(t)).strip(' .')
def caption(t):
    s=clean(t)
    return s[:-1].strip() if re.fullmatch(r'.{1,13}[:：]',s) else ''
def static():
    by=defaultdict(list)
    for pc,(op,i,b,c) in enumerate(scr):
        if op==65535 and i<len(msgs):by[i].append(pc)
    table(D/'全游戏文本逐行.csv','消息号 开始字节 结束字节 原文 阅读版 脚本位置 编码提示 原始十六进制',
        ((i,offs[i],offs[i+1],s,clean(s),' '.join(map(str,by[i])),'存在未能解码的字节' if '�'in s else '',msgdata[offs[i]:offs[i+1]].hex()) for i,s in enumerate(msgs)))
    txt(D/'全游戏文本_按消息号.txt','原始消息表顺序，含剧情、分支、提示与物品说明。编号与逐行表相同。游戏触发顺序请看实走对白。\n\n'+'\n'.join(('\n' if caption(s) else '')+f'{i:05d}　{clean(s)}'for i,s in enumerate(msgs)))
    (mkdir(D/'原始字节')/'M.msg').write_bytes(msgdata)
    (D/'原始字节'/'消息偏移表.bin').write_bytes(sss[3])
    (D/'原始字节'/'Word.dat').write_bytes(wd)
    table(D/'词条.csv','编号 词条',enumerate(words))
    print(len(msgs),'messages',flush=True)
def dialogue(timeline):
    groups=[];g=None;box=0;pic=None;speaker=''
    for x in timeline:
        if x.k=='box':
            g=None;box=x.a;pic=x.b if box in (60,61)else None;speaker=''
        elif x.k=='page':
            if g:g.end=x.t;g.last=x.n-1;g=None
        elif x.k=='msg':
            t=clean(msgs[x.a]);name=caption(msgs[x.a])
            if name:speaker=name;g=None
            if g is None or g.s!=x.s or x.t-g.recent>3600:
                g=SimpleNamespace(s=x.s,t=x.t,who=x.c,pic=pic,box=box,speaker=speaker,ids=[],text=[],pc=x.b,first=x.n,last=None,end=None,recent=x.t,r=x.r)
                groups.append(g)
            g.ids.append(x.a);g.recent=x.t
            if not name:g.text.append(t)
    for i,g in enumerate(groups):
        h=groups[i+1] if i+1<len(groups) else None
        if g.end is None:g.end=min(g.recent+2300,h.t if h else g.recent+2300)
        if g.last is None and h and h.t-g.end<100:g.last=h.first-1
        g.index=i+1;g.body=''.join(g.text)
        g.line=(g.speaker+'　'if g.speaker else '')+g.body
    return groups
def actual(dest='run'):
    groups=dialogue(logs(dest))
    lines=['实走对白　按游戏内时间排序，含重访与系统提示。未署名的原文保留空白。','']
    who=defaultdict(list);places=defaultdict(list)
    last=0
    for g in groups:
        if g.s!=last:
            last=g.s;lines.append(f'\n【场景 S{g.s:03d}　地图 M{scenes[g.s][0]:03d}】')
        t=f'{stamp(g.t)}  {g.line}'
        lines.append(t);places[g.s].append(t)
        if g.speaker:who[safe(g.speaker)].append(f'{stamp(g.t)}  S{g.s:03d}  {g.body}')
    txt(D/'实走对白_按剧情顺序.txt','\n'.join(lines))
    for n,a in who.items():txt(D/'实走对白_按署名'/(n+'.txt'),n+'\n\n'+'\n'.join(a))
    for s,a in places.items():txt(D/'实走对白_按场景'/f'S{s:03d}_M{scenes[s][0]:03d}.txt','\n'.join(a))
    table(D/'实走对白_时间索引.csv','序号 起始时间 结束时间 场景 地图 触发对象 脚本位置 消息号 头像 署名 台词',
        ((g.index,stamp(g.t),stamp(g.end),g.s,scenes[g.s][0],g.who,g.pc,' '.join(map(str,g.ids)),g.pic,g.speaker,g.body) for g in groups))
    print(len(groups),'pages',len(who),'names',len(places),'locations',flush=True)
if __name__=='__main__':
    static();actual(sys.argv[1] if len(sys.argv)>1 else 'run')
