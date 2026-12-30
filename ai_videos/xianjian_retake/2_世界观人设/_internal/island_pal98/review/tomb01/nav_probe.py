from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,os,json
from urllib.parse import unquote
own=Path(__file__).resolve().parent
os.environ['TMP']=os.environ['TEMP']=str(own)
base="http://127.0.0.1:8766"
library=base+"/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background"
kit=own.parent.parent/'kits'/'v2'
def start(p):
 browser=p.chromium.launch(headless=True,executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',args=['--disable-background-networking'],downloads_path=str(own))
 ctx=browser.new_context(viewport={'width':1550,'height':1100})
 ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base+'/')else route.abort())
 page=ctx.new_page()
 page.set_default_timeout(45000)
 return browser,page
def read(page,url):
 page.goto(url,wait_until='domcontentloaded',timeout=75000)
 page.get_by_text('灵月',exact=False).first.wait_for(state="attached",timeout=65000)
 page.wait_for_timeout(900)
def probe():
 with sync_playwright()as p:
  browser,page=start(p)
  for url in [library]+[json.loads((kit/(i+'_tomb.json')).read_bytes())['cameras']['tomb']['url']for i in ['tomb','tomb_after']]:
   try:read(page,url)
   except Exception as e:print(str(e)[:200])
   print(page.url,unquote(page.locator('body').inner_text())[-660:])
   print(page.locator('a, button, [role=treeitem]').evaluate_all("""els=>els.filter(e=>/墓|灵月|埋葬|掩埋/.test(e.innerText+e.title+(e.href??''))&&e.innerText.length<140).slice(-12).map(e=>e.outerHTML.slice(0,310))"""))
   print(page.locator('main img').evaluate_all("""els=>els.slice(0,3).map(e=>e.parentElement.outerHTML.slice(0,400))"""),flush=True)
  browser.close()
if __name__=='__main__':probe()
