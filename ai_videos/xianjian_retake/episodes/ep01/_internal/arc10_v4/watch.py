from gallery import *
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 pg=b.new_page(viewport=dict(width=1320,height=960))
 pg.goto("http://127.0.0.1:8779/",wait_until='domcontentloaded')
 pg.locator('article').first.wait_for()
 assert pg.locator('article').count()==68
 pg.locator('#ep').select_option('10')
 assert 0<pg.locator('article:visible').count()<68
 pg.locator('#ep').select_option('')
 pg.locator('#find').fill('赵灵儿')
 assert pg.locator('#c34').is_visible()
 pg.locator('#find').fill('')
 pg.wait_for_function("()=>document.querySelector('article img').naturalWidth>1")
 pg.screenshot(path=str(w/'wardrobe.jpg'))
 results=[]
 for i in ids:
  r=pg.locator('#c'+str(i)).evaluate("""async a=>{let img=a.querySelector("img"),v=a.querySelector("video");img.loading="eager"; await img.decode();v.muted=true;await v.play();v.pause();await new Promise((ok,err)=>{v.onseeked=ok;v.onerror=err;v.currentTime=v.duration*.75;});let r=[img.naturalWidth,v.videoWidth,v.duration,v.currentTime];v.removeAttribute('src');v.load();return r}""")
  assert r[0]>600 and r[1]>200 and r[2]>4 and r[3]>2,(i,r)
  results.append([i,*r])
 b.close()
 save(w/'gallery_web.json',results)
 print('browser loaded',len(results))
