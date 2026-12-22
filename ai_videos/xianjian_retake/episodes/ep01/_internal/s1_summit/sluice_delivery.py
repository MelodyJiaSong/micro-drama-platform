from sluice_views import *
from urllib.parse import unquote
url='http://127.0.0.1:8766/episode-preview?path='+rel(reel)+'&audio=1'
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome');pg=b.new_page(viewport={'width':1520,'height':955})
 pg.goto(url,wait_until='domcontentloaded')
 pg.wait_for_function('()=>document.querySelector(".sr-stage audio")?.duration>130')
 link=pg.get_by_role('link',name='下载两版 MP4').first
 href=link.get_attribute('href',timeout=15000)
 with pg.expect_download()as grab:link.click()
 download=grab.value
 print('download',href,download.suggested_filename,flush=True)
 assert sha(download.path())==sha(reel/'s1-twin-preview.zip')
 pg.goto('http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board&scene=s1',wait_until='domcontentloaded')
 pg.wait_for_function('()=>document.querySelector(".sr-stage audio")?.duration>130')
 print('nav',pg.locator('[role=treeitem]').filter(has_text='双版预览').count(),flush=True)
 links=pg.locator('[role=treeitem][data-path]').evaluate_all("els=>els.filter(el=>el.getAttribute('data-path').includes('preview')&&el.getAttribute('data-path').endsWith('/s1')).map(e=>[e.getAttribute('data-path'),e.textContent.slice(0,45)])")
 print(links[:6])
 print('OK',stamp())
 b.close()

