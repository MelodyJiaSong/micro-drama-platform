import os
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
from join import root,folder,url,work,sha,read,save
base='http://127.0.0.1:8766'
os.chdir(root)
with sync_playwright() as runtime:
    browser=runtime.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':980})
    page.set_default_timeout(12000)
    errors=[]
    page.on('pageerror',lambda error: errors.append(str(error)))
    chapters=[]
    checks=[]
    for n in range(1,11):
        path=folder(n)/'preview.json'
        data=read(path)
        edit=read(work/f'ep{n:02}.json')
        assert edit['preview_sha256']==sha(path)
        assert data['sha256']==sha(data['video'])==edit['sha256']
        assert all(sha(s['file'])==s['sha256'] for s in edit['spans'])
        chapters.extend(int(x['id'][1:]) for x in data['chapters'])
        if n==1:page.goto(base+url(n),wait_until='domcontentloaded')
        else:
            page.locator('.ep-links a',has_text='下一集').click()
            page.wait_for_url(base+url(n))
        page.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=1")
        assert page.locator('.ep-hero h1').inner_text()==data['title']
        assert f'EP{n:02} ' in page.locator('.ep-tagline').inner_text()
        assert (f'EP{n} ' if n<=6 else '游戏素材') in page.locator('.ep-eyebrow').inner_text()
        if n>1:assert page.locator('.ep-links a',has_text='上一集').get_attribute('href')==url(n-1)
        v=page.locator('.ep-player video')
        actual=v.evaluate("""async v=>{v.muted=true;await v.play();for(let k=0;k<30 && v.currentTime<.23;k++)await new Promise(r=>setTimeout(r,80));v.pause();return [v.currentSrc,v.duration,v.currentTime,v.webkitAudioDecodedByteCount,v.webkitDecodedFrameCount]}""")
        assert data['video'] in unquote(actual[0]) and abs(actual[1]-data['duration'])<.04 and actual[2]>.1 and min(actual[3:])>0,actual
        sample=page.request.get(actual[0],headers={'Range':'bytes=0-31'})
        assert sample.status==206 and sample.body()[4:8]==b'ftyp'
        items=data['items']
        buttons=page.locator('.ep-player .ep-timeline button')
        assert buttons.count()==len(items)
        def check(pos):
            page.wait_for_function("""pos=>{const v=document.querySelector('.ep-player video');return !v.seeking && v.readyState>=2 && document.querySelectorAll('.ep-player .ep-timeline button')[pos]?.getAttribute('aria-current')==='step'}""",arg=pos)
            assert page.locator('.ep-now-title b').inner_text()==items[pos]['title']
            assert page.locator('.ep-scene-timeline [aria-selected=true]').inner_text().endswith(next(c['title'] for c in data['chapters'] if c['id']==items[pos]['chapter']))
        check(0)
        times=[data['duration']/2,data['duration']-.12]
        for c in data['chapters'][1:]: times.extend([c['t']-.08,c['t']+.08])
        for t in times:
            v.evaluate('(v,t)=>{v.currentTime=t}',t)
            check(max(i for i,row in enumerate(items) if row['t']<=t))
        for pos in [len(items)//2,len(items)-1,0]:
            buttons.nth(pos).click()
            check(pos)
            now=v.evaluate('v=>{v.pause();return v.currentTime}')
            assert abs(now-items[pos]['t'])<.45,(now,items[pos]['t'])
        checks.append(dict(url=page.url,video=data['video'],sha256=data['sha256'],duration=actual[1],frames=actual[4],audioBytes=actual[3],items=len(items),checkTimes=times))
        print(n,data['title'],actual[1],len(times),flush=True)
        save(work/'checked.json',dict(results=checks,errors=errors))
    assert chapters==list(range(1,74))
    assert not errors,errors
    browser.close()

