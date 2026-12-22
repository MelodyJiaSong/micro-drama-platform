from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge')
    for w,h in [(1360,850),(390,844)]:
        p=b.new_page(viewport=dict(width=w,height=h))
        p.on("pageerror",lambda e:print(e))
        p.goto('http://127.0.0.1:8842/')
        p.set_default_timeout(3500)
        p.click('#start button')
        p.wait_for_timeout(450)
        p.click('#play')
        print(w,p.inner_text('#time'),p.inner_text('#sub'))
        assert p.evaluate('t>0 && !playing')
        for button in p.locator('nav button').all():button.click()
        print(p.evaluate("""()=>S.flatMap((s,i)=>{
          jump(s.start+(s.end-s.start)*.84);
          let box=id=>$(id).getBoundingClientRect()
          return box('note').bottom>box('sub').top||box('note').bottom>box('frame').bottom-0.08*box('frame').width||$('work').scrollWidth>$('work').clientWidth+1?[i+1]:[]})"""))
        p.evaluate('jump(S[14].end-1)')
        p.wait_for_timeout(500)
        p.screenshot(path=str(Path(__file__).parent/f"board_{w}.png"))
        p.click('#full')
        p.wait_for_function('!!document.fullscreenElement')
        p.keyboard.press('Space')
        p.evaluate('jump(D-.2)')
        p.wait_for_timeout(460)
        assert p.evaluate('t===D && !playing')
        p.close()
    b.close()
