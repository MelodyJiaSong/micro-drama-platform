"""只在正式管理应用上验收浏览、下载、播放器。单独 Chrome，不使用用户 profile。"""
from book import *
from playcheck import browser,sync_playwright
from urllib.parse import unquote
import sys,time
library=HOST+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=characters'
def contents(page):
    return page.locator('body').inner_text()
def walk(suffix,probe):
    with sync_playwright() as api:
        chrome=browser(api)
        try:
            pg=chrome.new_page(viewport=dict(width=1536,height=980))
            pg.set_default_timeout(80000)
            path=M/'work'/'web'/suffix
            path.mkdir(parents=True,exist_ok=True)
            def capture(label):
                pg.screenshot(path=str(path/(label+'.png')))
                textfile(path/(label+'.txt'),contents(pg))
                details=pg.locator('a, img, button, video').evaluate_all("""items=>items.map(e=>({tag:e.tagName,txt:e.innerText||e.alt,title:e.title,href:e.href||e.currentSrc||e.src||'',aria:e.getAttribute('aria-label'),cls:e.className,size:e.naturalWidth||e.videoWidth}))""")
                textfile(path/(label+'.json'),json.dumps(details,ensure_ascii=False,indent=2))
            probe(pg,capture,path)
        finally:chrome.close()
def inspect(pg,snap,path):
    pg.goto(web(head('k6001')),wait_until='domcontentloaded')
    pg.get_by_text('看他放手的三次。',exact=False).last.wait_for()
    pg.wait_for_timeout(1500)
    snap('k6001')
    print('PAGE',unquote(pg.url),pg.locator('img').count(),contents(pg)[-260:],flush=True)
    pg.goto(library,wait_until='domcontentloaded')
    pg.get_by_text('醉道士',exact=False).last.wait_for(state='attached')
    pg.wait_for_timeout(1200)
    print('LIB',contents(pg)[0:370],flush=True)
    snap('library')
    for item in pg.get_by_text('醉道士',exact=False).all()[:9]:
        print(item.evaluate('e=>e.outerHTML.slice(0,230)'),flush=True)
    pg.get_by_text('醉道士',exact=False).last.click()
    pg.wait_for_timeout(1600)
    snap('card')
    print('CARD',unquote(pg.url),contents(pg)[-480:],flush=True)
if __name__=='__main__':walk('first',inspect)
