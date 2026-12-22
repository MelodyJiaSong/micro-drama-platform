from montage import *
package=release/'_internal'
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
    pg.wait_for_function('()=>document.querySelector(".ep-player video")?.duration>85')
    vid=pg.locator('.ep-player video').first
    data=vid.evaluate("""async v=>{v.muted=true;await v.play();for(let i=0;i<30&&v.currentTime<0.28;i++)await new Promise(r=>setTimeout(r,100));v.pause();return [v.videoWidth,v.videoHeight,v.duration,v.currentTime,decodeURIComponent(v.currentSrc),v.webkitAudioDecodedByteCount]}""")
    print(data,flush=True)
    assert p['video'] in data[4] and data[3]>.12 and data[:2]==[1280,720] and abs(p['duration']-data[2])<.03
    timeline=pg.locator('.ep-player .ep-timeline button')
    assert timeline.count()==len(p['items'])
    report=[]
    for i,r in enumerate(p['items']):
        timeline.nth(i).click()
        pg.wait_for_function('(i)=>document.querySelectorAll(".ep-player .ep-timeline button")[i]?.getAttribute("aria-current")==="step" && !document.querySelector(".ep-player video").seeking',arg=i)
        now=vid.evaluate('v=>{v.pause();return v.currentTime}')
        lbl=pg.locator('.ep-now-title b').first.inner_text()
        viz=pg.locator('.ep-now-id').first.inner_text()
        assert 's1' in (lbl+viz).lower() and r['shot'] in (lbl+viz).lower() and abs(now-r['t'])<.5,(i,lbl,viz,now,r['t'])
        report.append([r['t'],lbl,now])
        if i==3:pg.screenshot(path=str(stage/'player.jpg'))
    print('nodes',len(report),report[0],report[-1],flush=True)
    pg.goto(url,wait_until='domcontentloaded')
    pg.wait_for_function('()=>document.querySelector(".ep-player video")?.duration>85')
    vid=pg.locator('.ep-player video').first
    for i in [3,12,21]:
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
    pg.wait_for_function('()=>document.querySelector(".sr-picture img")?.naturalWidth>0')
    pg.wait_for_timeout(630)
    for part in ['', '/stages/edit','/stages/continuity/preview/edit/s1']:
        node=pg.locator('[role=treeitem][data-path="ai_videos/xianjian_retake'+part+'"]').first
        node.wait_for(timeout=6500)
        if node.get_attribute('aria-expanded')=='false':node.locator('button.tree-disclosure').click()
        elif not node.get_attribute('aria-expanded'):
            assert '水帘追影' in node.inner_text()
            pg.screenshot(path=str(stage/'left.jpg'))
            node.click()
    pg.wait_for_timeout(850)
    dest=b.contexts[0].pages[-1]
    dest.wait_for_function('()=>document.querySelector("video")?.duration>85')
    actual=dest.locator('video').first.evaluate('v=>decodeURIComponent(v.currentSrc)')
    print('nav',unquote(dest.url),actual[-135:],errors,flush=True)
    assert p['video'] in actual and not errors
    save(package/'webcheck.json',dict(video_sha256=p['sha256'],visited=stamp(),url=url,link=unquote(dest.url),data=data,points=report,errors=errors,played_to_end=True))
    b.close()

