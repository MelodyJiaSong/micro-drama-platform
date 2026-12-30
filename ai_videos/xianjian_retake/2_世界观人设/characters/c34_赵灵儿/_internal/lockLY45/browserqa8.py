from cut8 import *; new=dest;link=url;w=v8
ranges=[None,(1,6),(7,22),(23,43),(44,52),(53,66),(67,73),(74,85),(86,95),(96,109),(110,119)]
from playwright.sync_api import sync_playwright
from zipfile import ZipFile
import urllib.request
def test():
    checked=[]
    bad=[]
    with sync_playwright() as rt:
        br=rt.chromium.launch(channel='chrome',headless=True)
        pg=br.new_page(viewport={'width':1400,'height':920})
        pg.set_default_timeout(9000)
        pg.on('pageerror',lambda e: bad.append(str(e)))
        pg.on('response',lambda r:bad.append([r.status,r.url]) if r.status>=400 else None)
        for n in map(int,sys.argv[1:]):
            path=new(n)/'audio_preview.json';a=read(path)
            pg.goto(host+link(n),wait_until='domcontentloaded')
            print(n,a['title'],flush=True)
            try:
                pg.wait_for_function("()=>document.querySelector('.sr-picture img')?.naturalWidth>0")
                au=pg.locator('audio').first
                length,played=au.evaluate("""async a=>{if(a.muted||a.volume<=0)throw new Error("initial mute");a.muted=true;await a.play();await new Promise(r=>setTimeout(r,350));a.pause();return [a.duration,a.currentTime]}""")
                assert abs(length-a['duration'])<.06 and played>.10,(length,played)
                assert [r['id']for r in a['chapters']]==[f's{i}'for i in range(ranges[n][0],ranges[n][1]+1)]
                assert all(pg.locator('a[href="'+k['href']+'"]').count() for k in a['navigation']),a['navigation']
                for row in a['chapters']:
                    au.evaluate('(a,t)=>{a.currentTime=t}',row['t']+.14)
                    pg.wait_for_function("""s=>document.querySelector('.ep-scene-timeline [aria-selected=true]')?.textContent.includes(s)&&document.querySelector('.sr-picture img')?.naturalWidth>0""",arg=row['title'])
                    def exact(t):
                        item=next(i for i in reversed(a['items']) if i['t']<=t)
                        expected=next((f['image'] for f in reversed(item['frames']) if f['t']<=t),item['image'])
                        pg.wait_for_function("""s=>{const el=document.querySelector('.sr-picture img');return el.complete&&el.naturalWidth>0&&new URL(el.currentSrc).searchParams.get('path')===s}""",arg=expected)
                        pg.locator('.sr-picture img').evaluate('img=>img.decode()')
                    exact(row['t']+.14)
                cue=a['cues'][-1]
                au.evaluate('(a,t)=>{a.currentTime=t}',(cue['t']+cue['end'])/2)
                pg.wait_for_function("s=>document.querySelector('.sr-picture .sr-caption')?.textContent===s",arg=cue['text'])
                assert abs(a['items'][-1]['end']-length)<.06
                exact((cue['t']+cue['end'])/2)
                pg.wait_for_timeout(180)
                pg.screenshot(path=str(w/f'screen{n}.jpg'))
                if n>=1:
                    pg.locator('.sr-views button',has_text='模型参考').click()
                    pg.wait_for_function("()=>[...document.querySelectorAll('.sr-views ~ * img')].some(i=>i.naturalWidth>0)")
                    pg.locator('.sr-views button',has_text='故事板').click()
                    for k in a['downloads']:
                        href=pg.locator('a[download="'+k['file']+'"]').first.get_attribute('href')
                        with urllib.request.urlopen(host+href if href.startswith('/') else href) as r:
                            assert r.read(2)==b'PK'
                        with ZipFile(new(n)/k['file'])as z:assert z.testzip() is None
                checked.append(dict(n=n,length=length,played=played,chapters=len(a['chapters']),digest=sha(path)))
                print('ok',n,round(length,2),flush=True)
            except Exception as err:
                print('bad',bad[:2],pg.locator('body').inner_text()[:260],flush=True)
                raise
        br.close()
    assert not bad,bad[:3]
    for record in checked:save(w/f"web{record['n']}.json",record)
if __name__=='__main__':test()
