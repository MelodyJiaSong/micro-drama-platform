"""一次导出批次的检查和目录更新。只接受已开始的确定版本、确定动作。"""
from state import *
from quality import metric
from pages import prep
import subprocess,traceback,time
def sizes(cue,rev):
    args=['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(M/'print_sizes.ps1'),'-Source',cue,'-Version',rev]
    subprocess.run(args,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
def post(rev,keys):
    revdir=M/'takes'/rev
    src=load(revdir/'source.json')
    assert digest(C/src['artifact'])==src['archiveSha']
    end=time.monotonic()+26700
    fail=[]
    while keys:
        assert time.monotonic()<end
        ready=[c for c in keys if (revdir/c/'export.ok').is_file()]
        if not ready:
            logs=list(revdir.glob('export-*.log'))
            if logs:
                log=logs[-1].read_text(encoding='utf-8-sig',errors='replace')
                if 'C6 FINISH export' in log or 'error CS' in log or 'Aborting batchmode' in log or 'Exiting batchmode' in log:raise RuntimeError(keys)
            time.sleep(9)
            continue
        refresh('约 4–7 小时','批量输出分段检查中。每条原速实播和独立审查分别记账。')
        for cue in ready:
            keys.remove(cue)
            try:
                d=revdir/cue
                if not (d/'quality.json').is_file():metric(d)
                prep(rev,cue,NAMES[cue])
                sizes(cue,rev)
                refresh('约 4–7 小时','导出、解码和网页实播在不同阶段。待独立审查。')
            except Exception:
                fail.append(cue);traceback.print_exc()
    if fail:raise RuntimeError(fail)
if __name__=='__main__':post(sys.argv[1],sys.argv[2:])
