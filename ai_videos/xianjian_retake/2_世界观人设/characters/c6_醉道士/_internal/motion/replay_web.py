"""负载波动时另行实播。保全首轮及每次诊断记录，不把播放器掉帧混同资产缺帧。"""
from state import *
from playcheck import sync_playwright,browser,playback
import sys,traceback

def again(keys):
    todo=[]
    for cue in keys:
        rev=status_rev(cue)
        for k in ('color','white'):
            snap=M/'takes'/rev/cue/(k+'.played.json')
            if not snap.is_file():continue
            old=load(snap)
            if old['dropped'] or not old['ended'] or old['total']<1:
                todo.append((old['dropped']/max(1,old['total']),cue,k,rev,snap,old))
    with sync_playwright() as api:
        chrome=browser(api)
        try:
            pg=chrome.new_page(viewport={'width':1260,'height':800})
            for _,cue,k,rev,snap,old in sorted(todo,reverse=True):
                folder=snap.parent/'web_trials'
                def save(r):
                    path=folder/(k+'_'+re.sub('[^0-9]','',r['stamp'])+'.json')
                    textfile(path,json.dumps(r,ensure_ascii=False,indent=2))
                save(old)
                try:
                    ev=playback(pg,outpath(rev,cue)/(k+'.mp4'))
                    save(ev)
                    assert ev['sha256']==old['sha256'] and ev['ended'] and ev['total']>=old['total']-1
                    if ev['dropped']<old['dropped']:
                        textfile(snap,json.dumps(ev,indent=2,ensure_ascii=False))
                    print(cue,k,old['dropped'],'->',ev['dropped'],ev['total'],flush=True)
                except Exception:
                    traceback.print_exc()
                    pg.close()
                    pg=chrome.new_page(viewport={'width':1260,'height':800})
        finally:chrome.close()
if __name__=='__main__':again(sys.argv[1:] or list(NAMES))
