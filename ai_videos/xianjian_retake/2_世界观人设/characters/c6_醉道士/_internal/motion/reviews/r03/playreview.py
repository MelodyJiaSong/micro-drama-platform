from pathlib import Path
import sys,json
root=Path(__file__).resolve().parent
M=root.parents[1]
C=M.parents[1]
cues='a612 a613 a614 a617 a618 a620 a623'.split()
sys.path.insert(0,str(M))
def getV(i):return C/'actions'/i/'ref'/'unity'/'v006'
def play():
    import playcheck
    playcheck.link=lambda f: f.resolve().as_uri()
    from playcheck import sync_playwright,browser,playback
    with sync_playwright() as api:
        chrome=browser(api)
        page=chrome.new_page(viewport=dict(width=1280,height=800))
        for i in cues:
            for ver in ('color','white'):
                stamp=root/(i+'_'+ver+'.json')
                if stamp.exists():continue
                f=getV(i)/(ver+'.mp4')
                info=playback(page,f)
                stamp.write_text(json.dumps(info,indent=2),encoding='utf8')
                print(i,ver,info['duration'],info['ended'],info['dropped'],info['total'],flush=True)
        chrome.close()
if __name__=='__main__':play()
