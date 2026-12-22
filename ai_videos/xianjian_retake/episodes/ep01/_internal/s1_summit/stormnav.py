from stormscript import *
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome');p=b.new_page(viewport={'width':1422,'height':980});p.set_default_timeout(6900)
 p.goto('http://127.0.0.1:8766/evals/dataset/TC-0037',wait_until='domcontentloaded')
 for s in ['','/stages/filming','/stages/continuity/parts/ep01','/stages/continuity/preview/board/s1']:
  obj=p.locator('[role=treeitem][data-path="ai_videos/xianjian_retake'+s+'"]').first
  obj.wait_for()
  print(s,obj.inner_text(),obj.get_attribute('aria-expanded'),flush=True)
  if obj.get_attribute('aria-expanded')=='false':obj.locator('button.tree-disclosure').click()
  elif not obj.get_attribute('aria-expanded'):obj.click()
 p.wait_for_function("()=>document.querySelector('audio')?.duration>130")
 print(p.url)
 assert "storm_review_s1" in p.url
 b.close()

