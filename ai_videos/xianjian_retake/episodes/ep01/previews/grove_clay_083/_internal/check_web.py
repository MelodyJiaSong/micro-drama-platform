from pathlib import Path
import sys,json,hashlib
from playwright.sync_api import sync_playwright
from geo import OUT,ROOT,HERE
def inspect(browser,folder,quick):
    info=json.loads((folder/'preview.json').read_text(encoding='utf8'))
    url='http://127.0.0.1:8766/episode-preview?path='+folder.relative_to(ROOT).as_posix()+'&v='+info['editVersion']
    page=browser.new_page(viewport={'width':1536,'height':974})
    page.set_default_timeout(12500)
    err=[]
    optional='/api/file?path='+folder.relative_to(ROOT).as_posix().replace('/','%2F')+'%2Ffilming.json'
    page.on('request',lambda r:print('player media',r.url.split('&v=')[-1],flush=True) if '/api/media?' in r.url and '.mp4' in r.url else None)
    page.on('pageerror',lambda e:err.append(str(e)[:148]))
    page.on('response',lambda r:err.append((r.status,r.url[:205])) if r.status>=400 and not(r.status==404 and r.url.endswith(optional)) and 'favicon' not in r.url else None)
    page.goto(url,wait_until='domcontentloaded')
    try:
        page.wait_for_function('()=>document.querySelector(".ep-player video")?.readyState>=2')
        v=page.locator('.ep-player video').first
        dur,src,width,n=v.evaluate('v=>[v.duration,v.currentSrc,v.videoWidth,v.webkitAudioDecodedByteCount]')
        assert abs(dur-43)<.04 and info['editVersion'] in src
        assert len(info['items'])==page.locator('.ep-seg').count()
        print(url,dur,width,src,flush=True)
        v.evaluate('async v=>{v.muted=true; await v.play()}')
        page.wait_for_function('()=>document.querySelector(".ep-player video").currentTime>0.39')
        print('start OK',flush=True)
        if not quick:
            for _ in range(28):
                if v.evaluate('v=>v.ended'):break
                page.wait_for_timeout(1900)
                status=v.evaluate('v=>[v.currentTime,v.paused,v.ended,v.readyState,v.error?.message,v.currentSrc.split("&v=").pop()]')
                print(status,flush=True)
                assert not status[1] or status[2],status
            assert v.evaluate('v=>v.ended')
            print('end OK',v.evaluate('v=>[v.currentTime,v.webkitAudioDecodedByteCount,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]'))
            assert v.evaluate('v=>v.webkitAudioDecodedByteCount===0')
        for ix in ([5,16,29,32] if quick else range(len(info["items"]))):
            page.locator('.ep-seg').nth(ix).click()
            v.evaluate('v=>v.pause()')
            page.wait_for_function("""t=>{const m=document.querySelector('.ep-player video');return !!m && m.readyState>=2 && !m.seeking && Math.abs(m.currentTime-t)<.11}""",arg=info['items'][ix]['t'])
            page.wait_for_timeout(58)
            t=v.evaluate('v=>v.currentTime')
            assert abs(t-info['items'][ix]['t'])<.111,(ix,t)
            if ix==29:page.screenshot(path=str(OUT/(info['editVersion']+'_screen.jpg')),quality=83)
        assert not err,err
        print('chapter and media OK',flush=True)
    except Exception as e:
        print(e,err,page.locator('body').inner_text()[:340])
        raise
    finally:page.close()
if __name__=='__main__':
    quick='quick' in sys.argv
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        try:
            if 'top' not in sys.argv:inspect(browser,HERE.parent,quick)
            if 'side' not in sys.argv:inspect(browser,HERE.parent.with_name(HERE.parent.name+'_top'),quick)
        finally:browser.close()
