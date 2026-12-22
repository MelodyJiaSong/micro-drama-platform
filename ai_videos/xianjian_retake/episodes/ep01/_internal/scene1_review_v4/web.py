from cut import *
import datetime
stage=cache;package=pkg;stamp=lambda:datetime.datetime.now().isoformat(timespec="seconds")
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
p=read(release/'preview.json')
url='http://127.0.0.1:8766/episode-preview?path='+rel(release)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True)
    pg=b.new_page(viewport={'width':1536,'height':964})
    pg.set_default_timeout(27000)
    errors=[]
    pg.on('pageerror',lambda e:errors.append(str(e)[:250]))
    pg.goto(url,wait_until='domcontentloaded')
    pg.wait_for_function('()=>document.querySelector(".ep-player video")?.duration>120')
    vid=pg.locator('.ep-player video').first
    data=vid.evaluate("""async v=>{v.muted=true;await v.play();for(let i=0;i<30&&v.currentTime<0.28;i++)await new Promise(r=>setTimeout(r,100));v.pause();return [v.videoWidth,v.videoHeight,v.duration,v.currentTime,decodeURIComponent(v.currentSrc),v.webkitAudioDecodedByteCount]}""")
    print(data,flush=True)
    assert p['video'] in data[4] and data[3]>.12 and data[:2]==[1280,720] and abs(p['duration']-data[2])<.03
    timeline=pg.locator('.ep-player .ep-timeline button')
    assert timeline.count()==len(p["items"])==36
    report=[]
    for i,r in enumerate(p['items']):
        timeline.nth(i).click()
        pg.wait_for_function('(i)=>document.querySelectorAll(".ep-player .ep-timeline button")[i]?.getAttribute("aria-current")==="step" && !document.querySelector(".ep-player video").seeking',arg=i)
        now=vid.evaluate('v=>{v.pause();return v.currentTime}')
        lbl=pg.locator('.ep-now-title b').first.inner_text()
        viz=pg.locator('.ep-now-id').first.inner_text()
        assert 's1' in (lbl+viz).lower() and r['shot'] in (lbl+viz).lower() and abs(now-r['t'])<.5,(i,lbl,viz,now,r['t'])
        report.append([r['t'],lbl,now])
        if i in [3,4,5,7,9,17]:assert "只供审看" in pg.locator(".ep-now-note").first.inner_text()
        if i==3:pg.screenshot(path=str(stage/'player.jpg'))
    print('nodes',len(report),report[0],report[-1],flush=True)
    pg.goto(url,wait_until='domcontentloaded')
    pg.wait_for_function('()=>document.querySelector(".ep-player video")?.duration>120')
    vid=pg.locator('.ep-player video').first
    for i in [3,5,7,9,10,11,16,17,18,19,20,21,32]:
        print("Transition",i,flush=True)
        t=p['items'][i]['t']
        vid.evaluate('async (v,t)=>{v.muted=true;v.currentTime=t-.32;await v.play()}',t)
        pg.wait_for_function('(t)=>document.querySelector(".ep-player video").currentTime>t+.22',arg=t,polling=100,timeout=25000)
        vid.evaluate('v=>v.pause()')
        pg.wait_for_function('(i)=>document.querySelectorAll(".ep-player .ep-timeline button")[i]?.getAttribute("aria-current")==="step"',arg=i)
    vid.evaluate('async v=>{v.currentTime=v.duration-.51;await v.play()}')
    pg.wait_for_function('()=>document.querySelector(".ep-player video").ended')
    assert timeline.last.get_attribute('aria-current')=='step'
    pg.goto('http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board&scene=s1',wait_until='domcontentloaded')
    pg.get_by_text('3_影视改编',exact=True).first.wait_for()
    nav=pg.get_by_text('S1 · 木头剑 · 追逐版预览 v4',exact=True)
    if not pg.get_by_text('第 1 集 · 三更之约',exact=True).count():pg.get_by_text('3_影视改编',exact=True).first.click()
    pg.wait_for_timeout(400)
    if not nav.count():
        part=pg.get_by_text("第 1 集 · 三更之约",exact=True)
        if part.count():part.first.click()
    pg.wait_for_timeout(400)
    if not nav.count():
        pg.screenshot(path=str(stage/'navdebug.jpg'))
        print(pg.locator("body").inner_text()[:650],flush=True)
    nav.first.wait_for(timeout=4000)
    pg.screenshot(path=str(stage/'left.jpg'))
    nav.first.click()
    pg.wait_for_timeout(850)
    dest=b.contexts[0].pages[-1]
    dest.wait_for_function('()=>document.querySelector("video")?.duration>120')
    actual=dest.locator('video').first.evaluate('v=>decodeURIComponent(v.currentSrc)')
    print('nav',unquote(dest.url),actual[-135:],errors,flush=True)
    assert p['video'] in actual and not errors
    assert 's1_chase_v4' in unquote(dest.url) and 'audio=1' not in dest.url
    save(package/'webcheck.json',dict(video_sha256=p['sha256'],visited=stamp(),url=url,link=unquote(dest.url),data=data,points=report,errors=errors,played_to_end=True))
    b.close()

