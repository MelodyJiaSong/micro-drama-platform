from playwright.sync_api import sync_playwright
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome');p=b.new_page(viewport={'width':1460,'height':935});p.set_default_timeout(14000)
 for i in (3,4,5):
  p.goto('http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c'+str(i),wait_until='domcontentloaded')
  for cap,stem in [('本角色 · 实机与剧照对照','c'+str(i)),('三人 · 游戏、定妆与剧照','trio')]:
   p.get_by_role('button',name=cap,exact=True).first.click()
   p.wait_for_function("s=>[...document.querySelectorAll('button.pc-raw img')].some(i=>i.naturalWidth===1250 && i.src.includes(s+'.png'))",arg=stem)
  print(i,p.url)
 b.close()
