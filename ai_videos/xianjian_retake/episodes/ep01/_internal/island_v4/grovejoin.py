from grovepublish import *
d2=new2/'preview.json';d3=new3/'preview.json'
q2=rd(d2);q3=rd(d3)
assert sha(R/q2['video'])==q2['sha256']==rd(two/'proof2.json')['video']
assert sha(R/q3['video'])==q3['sha256']==rd(three/'proof3.json')['video']
assert q2==rd(two/'publish.json')
p=two/'navigation_before.json'
if not p.exists():shutil.copy2(d2,p)
q2['navigation']=[v for v in q2['navigation'] if 'ep03_grove_screen'not in v['href']]
q2['navigation'].insert(1,dict(label='接着看 · 第 3 集林战新版',href=web(new3)+'&v='+q3['editVersion']))
for z in q2['navigation']:
 if 'ep03_landfall'in z['href']:z['label']='第 3 集 · 原整集剪辑'
assert rd(d2)==rd(two/'publish.json')
if q2!=rd(d2):
 tmp=two/'next.json';wr(tmp,q2);os.replace(tmp,d2);wr(two/'publish.json',q2)
print('crosslinks',q2['editVersion'],q3['editVersion'])
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True);pg=b.new_page(viewport={'width':1480,'height':886})
 errs=[];pg.on('pageerror',lambda v:errs.append(str(v)[:96]))
 pg.goto(rd(H/'checked2.json')['url'],wait_until='domcontentloaded')
 def on(q):pg.wait_for_function("a=>document.querySelector('.ep-player video')?.readyState>=2&&decodeURIComponent(document.querySelector('.ep-player video').currentSrc).includes(a)",arg=q['video'])
 on(q2)
 pg.locator('.ep-links a').filter(has_text='林战新版').first.click();on(q3)
 nav=q3['navigation']
 assert all(pg.locator('.ep-links a').filter(has_text=a['label']).first.get_attribute('href')==a['href']for a in nav)
 pg.locator('.ep-links a').filter(has_text='上一集').first.click();on(q2)
 assert not errs,errs
 wr(H/'crosslinks.json',dict(ep02=q2['sha256'],ep03=q3['sha256'],checked=True))
 print('tested 2 -> 3 -> 2')
 b.close()
