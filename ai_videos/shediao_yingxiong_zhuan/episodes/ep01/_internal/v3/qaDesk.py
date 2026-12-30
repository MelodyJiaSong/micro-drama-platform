from edition import *
from playwright.sync_api import sync_playwright
B=E/'cue';f=B/'配音审听.html'
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 tab=b.new_page(viewport=dict(width=1480,height=924));tab.set_default_timeout(90000);errs=[]
 tab.on('pageerror',lambda e:errs.append(str(e)))
 tab.goto(f.resolve().as_uri());tab.wait_for_function("master.readyState>=1 && el('picture').naturalWidth>0")
 assert tab.locator('#rows button').count()==207
 assert abs(tab.locator('#master').evaluate("v=>v.duration")-751.041667)<.04
 tab.screenshot(path=str(V/'qc/desk-start.jpg'))
 tab.locator('#role').select_option('杨铁心');assert tab.locator('#rows button').count()==53
 tab.locator('#find').fill('礼单');assert tab.locator('#rows button').count()==1
 tab.locator('#rows button').click();tab.wait_for_function('master.currentTime>167.2 && master.currentTime<172.5 && !master.paused')
 tab.locator('#dry').click();tab.wait_for_function('!single.paused && single.currentTime>.10 && master.paused')
 tab.evaluate('single.pause()')
 assert '韩宰相' in tab.locator('#line').inner_text()
 tab.screenshot(path=str(V/'qc/desk-select.jpg'))
 tab.locator('#find').fill('');tab.locator('#role').select_option('')
 tab.locator('#next').click();tab.wait_for_function("cues[j].id=='b07_1' && single.readyState>1 && !single.paused")
 tab.locator('#full').click();tab.wait_for_function("master.currentTime>170.12&& !master.paused && single.paused")
 tab.evaluate("master.pause();master.currentTime=740.753")
 tab.wait_for_function("cues[j].id=='f18_1' && shotId==213 && el('picture').naturalWidth>0")
 tab.set_viewport_size({'width':390,'height':844})
 tab.screenshot(path=str(V/'qc/desk-mobile.jpg'))
 width=tab.evaluate("document.body.scrollWidth");print('窄屏',width)
 assert width<=391
 tab.set_default_timeout(200000)
 times=tab.evaluate("""async()=>{let out=[];async function scan(c){let a=document.createElement('audio');a.preload='metadata';let wait=new Promise((yes,no)=>{a.onloadedmetadata=yes;a.onerror=()=>no(c.id)});a.src=c.wav;await wait;out.push([c.id,a.duration,c.secs]);a.removeAttribute('src');a.load()}for(let k=0;k<cues.length;k+=4)await Promise.all(cues.slice(k,k+4).map(scan));return out}""")
 assert len(times)==207 and all(abs(a-b)<.0001 for _,a,b in times),times[:3]
 assert not errs,errs
 dump(V/'qc/desk.json',dict(sha256=sha(f),windows=['杨铁心','礼单','郭啸天','珠宝','原混音','单句直接声'],width=width,times=times))
 print('桌面/手机与逐句校验',len(times));b.close()
