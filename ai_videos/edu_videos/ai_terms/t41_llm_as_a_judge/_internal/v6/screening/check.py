from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
here=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge')
    for width in (1200,390):
        page=browser.new_page(viewport=dict(width=width,height=820))
        errors=[]
        page.set_default_timeout(5000)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((here/'atlas.html').as_uri() if not sys.argv[1:] else sys.argv[1])
        print('js errors',errors,flush=True)
        page.add_style_tag(content='*{transition:none!important}')
        print(width,page.evaluate("""()=>{
        let alerts=[]
        $('cover').hidden=true
        for(let s of S){
          for(let u of [.12,.4,.86]){
            draw(s.start+u*(s.end-s.start))
            let box=x=>x.getBoundingClientRect()
            let plot=box($('plot')),note=box($('note')),sub=box($('sub'))
            let e=[]
            if($('plot').scrollHeight>$('plot').clientHeight+2)e.push('plot')
            if(note.bottom>sub.top+1)e.push('note')
            if($('title').offsetHeight>box($('film')).width*.057)e.push('title')
            if([...document.querySelectorAll('#plot *')].some(el=>el instanceof SVGElement?box(el).width>0&&(box(el).right>plot.right+3||box(el).left<plot.left-3):el.clientWidth>0&&el.scrollWidth>el.clientWidth+2))e.push('width')
            if(e.length)alerts.push([s.k,u,e])
          }
          for(let c of s.cues){$('sub').textContent=c[1];if($('sub').scrollHeight>$('sub').clientHeight+2)alerts.push([s.k,c[1]])}
        }
        return [alerts,document.body.scrollWidth,document.querySelectorAll('nav button').length]
        }"""),flush=True)
        if width==1200:
            for k in (4,14,33,35,41,43,46,50,52,62,68,72):
                page.evaluate("k=>{let s=S[k-1];draw(s.start+(s.end-s.start)*.78)}",k)
                page.locator('#film').screenshot(path=str(here/f'sample{k}.png'))
        if sys.argv[1:]:
            page.click('#play')
            page.wait_for_function("audio.currentTime>.35")
            for b in page.locator('nav button').all():
                b.click()
                page.wait_for_function("!audio.seeking && audio.readyState>=2")
            page.click('#full')
            page.wait_for_function('!!document.fullscreenElement')
            page.evaluate('jump(D-1)')
            page.wait_for_function('audio.ended',timeout=12000)
            print('duration, ended',page.evaluate('[D,audio.duration,audio.ended]'))
        print(errors)
        assert not errors
        page.close()
    browser.close()
