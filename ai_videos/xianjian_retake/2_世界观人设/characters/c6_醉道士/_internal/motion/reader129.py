"""把酒剑仙当前可用范围、编排限制和历史对照同步回三个读者入口。"""
from state import *
from home129 import update
from collections import Counter
def ledgers():
    o=M/'checks/observed'
    active=load(o/'v05.json')
    assert len(active)==37
    assert sum(len(t['selected']) for t in active.values())==329
    exact=0;unique=0;fallback=0
    for x,v in load(o/'match129.json').items():
        file=o/((('v05match_'if x=='altar'else 'v04match_')+x+'.json')if x in ('first','altar') else v['file'])
        batch=load(file)
        assert batch['clip']==x and batch['n']==len(batch['samples'])
        unique+=batch['n']
        exact+=batch['matched']
        if batch['n']!=batch['matched']:
            same=load(o/('samekeys_'+x+'.json'))
            assert same['n']==same['matched']
            fallback+=1
    assert (unique,exact,fallback)==(299,293,4),(unique,exact,fallback)
    for g,r in active.items():assert digest(dest(r['cue'])/r['file'])==r['sha'],g
    assert Counter(status_rev(c)for c in NAMES)==dict(v006=6,v007=12,v008=3)
    assert load(M/'checks/v009/reopen.json')['frames']==6252
    return True
def report(person,label):
    f=M/'reviews'/person/'report.md'
    assert f.is_file(),f
    return ref(f,label)
def write():
    ledgers()
    role=C/'c6_醉道士.md'
    skills=C/'skills/README.md'
    progress=C/'skills/制作进度.md'
    daily=C/'actions/README.md'
    editor=C/'motion/v009/README.md'
    assert editor.is_file()
    edit=ref(editor,'Unity 可编辑工程 v009')
    tour=unite([(progress,'七招进度'),(daily,'十四段表演'),(editor,'Unity 可编辑工程 v009')])
    def menu(s):
        if edit in s:return s
        rows=s.split('\n')
        rows[3:3]=['',tour]
        return '\n'.join(rows)
    update(role,menu)
    update(skills,menu)
    q=[f'**动作编辑**　{edit} 含全部 21 条。双片按原导出保留，v006 有 6 条，v007 有 12 条，v008 有 3 条。要看手、脚、兵器接触，先在同帧切白模。要还原出片当时的设置，再下载该行对应的原包。','',
       '### 这轮改了哪些动作','',
       '- '+ref(head('k6001'),'御剑术')+'　补旋降、四处换步与收剑方位。U307 看接剑手位，U428 看十六剑，U533 和 U572 看二十剑的俯视图。弟子实战 F592 两敌同框，随后只前敌掉 79。'+report('r01','初审旧稿')+'　·　'+report('r01b/fix','接剑复测')+'　·　'+report('r01b/captions','前敌受击复核')+'。',
       '- '+ref(head('k6002'),'醉仙封魔大法')+'　设坛实机补齐 F281–288。F286 落壶抬手，F287 白刃初显，F288 斜剑清晰。第一次和第二次饮酒分别对照 U61、U214。香有两枝和三枝之差，符纸有位移。连近景请以 U520 的壶、烛、香与符纸为准。'+report('r04/fix','第二次饮酒与剑身复核')+'。',
       '- '+ref(head('k6003'),'空中落剑救场')+'　剑先落。白模 U181–214 留剑等人。U215 从画幅上缘露鞋，U228 全身入画，U242 右脚承重。影子出现略快，合成时可单独缓入。'+report('r04/retake','设坛、救场和飞行复测')+'。',
       '- '+ref(head('k6005'),'酒神')+'　U136 师父右手握封口，逍遥左手从下方托第一壶，右手还落在腰边。U257 两壶完成交接。雪地脚位已对齐。'+report('r05/fix','交酒复测')+'　·　'+report('r05/retake','步法与传法复测')+'。',
       '- '+ref(daily,'十四段表演')+'　从门柱讨酒到蜀山叹别。双人段只验酒剑仙的动作和与受方替身的接触。'+report('r02b/retake','第一组复测')+'　·　'+report('r03/retake','第二组复测')+'　·　'+report('r03/captions','表演图注勘正')+'。','',
       '### 原件和适用范围','',
       '- '+ref(C/'实机索引.md','实机对照')+'　37 组图共取 329 帧，去重后 299 帧。改变读档等待时间后有 293 帧逐像素相同。另 6 帧来自 4 段，按原按键时序重走后均能复现。保留两次结果。',
       '- 接续时核对 340 项冻结引用，收回中断的倒翻、落剑高位和吐气近景三张图。早期图组和实机标注按版本保留。选用请看当前招式的主视觉及其复审，旧稿仅供查证。',
       '- Unity 6000.7.1f1 下载重开，21 条共 6,252 帧。v009 在播放和暂停两种状态下验证了正常返回 42 次、中断返回 42 次。每次都保留预览帧、倍速、循环和播放状态。彩色与白模均为 30 帧每秒、1280 × 720 的无声动作参考。高负载下浏览器播放有丢帧，文件已完整解码。判断接触请单步查看。',
       '- '+report('base129','J43 五项复核')+'　形象、服装与声音另行核对。登记声样有伴乐和碰响，只作音色参考。未做 ASR、正式配音、多人合演或人物审批。','',
       ref(progress,'查看七项技能的独立记录')+'　·　'+ref(C/'behavior.md','表演、道具与接戏条件')+'　·　'+ref(C/'c6_醉道士.md','人物主页')]
    src=M/'checks/revision_notes.md'
    kept=M/'checks/observed/revision_notes_before129.txt'
    if not kept.is_file():kept.write_bytes(src.read_bytes())
    textfile(src,'\n'.join(q))
if __name__=='__main__':write()
