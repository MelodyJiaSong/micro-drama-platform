from base import *
from playwright.sync_api import sync_playwright
with sync_playwright() as rt:
 b=rt.chromium.launch(channel="chrome")
 p=b.new_page(viewport={'width':1500,'height':900})
 p.goto('http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%83%8C%E6%99%AF',wait_until='domcontentloaded')
 p.locator('.er-catalog a').first.wait_for(timeout=60000)
 print(p.locator('.asset-lib header').inner_text(),p.locator(".er-catalog a").count(),p.locator(".er-catalog img").count(),flush=True)
 assert p.locator(".er-catalog a").count()==98
 p.locator('.er-catalog a[href$="id=palace"]').click()
 p.locator('.er-pair').wait_for(timeout=30000)
 print(p.url,p.locator('.er-pair img').evaluate_all("async xs=>Promise.all(xs.map(async i=>{await i.decode();return i.naturalWidth}))"),flush=True)
 p.goto('http://127.0.0.1:8766/asset-library?drama=xianjian_retake&category=%E8%A7%92%E8%89%B2&subject=c34',wait_until='domcontentloaded')
 p.locator('.asset-main figure').first.wait_for(timeout=65000)
 print(p.locator('.asset-lib header').inner_text(),p.locator('.asset-main figure').count(),p.locator('.asset-layout article p').first.inner_text())
 b.close()
