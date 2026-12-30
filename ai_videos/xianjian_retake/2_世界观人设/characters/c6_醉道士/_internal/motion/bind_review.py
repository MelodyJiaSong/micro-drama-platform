"""把本人冻结的独立结论按原状态投影到本人物同版条目，不生成审稿或批准。"""
from state import *
import argparse
def bind(rev,cue,report,proof,notes,**values):
    p=M/'reviews'/report/'report.md'
    assert digest(p)==proof,report
    content=p.read_text(encoding='utf8')
    assert cue in content and rev in content and content.startswith('---')
    assert 'role: validator' in content and 'status: complete' in content
    assert 'worker_id: '+report.split('/')[0] in content
    snap=load(M/'takes'/rev/'source.json')
    assert digest(C/snap['artifact'])==snap['archiveSha']
    for key,value in values.items():
        assert key in ('review','art','original')
        assert value in ['通过','退回','未审','待核']
        destfile=M/'checks'/rev/cue/(key+'.json')
        obj=dict(cue=cue,revision=rev,state=value,report=p.relative_to(M).as_posix(),
                 signature=proof,archive=snap['archiveSha'],scope=notes,
                 sourceFingerprint=snap['sourceFingerprint'])
        if destfile.is_file():
            if load(destfile)==obj:continue
            textfile(destfile.parent/'history'/(key+'_'+digest(destfile)[:16]+'.json'),destfile.read_text(encoding='utf8'))
        textfile(destfile,json.dumps(obj,ensure_ascii=False,indent=2))
def recover():
    p=M/'reviews/r01/report.md'
    original=ROOT/'.audit/adhoc_agents/2026-12-29/c6-motion-125/spawns/r01/output.md'
    assert digest(p)==digest(original)
    bind('v005','k6001','r01','63cbeb8fc45c80f422910f757792187f64def5d27fc19c919b26512345975606',
         '原作归属通过，证据条退回。双版技术与电影主图单项通过。动作与美术组退回。',review='退回',art='退回',original='退回')
    print('恢复 r01 原件。未替代后续复测。')
if __name__=='__main__':
    recover()
    for k in NAMES:print(k,status_rev(k),end=' | ')
    assert all(status_rev(k) for k in NAMES)
    print()
    archive_main()
    refresh('约 4–6 小时','两组表演进入独立核对。已回收中断的三幅静帧。校正换步和剑路后按受影响范围重算。',False)
