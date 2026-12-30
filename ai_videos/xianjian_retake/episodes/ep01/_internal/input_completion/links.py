from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 br=rt.chromium.launch(channel='chrome',headless=True)
 page=br.new_page(viewport={'width':1440,'height':880})
 url='http://127.0.0.1:8766/episode-preview?path=ai_videos%2Fxianjian_retake%2Fepisodes%2Fep01&view=shots&scene=s44&part=ep04'
 print(page.goto(url,wait_until='domcontentloaded').status,flush=True)
 page.wait_for_timeout(4700)
 print(page.locator('body').inner_text()[-190:],flush=True)
 print([s for s in page.locator("a").evaluate_all("els=>els.map(e=>e.href)") if 'seedance' in s or 'asset-library' in s][:5])
 br.close()

