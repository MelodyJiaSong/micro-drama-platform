from baseline import *
import numpy as np
def template(a):
 keys=[np.array(list(bytes.fromhex(h)),np.uint8) for h in ['98b4bc','182800','585034','1c2834','c8d8f0','b8b8b8']]
 return set((int(x),int(y)) for y,x in zip(*np.where((a==keys[0]).all(2))) if y+9<200 and all((a[y+r,x]==keys[2-r%2]).all() for r in range(1,9)))

def report(key):
    f,m=info(1002,key)
    last=m['last']-1
    seq={i:template(f.frame(i)) for i in range(last-28,last+1)}
    out=[]
    for x,y in sorted(seq[last]):
        first=next(j for j in range(last-13,last+1) if (x,y) in seq[j])
        assert all((x,y) in seq[j] for j in range(first,last+1))
        out.append((x,y,first,f.ts[first],(f.ts[first]-m['t']+520)/20))
    assert len(out)==20
    f.close()
    return out
def document():
    d=card(1002)/'ref'
    a,b=report('wan_base'),report('wan_3')
    assert [(*q[:2],q[-1]) for q in a]==[(*q[:2],q[-1]) for q in b]
    lines=['# 万剑诀 · 剑柄定位', '',
    '以首剑柄首像素 BGR 98 b4 bc 及下方八行深浅交替为模板，逐帧找同一列连续命中。坐标为 320×200 原图左上原点。对最终画面可分辨的各柄反向逐帧找第一张已到该位置且保持到末帧的画面。此表定位的是柄端到位，不能证明触敌时刻、总发剑量或受击次数。','',
    '末帧前的 20 个位置在两个存档一致。换敌人、队伍等级和地点同时发生，不宣称只改变了敌数。复算脚本见 [sword_rows.py](../../../_internal/performance/sword_rows.py)。','',
    '|像素 x|像素 y|两敌原帧|两敌 ms|三敌原帧|三敌 ms|对齐 F|','|---:|---:|---:|---:|---:|---:|---:|']
    for q,r in sorted(zip(a,b),key=lambda x:x[0][-1]):
        lines.append('|'+ '|'.join(str(k) for k in [*q[:4],*r[2:4],r[-1]])+'|')
    doc(d/'剑柄定位.md','\n'.join(lines))
    f,m=info(1002)
    f.sheet(d/'证据条.png',[(106,'趋前'),(112,'抬手'),(121,'出手'),(122,'身后首现'),(127,'上升'),(132,'上越边缘'),(135,'空拍'),(136,'仍空'),(137,'落剑'),(139,'分列'),(141,'交错'),(145,'延续'),(150,'末位'),(151,'同拍出数'),(160,'回位'),(169,'脚边留柄')],4,1.35,title='万剑诀  /  98 柔情版    ·    两敌    wan_base')
    f.sheet(d/'入阵.png',list(range(136,152)),4,2.3,crop=(21,0,168,156),title='wan_base   /    敌侧逐帧    ·    此页为分析放大')
    f.close()
    f,m=info(1002,'wan_3')
    f.sheet(d/'三敌.png',[109,124,127,130,133,137,138,146],4,1.2,title='wan_3   /    三敌与下一行动')
    f.close()
if __name__=='__main__':document()
