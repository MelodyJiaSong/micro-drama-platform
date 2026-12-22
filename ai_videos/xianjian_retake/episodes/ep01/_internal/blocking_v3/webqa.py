from shared import *
from playwright.sync_api import sync_playwright
url='http://127.0.0.1:8766/episode-preview?path='+rel(dest)
boardurl='http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board'
v=read(dest/'audio_preview.json')
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True)
    page=b.new_page(viewport=dict(width=1536,height=955))
    page.set_default_timeout(16000)
    bad=[]
    page.on('pageerror',lambda e:bad.append(str(e)[:160]))
    from urllib.parse import unquote
    optional=[]
    def monitor(r):
        if r.status==404 and unquote(r.url).endswith('path='+rel(dest)+'/filming.json'):optional.append(r.status)
        elif r.status>=400:bad.append((r.status,r.url[:156]))
    page.on('response',monitor)
    try:
        for audio in [False,True]:
            player='audio' if audio else 'video'
            page.goto(url+('&audio=1' if audio else ''),wait_until='domcontentloaded')
            page.wait_for_function("m=>document.querySelector(m)?.readyState>=1",arg=player)
            buttons=page.locator('.ep-timeline .ep-seg')
            print(player,buttons.count(),flush=True)
            assert page.get_by_role('link',name='逐镜故事板与生成参考').count()==1
            assert buttons.count()==93
            duration=page.locator(player).first.evaluate("v=>{v.muted=true;v.play();return v.duration}")
            assert abs(duration-v['duration'])<.07
            page.wait_for_function("m=>document.querySelector(m).currentTime>.25",arg=player)
            page.locator(player).first.evaluate("v=>v.pause()")
            for idx,it in enumerate(v['items']):
                buttons.nth(idx).evaluate("(b,m)=>{b.click();document.querySelector(m).pause()}",player)
                page.wait_for_function("n=>document.querySelectorAll('.ep-timeline .ep-seg')[n]?.getAttribute('aria-current')==='step'",arg=idx)
                current=page.locator(player).first.evaluate('v=>v.currentTime')
                assert abs(current-it['t'])<.25,(idx,current,it['t'])
                if audio:
                    page.wait_for_function("f=>{let i=document.querySelector('.sr-picture img');return i?.complete && i.naturalWidth>0 && decodeURIComponent(i.src).includes(f)}",arg=it['image'])
                if idx in [2,78]:
                    if not audio:
                        page.wait_for_function('()=>{const v=document.querySelector("video");return v.readyState>=2&&!v.seeking}')
                        page.wait_for_timeout(220)
                    page.screenshot(path=str(work/(player+str(idx)+'.jpg')))
            print('scrubbed',player,duration,flush=True)
        page.goto(boardurl,wait_until='domcontentloaded')
        page.locator('.dr-board-content').wait_for()
        rail=page.locator('.dr-shot')
        print(rail.count(),page.locator('b.sb-thumb-label').count(),page.locator('.sb-packs').count(),flush=True)
        page.screenshot(path=str(work/'board.jpg'))
        assert rail.count()==399
        assert page.locator('b.sb-thumb-label').count()==93
        entries=[st for sc in read(folders()[2])['scenes'][:6] for st in sc['shots']]
        for idx in [0,2,4,9,15,25,36,47,66,76,79,80,81,82,88,92]:
            rail.nth(idx).evaluate("b=>{b.click();document.querySelector('audio').pause()}")
            page.wait_for_function("n=>document.querySelectorAll('.dr-shot')[n].getAttribute('aria-current')==='step'",arg=idx)
            page.locator('.sb-packs').wait_for()
            page.locator('.sb-packs details').evaluate('d=>d.open=true')
            images=page.locator('.sb-packs img')
            expected=[i['path'] for pk in entries[idx]['generationPacks'] for i in pk['images']]
            got=images.evaluate_all("a=>a.map(i=>{i.loading='eager';return decodeURIComponent(i.src)})")
            assert len(got)==len(expected) and all(y in x for x,y in zip(got,expected)), (idx,got[:1],expected[:1])
            page.wait_for_function("()=>[...document.querySelectorAll('.sb-packs img')].every(im=>im.complete&&im.naturalWidth>1)")
            if idx==80:
                page.locator('.sb-packs').screenshot(path=str(work/'references.jpg'))
        print('web',bad[:4],flush=True)
        assert not bad
        save(work/'web.json',dict(movie=url,board=boardurl,errors=bad,optionalFilmMetadata=optional,checkedTimeline=186,checkedReferenceViews=16,rail=399))
    except:
        print(page.locator('body').inner_text()[-330:],bad[:4],flush=True)
        page.screenshot(path=str(work/'web_error.jpg'))
        raise
    finally:b.close()
