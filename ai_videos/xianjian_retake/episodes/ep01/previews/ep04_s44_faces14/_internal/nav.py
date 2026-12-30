from playwright.sync_api import sync_playwright
from pathlib import Path
z=Path(__file__).parent
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome')
 p=br.new_page(viewport={'width':1450,'height':950})
 p.set_default_timeout(9000)
 p.goto('http://127.0.0.1:8766/')
 nav=p.locator('nav.sidebar');btn=p.locator('.seed-nav-entry')
 btn.wait_for();nav.evaluate('n=>n.scrollTop=n.scrollHeight')
 p.wait_for_timeout(500);print('sticky',btn.bounding_box())
 btn.click();p.locator('.seed-files').first.wait_for()
 p.goto('http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake/ep01/s44')
 p.wait_for_timeout(3200)
 print('entry',p.get_by_text('S44 · Seedance 输入',exact=True).count())
 print(nav.inner_text()[:520])
 nav.screenshot(path=str(z/'nav.png'))
 p.get_by_text('S44 · Seedance 输入',exact=True).first.click()
 p.locator('.seed-files').first.wait_for()
 nav.screenshot(path=str(z/'nav2.png'))
 br.close()
