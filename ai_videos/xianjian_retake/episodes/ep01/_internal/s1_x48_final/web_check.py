from common_s import *
from playwright.sync_api import sync_playwright
from urllib.parse import quote
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome');p=b.new_page();p.set_default_timeout(7800)
 p.goto('http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=game&scene=G189&view=casting&who=c34_%E8%B5%B5%E7%81%B5%E5%84%BF')
 p.wait_for_selector('.cast-grid article');print(p.locator('.cast-grid article').count(),p.locator('.cast-grid article').first.inner_text())
 print(p.locator('.cast-grid article button').evaluate_all("b=>b.slice(0,4).map(t=>t.outerHTML.slice(0,100))"))
 assert p.locator('.cast-grid article').count()==31
 p.get_by_text('并排看',exact=True).last.click()
 p.wait_for_function("()=>Array.from(document.querySelectorAll('dialog img')).filter(i=>i.naturalWidth>10).length===2")
 for i in range(1,11):
  p.locator('.cast-duo select').nth(1).select_option('ZB'+str(i));p.wait_for_function("()=>Array.from(document.querySelectorAll('.cast-duo img')).every(i=>i.complete&&i.naturalWidth>0)")
 print(p.locator('dialog img').evaluate_all('ss=>ss.map(s=>[s.naturalWidth,s.src.slice(-16)])'))
 for k in ['TC-0006','TC-0007']:
  p.goto('http://127.0.0.1:8766/evals/dataset/'+k)
  p.wait_for_timeout(2400)
  print(k,p.locator('body').inner_text()[-330:],p.locator('.case-evidence').count())

