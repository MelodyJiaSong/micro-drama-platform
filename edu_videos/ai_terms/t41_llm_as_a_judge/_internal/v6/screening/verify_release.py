from pathlib import Path
import json,hashlib,zipfile,urllib.request
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parent
meta=json.loads((p.parents[2]/'previews/atlas-v6/audio_preview.json').read_text('utf8'))
base='http://127.0.0.1:8847/'
audio=p/'lecture.m4a'
digest=lambda x:hashlib.sha256(x).hexdigest()
h=digest(audio.read_bytes())
assert digest(urllib.request.urlopen(base+'lecture.m4a').read())==h
with zipfile.ZipFile(p/'Atlas.zip') as z:
    assert digest(z.read('lecture.m4a'))==h
    assert z.read('atlas.html')==(p/'atlas.html').read_bytes()
items=meta['items']
assert all(a['end']==b['t'] for a,b in zip(items,items[1:]))
checks=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge')
    for url in [base,(p/'atlas.html').as_uri()]:
        page=b.new_page(viewport=dict(width=1280,height=840))
        page.set_default_timeout(6000)
        page.goto(url)
        page.evaluate('audio.muted=true')
        page.click('#start')
        page.wait_for_function('audio.currentTime>0.3')
        assert abs(page.evaluate('audio.duration')-meta['duration'])<.2
        page.click('#play')
        for i in [0,7,8,21,35,40,49,58,59,64,71]:
            page.locator('#dashes button').nth(i).click()
            page.wait_for_function('i=>!audio.seeking&&last===i&&document.querySelectorAll("#dashes button")[i].classList.contains("active")',arg=i)
            assert abs(page.evaluate('audio.currentTime')-items[i]['t'])<.15
            checks.append(page.inner_text('#where'))
        page.evaluate('jump(S[32].start-.5)')
        page.click('#play')
        page.wait_for_function('last===32')
        page.evaluate('jump(D-1.1)')
        page.wait_for_function('audio.ended')
        page.close()
    b.close()
print('Web and offline OK',meta['duration'],h)
(p/'verification.json').write_text(json.dumps(dict(seconds=meta['duration'],sha256=h,jumps=checks,version=meta['version'],screening_review='待用户审阅'),ensure_ascii=False,indent=1),encoding='utf8')
