import json
import hashlib
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import parse_qs, urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path.cwd()
FILM = ROOT / 'ai_videos/edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery'
OUT = FILM / '_internal/eval297b/player'
OUT.mkdir(parents=True, exist_ok=True)

def load(p):
    return json.loads(p.read_text(encoding='utf-8'))

if __name__ == '__main__':
    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome', headless=True)
        page = browser.new_page(viewport={'width': 1280, 'height': 1000})
        page.route('**/api/events*', lambda route: route.abort())
        for version in ['zh455ep01']:
            path = FILM / 'previews' / version
            notes = load(path / 'preview.json')
            video_file = ROOT / notes['video']
            video_sha = hashlib.sha256(video_file.read_bytes()).hexdigest()
            assert video_sha == notes['video_sha256'], 'Preview points to different video bytes'
            url = 'http://127.0.0.1:8767/episode-preview?path=' + path.relative_to(ROOT).as_posix()
            response = page.goto(url, wait_until='domcontentloaded', timeout=30000)
            page.wait_for_function('''() => {const v=document.querySelector('.ep-player > video'); return v && v.readyState >= 2 && v.videoWidth > 0;}''', timeout=30000)
            media = page.locator('.ep-player > video')
            info = media.evaluate('v=>({src:v.currentSrc,duration:v.duration,width:v.videoWidth,height:v.videoHeight})')
            assert parse_qs(urlsplit(info['src']).query)['path'] == [notes['video']], info
            assert abs(info['duration'] - notes['duration']) < .12, info
            assert (info['width'], info['height']) == (1080,1920), info
            with urlopen(Request(info['src'], headers={'Range':'bytes=0-1023'})) as r:
                payload = r.read()
                range_info = {'status': r.status, 'content_range': r.headers.get('Content-Range'), 'bytes': len(payload)}
            assert range_info['status'] == 206 and len(payload) == 1024, range_info
            samples = []
            # Seek to the first and last second, midpoints, and all actual shot boundaries.
            points = sorted(set([.3, notes['duration']/2, notes['duration']-.25] + [r['t']+.2 for r in notes['items']]))
            for t in points:
                media.evaluate('(v,t)=>{v.pause(); v.currentTime=t;}', t)
                page.wait_for_function('(t)=>{const v=document.querySelector(".ep-player > video");return Math.abs(v.currentTime-t)<.08 && !v.seeking;}', arg=t)
                page.wait_for_timeout(100)
                active = page.locator('.ep-timeline .ep-on')
                expected = max(i for i,x in enumerate(notes['items']) if x['t'] <= t)
                assert active.count() == 1
                assert page.locator('.ep-timeline .ep-seg').nth(expected).get_attribute('aria-current') == 'step'
                samples.append({'t':t, 'item':expected, 'label':page.locator('.ep-now-id').inner_text(),
                                'title':page.locator('.ep-now-title').inner_text()})
            # Click the timeline and chapter tabs, then verify actual media position and highlight.
            segments = page.locator('.ep-timeline .ep-seg')
            clicks = []
            for i in range(len(notes['items'])):
                segments.nth(i).click()
                page.wait_for_function('(t)=>Math.abs(document.querySelector(".ep-player > video").currentTime-t)<.5', arg=notes['items'][i]['t']+.05)
                media.evaluate('v=>v.pause()')
                clicks.append({'index':i,'time':media.evaluate('v=>v.currentTime')})
            for i,chapter in enumerate(notes['chapters']):
                page.locator('.ep-scene-timeline [role=tab]').nth(i).click()
                page.wait_for_function('(t)=>Math.abs(document.querySelector(".ep-player > video").currentTime-t)<.5', arg=chapter['t']+.05)
                media.evaluate('v=>v.pause()')
            media.evaluate('v=>{v.muted=true;v.currentTime=.2;return v.play()}')
            page.wait_for_timeout(700)
            advanced = media.evaluate('v=>v.currentTime')
            assert advanced > .6, advanced
            media.evaluate('v=>v.pause()')
            page.screenshot(path=str(OUT / f'{version}.png'), full_page=False)
            assert hashlib.sha256(video_file.read_bytes()).hexdigest() == video_sha, 'Video changed during browser verification'
            results.append({'version':version,'url':url,'http_status':response.status,'media':info,
                            'video_sha256':video_sha,
                            'range':range_info,'samples':samples,'timeline_clicks':clicks,
                            'playback_advanced_to':advanced,'screenshot':str(OUT/f'{version}.png')})
        browser.close()
    (OUT/'results.json').write_text(json.dumps({'status':'passed','checks':results},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'passed','pages':len(results),'output':str(OUT/'results.json')}))
