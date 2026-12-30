from playwright.sync_api import sync_playwright
import sys
from urllib.parse import quote
from pathlib import Path
root=Path(__file__).resolve().parents[2];m=Path(__file__).resolve().parent/sys.argv[1]
pp=m/'v2';f=root/'余杭客栈_分项验收.md'
href='http://127.0.0.1:8766/file/'+quote(f.relative_to(Path.cwd()).as_posix(),safe='')
with sync_playwright()as w:
 b=w.chromium.launch(channel='chrome',headless=True)
 tab=b.new_page(viewport={'width':1460,'height':911})
 tab.set_default_timeout(70000)
 tab.goto(href,wait_until='domcontentloaded')
 try:
  tab.get_by_text('原著还原度',exact=False).first.wait_for()
  print(href, tab.locator('body').inner_text()[:270], flush=True)
  print('tables',tab.locator('table').count(), 'links',tab.locator('a[href*="deck=sets"]').count())
  tab.screenshot(path=str(pp/'ledger.png'))
  for key in ('acceptance.json','westfinal06'):
   link=tab.locator('a[href*="'+key+'"]').first
   print(key,link.get_attribute('href'),flush=True)
   page=b.new_page()
   page.goto(link.get_attribute('href'),wait_until='domcontentloaded',timeout=110000)
   page.get_by_text('原著还原度'if key=='acceptance.json'else 'westfinal06',exact=False).first.wait_for(timeout=59000)
   print(page.locator('body').inner_text()[:115]);page.close()
 finally:
  print(tab.locator('body').inner_text()[-75:])
  b.close()
