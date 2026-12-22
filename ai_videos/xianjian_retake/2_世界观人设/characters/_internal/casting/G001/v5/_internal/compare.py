from publish import *
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
def baseline():
 with sync_playwright() as pw:
  br=pw.chromium.launch(channel='chrome',headless=True)
  page=br.new_page(viewport={'width':1640,'height':1140})
  page.set_default_timeout(20000)
  page.goto(gallery,wait_until='domcontentloaded')
  page.locator('.cast-grid').first.wait_for()
  page.wait_for_function("()=>document.querySelectorAll('.cast-img img').length===10&&Array.from(document.querySelectorAll('.cast-img img')).every(t=>t.complete&&t.naturalWidth>=900)")
  assert page.locator('.cast-grid').count()==1
  assert 'X28.png'in unquote(page.locator('.cast-img img').nth(2).get_attribute('src'))
  page.goto(cardurl,wait_until='domcontentloaded');page.locator('.pc-page .pc-head').first.wait_for()
  print(page.locator('.pc-head').first.inner_text()[:100])
  br.close()
if __name__=='__main__':baseline()

