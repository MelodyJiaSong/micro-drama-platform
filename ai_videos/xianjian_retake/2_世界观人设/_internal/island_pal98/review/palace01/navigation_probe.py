from playwright.sync_api import sync_playwright
import json,sys,hashlib
from pathlib import Path
base=Path(sys.argv[1])
with sync_playwright()as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-gpu','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':1280,'height':900},accept_downloads=True)
 page.set_default_timeout(500000)
 def inspect(url):
  res=page.goto(url,wait_until='domcontentloaded',timeout=180000)
  print(res.status,url,flush=True)
 from urllib.parse import unquote
 url="http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background"
 inspect(url)
 page.wait_for_selector("article.place-library input[type=search]",timeout=720000)
 def details():
  return page.locator('article.place-library').inner_text()
 root=details()[:140]
 page.locator('article.place-library input[type=search]').fill("shuiyue.palace")
 page.locator('article.place-library .place-grid a').filter(has_text="主供殿").first.click()
 page.wait_for_selector('article.place-library a[href*="deck=moon"]')
 for instance,worker in [('shuiyue','palace01'),('shuiyue_after','afterpalace01')]:
  log=(base/'review'/worker/'navigation.txt').open('w',encoding='utf8')
  def say(*a):print(*a,file=log,flush=True);print(*a,flush=True)
  say(url,root)
  state=page.locator('article.place-library a[href*="space=shuiyue.palace&instance='+instance+'"]').filter(has_text="遇袭后" if worker.startswith("after") else "首访")
  if state.count():state.first.click(timeout=50000)
  page.wait_for_timeout(1200)
  say(page.url,details()[:850])
  cards=page.locator('article.place-library .place-grid a[href*="deck=moon"]')
  say("机位列表",cards.evaluate_all("els=>els.map(a=>[a.innerText,a.href])"))
  say('房间下载入口',page.locator('article.place-library a[download*="blend"]').count())
  cards.first.click(timeout=30000)
  page.wait_for_selector('button.er-tile',timeout=650000)
  say('主供殿',page.url)
  say('导航路径',page.locator('body').inner_text().split('场景背景 · ')[-1][:380])
  say('机位下载入口',page.locator('a[download*="blend"]').count())
  say('当前机位',page.locator('section.engine-review').inner_text()[:520])
  say('原图路径与标注',unquote(str(page.locator('img').evaluate_all("els=>els.map(a=>[a.alt,a.getAttribute('src')]).filter(a=>a[1]?.includes('island_pal98')||a[1]?.includes('environment_v4')).slice(0,14)"))))
  if instance=='shuiyue':
   page.locator('a[href*="space=shuiyue.palace&instance=shuiyue"]').filter(has_text='主供殿').last.click(timeout=60000)
   page.wait_for_selector('article.place-library a[href*="deck=moon"]')
  log.close()
 browser.close()