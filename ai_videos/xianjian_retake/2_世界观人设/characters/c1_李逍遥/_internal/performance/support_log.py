"""Retain the failed review as well as the new, directly measurable shape tests."""
from recap import doc,link,stage,sha,bundle
from stage_pages import index,write,lookup
from gates import run
from floor import evidence
notes={
2004:"原先肩臂悬空，衣摆与发尾穿过地面。现从 U55 向前扑，U58 右腿先触地，U60 左掌接力。U64 双手与右腿同时落下。U74 后左手、右前臂和左鞋接住重量，留在地上。实机里先盯 F314 的 99 点伤害，再看 F320 以后。手脚先后是表演设计。",
2006:"保持朝着来敌，往画面右下退。U45–51 左掌最低点离地不到 1 毫米。未能逃走，仍回到原位。新版用双膝求解与掌心支撑复核落点。",
2007:"原版临近收势，手指和腰间衣物的轮廓重叠。新版外移肘腕，放松手掌。检查到 U81，看指形和衣边能否分开。结算仍在原场内，不另设出招。"}
def record(n):
    d=stage(n)
    lines=['# '+d.name.split('_',1)[1]+' · 修订记录','',notes[n],'',
           link(d,d/'ref/修订后复玩.md','相同存档再进场 · 复玩与逐帧比较'),'']
    versions=['support05','floor03']
    if n==2006 and (bundle(n,'support07')/'SHA256SUMS').is_file():
        versions.insert(0,'support07')
        lines+=['上次复审中，左臂在左掌支撑时碰进前膝。新排练让左膝向外让位，并调整左脚和左手的相对位置。核查每一帧左前臂、上臂与同侧大小腿的最近距离，同时复核鞋底和掌底。骨段间距离不等同于衣料净空。','']
        if (d/'支撑核查.md').exists():lines+=[link(d,d/'支撑核查.md','打开复算记录'),'']
    for ver in versions:
        o=bundle(n,ver)
        path=o/f'k{n}_{ver}_Unity.zip'
        lines+=['## '+ver+(' · 当前修订'if ver==versions[0]else' · 保留的退回版'),'']
        links=[(o/'说明.md','说明与回放'),(path,'隔离工程'),(o/'ground.tsv','实际网格离地高度'),(o/f'k{n}_Wide_Composite.mp4','全景'),(o/'SHA256SUMS','文件清单')]
        links.append((o/'limbs.tsv','逐帧关节'))
        lines+=['　'.join(link(d,x,name)for x,name in links if x.is_file()),'','工程 SHA256　'+sha(path),'','清单 SHA256　'+sha(o/'SHA256SUMS'),'']
    doc(d/'版本记录.md','\n'.join(lines))
if __name__=='__main__':
    evidence(2004)
    write(2003)
    for n in notes:
        record(n)
        write(n)
        run(n,True,'support05')
        write(n)
    index()
