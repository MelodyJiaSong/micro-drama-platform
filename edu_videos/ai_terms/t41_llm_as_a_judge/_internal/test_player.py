"""Exercise the URL the viewer actually uses, including exact chapter and shot links."""
import hashlib,json,sys
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright

topic=Path(__file__).resolve().parents[1]
root=topic.parents[2]
out=topic/'_internal/reviews/engineering/player'
out.mkdir(exist_ok=True)
base='http://127.0.0.1:5174/episode-preview?path='+topic.relative_to(root).as_posix()+'&audio=1'
offline=(topic/'renders/LLM-as-a-Judge.html').as_uri()+'#/'
def manifest(lang):
    return json.loads((topic/('audio_preview.json' if lang=='zh' else 'audio_preview.en.json')).read_text('utf8'))
def sha(bytes_):return hashlib.sha256(bytes_).hexdigest()
def check(browser,lang,local,width):
    m=manifest(lang)
    assert m['version']=='engineering_r3'
    url=(offline+('?lang=en' if lang=='en' else '')) if local else (base+('&lang=en'if lang=='en'else ''))
    label=('offline_'if local else 'live_')+lang+'_'+str(width)
    page=browser.new_page(viewport={'width':width,'height':940 if width>700 else 852})
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)[:200]))
    page.set_default_timeout(18000)
    def wait_ready():
        page.wait_for_selector('.ep-audio-stage audio')
        page.wait_for_function("()=>document.querySelector('audio').readyState>=1")
        page.wait_for_function("()=>document.querySelectorAll('.ep-seg').length===26")
        page.wait_for_function("()=>document.querySelector('.ep-audio-frame img')?.naturalWidth>0")
    page.goto(url,wait_until='domcontentloaded')
    try:
        wait_ready()
        audio=page.locator('.ep-audio-stage audio')
        frame=page.locator('.ep-audio-frame')
        shots=page.locator('.ep-seg')
        chapters=page.locator('.ep-scene-timeline button')
        assert chapters.count()==6 and shots.count()==26 and page.locator('.ep-thumb').count()==26
        assert page.locator('.ep-tagline').inner_text()==m['tagline']
        dur=audio.evaluate('a=>a.duration')
        assert abs(dur-m['duration'])<.2
        audio.evaluate('a=>{a.muted=true;return a.play()}')
        page.wait_for_function("()=>document.querySelector('audio').currentTime>0.85&&Boolean(document.querySelector('.ep-audio-cue'))")
        audio.evaluate('a=>a.pause()')
        assert page.locator('.ep-audio-cue').inner_text()==m['cues'][0]['text']
        tail=audio.evaluate('a=>a.currentTime')
        if width>700 and not local:
            response=page.request.get(audio.evaluate('a=>a.currentSrc'))
            assert response.ok and sha(response.body())==sha((root/m['audio']).read_bytes())
        coverage=[]
        def set_at(t,index,cue=None):
            audio.evaluate('(a,t)=>{a.pause();a.currentTime=t}',t)
            page.wait_for_function("""([i,t])=>{const a=document.querySelector('audio');return !a.seeking&&Math.abs(a.currentTime-t)<.1&&document.querySelectorAll('.ep-seg')[i].classList.contains('ep-on')&&document.querySelector('.ep-audio-frame img')?.naturalWidth>0}""",arg=[index,t])
            if cue is not None:
                page.wait_for_function("v=>document.querySelector('.ep-audio-cue')?.innerText===v",arg=cue)
            else:
                assert page.locator('.ep-audio-cue').count()==0
        indices=range(26) if width>700 else [0,1,4,8,11,15,20,21,25]
        for index in indices:
            item=m['items'][index]
            cues=[c for c in m['cues'] if item['t']-.001<=c['t']<item['end']-.001]
            cue=max(cues,key=lambda x:len(x['text']))if cues else None
            t=(cue['t']+cue['end'])/2 if cue else (item['t']+item['end'])/2
            set_at(t,index,cue['text'] if cue else None)
            active=page.locator('.ep-audio-frame img')
            assert active.get_attribute('alt')==item['title']
            if not local and width>700:
                src=active.evaluate('a=>a.currentSrc')
                resp=page.request.get(src)
                assert resp.ok and sha(resp.body())==sha((root/item['image']).read_bytes()),index
            if index in (0,11,16,21):
                frame.screenshot(path=out/f'{label}_{index}.jpg',type='jpeg',quality=85)
            coverage.append(index)
        # Exercise controls, including the exact links that users can share.
        for idx in [5,2,0,3,1,4]:
            chapters.nth(idx).evaluate('button=>button.click()')
            page.wait_for_function("i=>document.querySelectorAll('.ep-scene-timeline button')[i].getAttribute('aria-selected')==='true'",arg=idx)
            audio.evaluate('a=>a.pause()')
            assert abs(audio.evaluate('a=>a.currentTime')-m['chapters'][idx]['t'])<0.8
        links={}
        for lid in ['l03','l05','l09','l12','l16','l17','l21']:
            target=next(i for i,x in enumerate(m['items'])if x['title'].startswith(lid+' '))
            shots.nth(target).evaluate('button=>button.click()')
            page.wait_for_function("i=>document.querySelectorAll('.ep-seg')[i].classList.contains('ep-on')",arg=target)
            audio.evaluate('a=>a.pause()')
            assert abs(audio.evaluate('a=>a.currentTime')-m['items'][target]['t'])<0.9
            links[lid]=page.url
        previous=m['items'][-1]
        assert page.locator('.ep-now-title b').inner_text()
        audio.evaluate('a=>{a.currentTime=a.duration-0.45;return a.play()}')
        page.wait_for_function("()=>document.querySelector('audio').ended")
        assert page.locator('.ep-seg.ep-on').count()==1
        if not local and width>700:
            page.goto(links['l17'],wait_until='domcontentloaded')
            wait_ready()
            index=next(i for i,x in enumerate(m['items'])if x['title'].startswith('l17 '))
            page.wait_for_function("i=>document.querySelectorAll('.ep-seg')[i].classList.contains('ep-on')",arg=index)
            assert abs(audio.evaluate('a=>a.currentTime')-m['items'][index]['t'])<0.4
        dest='zh' if lang=='en' else 'en'
        page.locator('.ep-langs a').nth(0 if dest=='zh'else 1).evaluate('a=>a.click()')
        page.wait_for_function('tag=>document.querySelector(".ep-tagline")?.innerText===tag',arg=manifest(dest)['tagline'])
        wait_ready()
        assert abs(audio.evaluate('a=>a.duration')-manifest(dest)['duration'])<.2
        assert not errors,errors
        log=dict(url=url,lang=lang,width=width,local=local,slots=coverage,chapters=6,played=tail,duration=dur,ended=True,
                 asset_sha_verified=(width>700 and not local),links=links,language_switch=dest,errors=errors)
        (out/(label+'.json')).write_text(json.dumps(log,indent=2,ensure_ascii=False),encoding='utf8')
        print('passed',label,len(coverage),'shots',round(dur,3),'s',flush=True)
    except Exception:
        print(label,'failure',errors,page.url,page.locator('body').inner_text()[:220])
        page.screenshot(path=out/(label+'_issue.jpg'),quality=75,type='jpeg')
        raise
    finally:page.close()

if __name__=='__main__':
    local='--offline' in sys.argv
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome')
        try:
            for size in (1360,390):
                for lang in ('zh','en'):
                    check(browser,lang,local,size)
        finally:browser.close()
