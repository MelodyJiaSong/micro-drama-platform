"""单批正式管理工具中的原速实播，每个候选文件分别记实际时刻、播放状态和拖动结果。"""
from state import *
from playcheck import sync_playwright, browser, playback
from pathlib import Path
import time,traceback,sys
def batch(rev,group):
    errors=[]
    start=time.monotonic()
    with sync_playwright() as api:
        chrome=browser(api)
        try:
            pg=chrome.new_page(viewport=dict(width=1440,height=840))
            for cue in group:
                p=M/'takes'/rev/cue
                while not (p/'export.ok').is_file():
                    assert time.monotonic()-start<26000
                    logs=list(p.parent.glob('export-*.log'))
                    if logs and re.search('C6 FINISH export|error CS|Exiting batchmode',logs[-1].read_text(encoding='utf8',errors='replace')):break
                    time.sleep(12)
                if not (p/'export.ok').is_file():
                    errors.append((cue,'no export'))
                    continue
                for track in ['color','white']:
                    status=p/(track+'.played.json')
                    src=p/(track+'.mp4')
                    target=outpath(rev,cue)/(track+'.mp4')
                    alias(src,target)
                    if status.exists() and load(status)['sha256']==digest(src) and load(status)['ended']:continue
                    try:
                        ev=playback(pg,target)
                        textfile(status,json.dumps(ev,indent=2,ensure_ascii=False))
                        print(cue,track,ev['duration'],ev['dropped'],ev['total'],ev['seek'],flush=True)
                    except Exception as e:
                        traceback.print_exc()
                        errors.append((cue,track,repr(e)))
                        pg.close()
                        pg=chrome.new_page(viewport=dict(width=1440,height=840))
        finally:chrome.close()
    if errors:raise RuntimeError(errors)
if __name__=='__main__':batch(sys.argv[1],sys.argv[2:])
