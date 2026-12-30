from audit import *
from playwright.sync_api import sync_playwright
import time
folder=root/'live';folder.mkdir(exist_ok=True)
prefix='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck='
start=time.monotonic()
def note(*a):print(round(time.monotonic()-start,2),*a,flush=True)
with sync_playwright()as rt:
 b=rt.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1550,'height':1000})
 p.set_default_timeout(480000)
 p.on("request",lambda r:note('>',r.url[:153])if r.resource_type in ('xhr','fetch')else None)
 p.on("response",lambda r:note(r.status,r.url[:153])if r.request.resource_type in ('xhr','fetch')or r.status>=400 else None)
 p.on("pageerror",lambda e:note('error',str(e)[:153]))
 p.goto(prefix+'moon&id=stonegate&instance=shuiyue',wait_until='domcontentloaded')
 for i in range(32):
  try:p.locator('section[aria-label="环境实例"]').wait_for(timeout=15000);break
  except Exception:
   note(i,p.locator('body').inner_text()[-220:])
   p.screenshot(path=folder/'pending.jpg')
 else:raise RuntimeError('页面未加载完成')
 note('ok',p.url)
 p.screenshot(path=folder/'stonegate.jpg')
 links=p.locator('a').evaluate_all("els=>els.map(x=>[x.innerText,x.href])")
 dump(folder/'links.json',links)
 note(len(links))
 sec=p.locator('section[aria-label="环境实例"]')
 sec.locator('.er-instance').click()
 cmd=p.locator('.place-command');cmd.wait_for()
 p.screenshot(path=folder/'instance.jpg')
 link=p.locator('main a[download][href*=".blend"]').first
 note('link',link.get_attribute('href'))
 with p.expect_download(timeout=480000)as dl:link.click()
 f=dl.value;note('download',f.suggested_filename,sha(f.path()))
 b.close()