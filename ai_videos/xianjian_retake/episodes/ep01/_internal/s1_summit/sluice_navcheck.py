from sluice_views import *
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 pg=b.new_page(viewport={'width':1470,'height':935});pg.set_default_timeout(9500)
 pg.goto('http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board&scene=s1',wait_until='domcontentloaded')
 pg.wait_for_function('()=>document.querySelector(".sr-stage audio")?.duration>130')
 def expand(q):
  q=q.first;q.wait_for()
  if q.get_attribute('aria-expanded')=='false':q.locator('button.tree-disclosure').first.click()
 expand(pg.locator('[role=treeitem][data-path="ai_videos/xianjian_retake"]'))
 expand(pg.locator('[role=treeitem][data-path$="/filming"][data-path^="ai_videos/xianjian_retake/"]'))
 expand(pg.locator('[role=treeitem][data-path$="/parts/ep01"][data-path^="ai_videos/xianjian_retake/"]'))
 link=pg.locator('[role=treeitem][data-path$="/preview/board/s1"][data-path^="ai_videos/xianjian_retake/"]').first
 print('nav',link.inner_text(),flush=True);assert '双版' in link.inner_text()
 link.click();pg.wait_for_timeout(680)
 q=b.contexts[0].pages[-1]
 q.wait_for_function('()=>document.querySelector(".sr-stage audio")?.duration<138')
 q.locator('.sr-views button').last.click()
 q.wait_for_function('()=>document.querySelector(".sr-reference-grid img")?.naturalWidth>0')
 print('opened',q.url,flush=True)
 assert 'abyss_review_s1' in q.url
 print('ok',stamp())
 b.close()

