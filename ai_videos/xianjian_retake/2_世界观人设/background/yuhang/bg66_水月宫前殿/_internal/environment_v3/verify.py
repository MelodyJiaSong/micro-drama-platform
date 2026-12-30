from playwright.sync_api import sync_playwright
url="http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%83%8C%E6%99%AF&subject=bg66"
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 page=b.new_page(viewport={'width':1440,'height':920});downloads=[]
 page.on('download',lambda d:downloads.append(d.suggested_filename))
 print(page.goto(url,wait_until='domcontentloaded').status)
 page.locator('.asset-environments img').first.wait_for(timeout=75000)
 print(page.locator('article h2').first.inner_text())
 for x in page.locator('.asset-layout article figure button').all():
  x.click()
  img=page.locator('.asset-lib dialog[open] img')
  img.wait_for(timeout=5000)
  print(img.evaluate('async el=>{await el.decode();return [el.alt,el.naturalWidth,el.naturalHeight]}'))
  page.keyboard.press('Escape')
 print('downloads',downloads)
 assert "environment_v3" in page.locator(".asset-environments img").first.get_attribute("src")
 page.goto("http://127.0.0.1:8766/seedance-inputs?scene=xianjian_retake%2Fep01%2Fep04_s1",wait_until="domcontentloaded")
 first=page.locator(".ss-bggrid button").first
 first.wait_for(timeout=45000)
 print(first.inner_text(),page.locator(".ss-state").count())
 assert "environment_v3" in first.locator("img").get_attribute("src")
 first.click()
 img=page.locator('dialog[open] img, [role=dialog] img').last
 img.wait_for(timeout=7000)
 assert "environment_v3" in img.get_attribute("src") and img.evaluate("async el=>{await el.decode();return el.naturalWidth}") == 1672
 print("preview OK",downloads)
 b.close()

