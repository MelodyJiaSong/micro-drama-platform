from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
import json
B=Path(__file__).resolve().parent
root='http://127.0.0.1:8766'
url=root+'/drama?drama=ai_videos/xianjian_retake&deck=fidelity&audit=lotus'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport=dict(width=1540,height=1060))
 p.set_default_timeout(30000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('response',lambda x:errors.append([x.status,x.url]) if x.status>=400 and x.status!=416 else None)
 p.goto(url,wait_until='domcontentloaded')
 try:
  p.locator('.fd-table').wait_for()
  p.wait_for_function("()=>[...document.querySelectorAll('.fd video')].filter(v=>v.readyState>=2 && !v.seeking).length===2")
  print(p.locator('.fd').inner_text()[:280],p.locator('.fd-table button').count(),flush=True)
  p.screenshot(path=str(B/'page.jpg'))
  print('selected',p.locator('a[aria-current="page"]').all_text_contents()[:4],flush=True)
  p.locator('.fd-ticks button').nth(2).click()
  p.wait_for_function("()=>Math.abs(document.querySelector('.fd video').currentTime-66.38)<.08")
  p.get_by_role('button',name='放大砖面').first.click()
  p.screenshot(path=str(B/'zoom.jpg'))
  for v in p.locator('.fd-film footer button:first-child').all():v.click()
  p.wait_for_function("()=>[...document.querySelectorAll('.fd video')].every(v=>!v.paused&&v.readyState>=2)")
  p.wait_for_timeout(600)
  print('playing',p.locator('.fd video').evaluate_all('vs=>vs.map(v=>[v.currentTime,v.videoWidth,v.paused])'))
  p.locator('.fd summary').first.click()
  assert p.locator('.fd img').first.evaluate('i=>i.complete && i.naturalWidth>0')
  p.locator('.fd summary').first.click()
  for q in ['float','arrival','hammer','shrine','cause','seed','bridge','signal']:
   p.locator('[data-choice="'+q+'"]').click()
   p.wait_for_function("()=>[...document.querySelectorAll('.fd video')].filter(v=>v.readyState>=2&&!v.seeking).length===2")
  p.locator('.fd-filters button').nth(1).click()
  assert p.locator('.fd-table button').count()==2
  p.set_viewport_size(dict(width=390,height=844));p.evaluate("document.querySelector('.fd').scrollIntoView()")
  p.screenshot(path=str(B/'phone.jpg'))
  print('phone',p.evaluate('()=>[document.querySelector(".fd").scrollWidth,document.querySelector(".fd").clientWidth]'),flush=True)
  p.set_viewport_size(dict(width=1440,height=900))
  for num in range(53,60):
   key=f'TC-{num:04}';p.goto(root+'/evals/dataset/'+key,wait_until='domcontentloaded')
   p.locator('h1').first.wait_for()
   p.wait_for_timeout(180)
   print(key,p.locator('h1').all_text_contents()[:2],flush=True)
   if num==54:p.screenshot(path=str(B/'case.jpg'))
  print('errors',errors[:5])
 except Exception as exc:
  print(p.locator("body").inner_text()[-390:],errors[:6])
  p.screenshot(path=str(B/'err.jpg'))
  raise
 finally:b.close()
