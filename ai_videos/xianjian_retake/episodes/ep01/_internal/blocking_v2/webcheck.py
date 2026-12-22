from common import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
V=read(NEXT/'audio_preview.json')
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True)
    page=b.new_page(viewport=dict(width=1550,height=950))
    page.set_default_timeout(10000)
    bad=[]
    page.on('pageerror',lambda e:bad.append(str(e)[:160]))
    page.on('response',lambda r: bad.append((r.status,r.url[:170])) if r.status>=400 else None)
    url='http://127.0.0.1:8766/episode-preview?path='+rel(NEXT)+'&audio=1'
    page.goto(url,wait_until='domcontentloaded')
    page.wait_for_function("()=>document.querySelector('.sr-stage audio')?.readyState>=1")
    buttons=page.locator('.ep-timeline .ep-seg')
    assert buttons.count()==93
    def where():
        return page.evaluate("""()=>{const a=document.querySelector('.sr-stage audio');return [a.currentTime, a.duration,document.querySelector('.ep-now-id')?.innerText,document.querySelector('.sr-picture img')?.src]}""")
    assert abs(where()[1]-V['duration'])<.02
    page.locator('.sr-picture').click()
    page.wait_for_function("()=>document.querySelector('.sr-stage audio').currentTime>.3")
    page.locator('.sr-picture').click()
    ids=[0,1,2,3,4,24,25,46,47,50,55,56,63,73,74,79,80,81,82,83,92]
    for idx in ids:
        t=V['items'][idx]
        buttons.nth(idx).evaluate("b=>{b.click();document.querySelector('.sr-stage audio').pause()}")
        page.wait_for_function("n=>document.querySelectorAll('.ep-timeline .ep-seg')[n]?.getAttribute('aria-current')==='step'",arg=idx)
        page.wait_for_function("f=>{let i=document.querySelector('.sr-picture img');return i?.complete && i.naturalWidth>0 && decodeURIComponent(i.src).includes(f)}",arg=t['image'])
        z=where()
        if abs(z[0]-t['t']-.05)>.04 or t['shot'] not in z[2]:raise ValueError((z,t['t']))
    for sec in [12.95,15.82,290.94,295.27,335.13]:
        page.evaluate("t=>document.querySelector('.sr-stage audio').currentTime=t",sec)
        page.wait_for_function("f=>{let i=document.querySelector('.sr-picture img');return i?.complete && i.naturalWidth>0 && decodeURIComponent(i.src).includes(f)}",arg=next(f['image'] for i in reversed(V['items']) for f in reversed(i['frames']) if f['t']<=sec))
    print('clock',where()[:3],flush=True)
    page.goto('http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board',wait_until='domcontentloaded')
    try:
        page.locator('.dr-board-content').wait_for()
        print('board',page.locator('.dr-shot').count(),page.locator('.dr-shot').nth(2).inner_text()[:80],flush=True)
        print('nav',page.evaluate("""()=>[...document.querySelectorAll('a')].filter(x=>x.href.includes('blocking_v2')).map(x=>x.href).slice(0,9)"""),flush=True)
    except Exception:print('board not ready',page.locator('body').inner_text()[-420:])
    print('errors',bad[:5],flush=True)
    b.close()
    save(work/'web_check.json',dict(url=url,duration=V['duration'],clicked=ids,errors=bad,panels=sum(len(x['frames']) for x in V['items'])))

