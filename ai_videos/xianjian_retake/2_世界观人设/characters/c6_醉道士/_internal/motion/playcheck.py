"""在项目正式媒体地址实播。独立 Chrome 进程，不附着用户窗口，不改变系统声音。"""
from pathlib import Path
import sys,os,json,datetime,time,urllib.parse
from playwright.sync_api import sync_playwright
from quality import sha
M=Path(__file__).resolve().parent
ROOT=M.parents[6]
BASE='http://127.0.0.1:8766'
def link(path):return BASE+'/file/'+urllib.parse.quote(path.relative_to(ROOT).as_posix(),safe='/')
def browser(api):
    return api.chromium.launch(channel='chrome',headless=True,args=['--mute-audio','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding','--autoplay-policy=no-user-gesture-required','--disable-extensions'])
def playback(page,f):
    at=datetime.datetime.now().astimezone().isoformat()
    page.goto(link(f),wait_until='domcontentloaded',timeout=115000)
    el=page.locator('video').first
    try:el.wait_for(state='attached',timeout=45000)
    except Exception:
        print(page.url,page.locator('body').inner_text()[-900:])
        raise
    el.evaluate('v=>{ v.pause(); v.muted=true; v.currentTime=0; v.playbackRate=1; }')
    page.wait_for_function("()=>document.querySelector('video')?.readyState>=2",timeout=120000)
    d=el.evaluate('v=>v.duration')
    assert d>0
    start=time.perf_counter()
    el.evaluate('v=>v.play()')
    page.wait_for_function("()=>document.querySelector('video').ended",timeout=int(60000+2500*d),polling=150)
    info=el.evaluate("""v=>{let q=v.getVideoPlaybackQuality();return {src:v.currentSrc,width:v.videoWidth,height:v.videoHeight,
        rate:v.playbackRate,time:v.currentTime,duration:v.duration,ended:v.ended,total:q.totalVideoFrames,dropped:q.droppedVideoFrames,
        stalled:v.error?.message||'',mute:v.muted}}""")
    assert info['ended'] and info['total']>0 and info['rate']==1 and info['time']>=d-.06 and not info['stalled'],info
    info.update(stamp=at,wall=time.perf_counter()-start,sha256=sha(f))
    target=round(d*.392,3)
    el.evaluate('(v,to)=>{v.currentTime=to;v.pause()}',target)
    page.wait_for_function('x=>{let v=document.querySelector("video");return !v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-x)<.15}',arg=target,timeout=60000)
    info['seek']=el.evaluate('v=>v.currentTime')
    return info
def play(paths):
    with sync_playwright() as api:
        chrome=browser(api)
        try:
            page=chrome.new_page(viewport=dict(width=1280,height=800))
            for f in paths:
                name=f.with_suffix('.played.json')
                if name.is_file() and json.loads(name.read_text())['sha256']==sha(f):continue
                info=playback(page,f)
                name.write_text(json.dumps(info,indent=2),encoding='utf-8')
                print(f.parent.name,f.name,info['duration'],info['ended'],info['dropped'],info['total'],info['seek'],flush=True)
        finally:chrome.close()
if __name__=='__main__':
    p=M/'takes'/sys.argv[1]
    which=set(sys.argv[2:])
    play([q/v for q in sorted(p.iterdir()) if q.is_dir() and (not which or q.name in which) and (q/'white.mp4').is_file() for v in ('color.mp4','white.mp4')])
