from base import *
from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1470,'height':1060})
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('response',lambda r:errors.append((r.status,r.url[:95])) if r.status>=400 else None)
 p.goto('http://127.0.0.1:8766/evals/dataset/TC-0060',wait_until='domcontentloaded',timeout=50000)
 try:p.get_by_text('测试图片审查能不能发现',exact=False).first.wait_for(timeout=22000)
 except:pass
 page=p.locator("body").inner_text();print(page[-500:],errors[:3])
 print('images',p.locator("img").evaluate_all("arr=>arr.map(i=>i.naturalWidth)"))
 p.screenshot(path=str(F/'tc60.png'))
 dump(F/'ui60.json',dict(text=page,errors=errors))
 b.close()
