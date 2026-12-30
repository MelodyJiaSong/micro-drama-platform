"""Clarify refresh events independently of the corresponding actor cues."""
import re,sys,copy
from pathlib import Path
from floor import folder,works,link,doc,Frames,raw,sha
notes={
 2025:{280:'最后坐姿',281:'已横卧',282:'赵灵儿名字出现',373:'决定冒险一试'},
 2027:{246:'仍在跨步',247:'同一毫秒改向',248:'还在挪动',249:'双足站定',251:'李的头像出现'},
 2028:{356:'维护朋友，质疑入塔后果',456:'李再度开口前',469:'开口请对方',485:'已看清放人请求',494:'放人请求仍显示',576:'质问如何看待人命'},
 2029:{352:'守者还在催问',355:'李头像出现',370:'李说是来找人'},
 2017:{1189:'姓名和头像，未见台词',1190:'第一字与上帧同毫秒',1253:'可读全明晚三更',1371:'重新出头像',1372:'问话首字',1376:'已问完人在哪里',1390:'同一句仍在显示'},
 2019:{421:'接近转角',423:'开始往右上',455:'过客栈门',456:'越门后转暗'},
 2020:{57:'渐亮，仍然站定',62:'走近以前',63:'向床迈步',64:'第二步靠近床沿'},
 2021:{127:'已转离床边',130:'退离枕边'},
 2022:{127:'转开',128:'移步退开',130:'向后退',133:'退离床边',134:'停在原地转向',135:'人未平移，朝向再变',136:'背对镜头',137:'仍然站立，朝向再次改变'}
}
captions={
 2017:{44:'头像与姓名先出，下一刷新开口',89:'听到明晚三更',159:'问句仍在，神情不解'},
 2019:{92:'接近转角',128:'原作越门后渐暗，演员收步'},
 2020:{17:'原作仍在渐亮，演员提前半步'},
 2021:{93:'已转身，退离枕边'},
 2022:{25:'向后退开',44:'原地转向，伸手找支撑',53:'肩转向另一边',60:'原作仍站立，演员膝头先软'}
}
def adjust(n,work):
    if n not in notes:return
    sequence=dict(work['beats']);sequence.update(notes[n])
    work['beats']=sorted((k,v)for k,v in sequence.items()if work['extent'][0]<=k<=work['extent'][1])
    s=work['source']
    if n==2017:
        s=s.replace('F1189 李又开口','F1189 只见头像与姓名，F1190 才见首字，两帧同为 76.286 秒').replace('醉道士随后约他明晚三更去十里坡山神庙。','F1253 已能读全“明晚三更”，随后交代十里坡山神庙。').replace('F1370 回头，F1390 才问人去了哪里。','F1370 回头，F1371 出头像，F1372 出问话首字，F1376 已能读全“咦～人呢？”。F1390 仍显示这句话。')
    if n==2019 and 'F421' not in s:
        s+='F421 接近转角，F423 才开始往右上走。到 F456，人已越过门口，画面转暗。'
    if n==2020 and 'F57' not in s:
        s=s.replace('床上的人还没有起来。','床上的人还没有起来。F57 画面还在渐亮，他仍然站定。到 F63、F64 才连续两步靠近床边。')
    if n==2021:
        s=s.replace('F130 李转离床旁。','F127 李已转身，F128–133 退离床旁。' if work['extent'][1]>=133 else 'F127 李已转身，F130 正退离床旁。')
    if n==2022:
        s=s.replace('F130 起转开，F134、F136、F137 位置和朝向接连变化。','F127 李已转开。F128–133 退开，F134–137 双脚落在同一位置，人物连续换朝向。')
    work['source']=s
def sync(n):
    w=works[n];adjust(n,w)
    t=folder(n);path=t/'ref';target=path/'原作观察.md'
    s=target.read_text('utf-8-sig')
    copyfile=path/'_internal/时点核对前_原作观察.md.txt'
    copyfile.parent.mkdir(exist_ok=True)
    if not copyfile.exists():
        with copyfile.open('xb')as a:a.write(target.read_bytes())
    first=copyfile.read_text('utf-8-sig')
    title=first.split('![原作时序]')[0]
    suffix=first.split('## 实机可见\n\n')[1].split('\n\n',1)[1]
    suffix=suffix.replace('[同帧放大]','[初读时的同帧放大，时点按上表]')
    old=link(path,copyfile,'修订前观察文字')+'　'+link(path,path/'原作分解.png','初读标注底稿')
    shot=path/'时点复验.png'
    with Frames(raw(w['take']))as z:
        b=w['beats']
        z.sheet(shot,b,3,1.25,title='c1  ·  '+w['name']+'    '+w['take']+'   F0 起')
        entries=[f'|F{i}|{z.ts[i]/1000:.3f}|{k}|'for i,k in b]
    content=[title.rstrip(),'','![原作时序](时点复验.png)','','|刷新|实机秒|观察锚点|','|---:|---:|---|',*entries,'','## 实机可见','',w['source'],'',suffix.rstrip(),'','## 时间核对','',old,'','上表按实际刷新逐条标注。两帧可共用同一时间戳。工程里的短名用来提示演员何时起势，表演的启动可以早于原作切帧。保留原作、输入、录制时钟、初读标注和排练包。']
    doc(target,'\n'.join(content))
    print(n,len(entries),sha(shot)[:12])
if __name__=='__main__':
    from stage_pages import write
    for n in map(int,sys.argv[1:]):
        sync(n);write(n)
