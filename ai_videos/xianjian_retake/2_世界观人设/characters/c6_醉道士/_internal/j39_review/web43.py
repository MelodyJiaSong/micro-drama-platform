from playwright.sync_api import sync_playwright
from pathlib import Path
w=Path(__file__).resolve().parent
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome');p=b.new_page(viewport={'width':1400,'height':990})
 try:
  p.goto('http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c6',wait_until='domcontentloaded')
  p.wait_for_function('()=>document.querySelector(".pc-head")?.innerText.includes("J43")&&document.querySelector(".pc-study-grid img")?.naturalWidth>1500')
  p.screenshot(path=str(w/'chosen.jpg'))
  for name,n in [('表情',4),('前后对照',2),('定妆全图',1)]:
   p.get_by_role('button',name=name,exact=True).first.click()
   p.wait_for_function('n=>{const x=Array.from(document.querySelectorAll(".pc-study-grid img"));return x.length===n&&x.every(i=>i.naturalWidth>0)}',arg=n)
  print(p.locator('.pc-head').first.inner_text())
  p.locator('.pc-head a').first.click()
  p.wait_for_function('()=>document.querySelector(".cast-img img")?.naturalWidth>1450')
  assert p.locator('.cast-img').first.inner_text()=='J43'
  print('OK',p.url)
 finally:
  p.screenshot(path=str(w/'selected_result.jpg'));b.close()
