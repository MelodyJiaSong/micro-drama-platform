from publish import board,read,work,folder,parts,navfile,musicfile
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8766'
nav=read(navfile)
assert {x['id']:int(x['part'][2:]) for x in nav['scenePreviews'] if x['id'] in parts}==parts
with sync_playwright() as runtime:
    br=runtime.chromium.launch(channel='chrome',headless=True)
    pg=br.new_page(viewport={'width':1440,'height':1040})
    pg.set_default_timeout(14000)
    errors=[]
    pg.on('pageerror',lambda e:errors.append(str(e)))
    for n in [2,3,4,5,6]:
        a=read(board(n)/'audio_preview.json')
        pg.goto(base+'/episode-preview?path='+board(n).as_posix()+'&audio=1',wait_until='domcontentloaded')
        pg.wait_for_function("()=>document.querySelector('.sr-picture img')?.naturalWidth>0")
        au=pg.locator('audio').first
        duration,played=au.evaluate("""async a=>{a.muted=true; await a.play();await new Promise(r=>setTimeout(r,310));a.pause();return [a.duration,a.currentTime]}""")
        assert abs(duration-a['duration'])<.04 and played>.1
        for row in a['chapters']:
            au.evaluate('(a,t)=>{a.currentTime=t}',row['t']+.16)
            pg.wait_for_function("""s=>document.querySelector('.ep-scene-timeline [aria-selected=true]')?.textContent.includes(s)&&document.querySelector('.sr-picture img')?.naturalWidth>0""",arg=row['title'])
        print(n,duration,len(a['chapters']),flush=True)
    for n,t in [(2,307.92),(10,268.66)]:
        pg.goto(base+'/episode-preview?path='+folder(n).as_posix(),wait_until='domcontentloaded')
        pg.wait_for_function("()=>document.querySelector('.ep-player video')?.readyState>=1")
        v=pg.locator('.ep-player video')
        res=v.evaluate("""async (v,t)=>{v.muted=true;v.currentTime=t-.6; await v.play();const f=v.webkitDecodedFrameCount;for (let i=0;i<50&&v.currentTime<t+.8;i++) await new Promise(r=>setTimeout(r,80));v.pause();return [v.currentTime,v.webkitDecodedFrameCount-f,v.error?.message]}""",t)
        assert res[0]>t+.7 and res[1]>20 and not res[2],res
        v.screenshot(path=str(work/f'cross{n}.jpg'))
        print(n,'join',res,flush=True)
    assert not errors,errors
    br.close()
