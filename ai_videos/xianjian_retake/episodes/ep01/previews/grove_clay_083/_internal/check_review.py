"""Run the standalone transport and verify against both 60 fps films."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
from geo import OUT,ROOT,HERE
if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        try:
            page=browser.new_page(viewport=dict(width=1500,height=930),device_scale_factor=1)
            page.set_default_timeout(6000)
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto((HERE.parent/'review.html').as_uri(),wait_until='domcontentloaded')
            page.wait_for_function('()=>v.currentTime>.2 && vids[1].readyState>=2')
            page.keyboard.press('Space')
            page.wait_for_function('()=>!playing && v.paused')
            def settle():
                page.wait_for_function('()=>!v.seeking&&!v.hidden&&v.readyState>1')
                return page.evaluate('()=>[frame,Math.floor(v.currentTime*60+.00001),v.currentTime,idx,playing,v.playbackRate,v===vids[0]?0:1]')
            def verify(n=None):
                k,j,t,i,p,r,a=settle()
                assert k==j and (n is None or n==k) and not p,(k,j,t,i,p,r,a,n)
                return k
            steps=page.locator('#list button')
            assert steps.count()==34
            for ix in [0,7,16,21,29,32]:
                steps.nth(ix).click()
                num=verify()
                page.keyboard.press('ArrowRight')
                verify(num+1)
                page.keyboard.press('ArrowLeft')
                verify(num)
                page.keyboard.press('a')
                verify(num)
            page.evaluate('seek(2266)')
            page.mouse.move(38,50)
            verify(2266)
            page.wait_for_timeout(200)
            page.screenshot(path=str(OUT/'review.jpg'),quality=88)
            page.locator('[data-r=".5"]').click()
            page.keyboard.press('Space')
            page.wait_for_function('()=>playing&&v.playbackRate==.5&&frame>2276')
            n=page.evaluate('frame')
            page.locator('#b').click()
            page.wait_for_function('()=>playing&&v===vids[1]&&!v.hidden&&v.playbackRate==.5&&!v.seeking&&!v.paused')
            assert n<=page.evaluate('frame')<n+13
            page.keyboard.press('Space')
            page.locator('[data-r=".25"]').click()
            page.keyboard.press('Space')
            page.wait_for_timeout(700)
            assert page.evaluate('v.playbackRate===.25 && playing && !v.paused')
            page.keyboard.press('Space')
            page.keyboard.press('Shift+ArrowRight')
            verify()
            page.locator('[data-r="1"]').click()
            steps.nth(14).click()
            start=verify()
            page.keyboard.press('l')
            page.wait_for_function('()=>frame>cues[14][0]+25')
            page.wait_for_function('()=>frame<cues[14][0]+12')
            assert page.evaluate('loop===14&&playing===true&&idx===14')
            page.keyboard.press('l')
            page.keyboard.press('Space')
            page.evaluate('seek(2578)')
            page.keyboard.press('Space')
            page.wait_for_function('()=>frame===2579&&!playing')
            page.keyboard.press('Space')
            page.wait_for_function('()=>frame<40&&playing')
            page.keyboard.press('Space')
            page.set_viewport_size(dict(width=390,height=790))
            page.wait_for_timeout(150)
            page.screenshot(path=str(OUT/'review_mobile.jpg'),quality=89)
            assert page.evaluate('document.body.scrollWidth<=window.innerWidth')
            assert page.locator('#fail').is_hidden()
            assert not errors,errors
            print('PASS 34 steps, exact angle matching, single-frame forward/back, switch at 0.5x, 0.25x, repeat, end and restart, 390px viewport')
        except Exception as e:
            print('failure',e,errors,page.evaluate('()=>[document.body.innerText.slice(0,120), Array.from(document.querySelectorAll("video")).map(v=>[v.currentTime,v.readyState,v.hidden,v.paused])]'))
            page.screenshot(path=str(OUT/'review_failure.jpg'),quality=87)
            raise
        finally:browser.close()
