from scout import *
import time
from playwright.sync_api import sync_playwright
url='http://localhost:8766';start=time.monotonic()
with sync_playwright()as pw:
 b=pw.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':1334,'height':898});p.set_default_timeout(55000);errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)[:88]))
 p.on('requestfinished',lambda v:print('slow',v.url[:77],round(v.timing['responseEnd']/1000,1),flush=True)if v.timing['responseEnd']>4300 else None)
 for i in [47,48,49,50,51]:
  t=time.monotonic();id='TC-%04d'%i
  q=rd(R/'specs/development/ai_video_management/_internal/eval_suite/presentation.json')[id]
  p.goto(url+'/evals/dataset/'+id+'?v=5',wait_until='domcontentloaded')
  p.wait_for_function("text=>document.body.innerText.includes(text)",arg=q['expected'])
  print(id,round(time.monotonic()-t,1),p.url,flush=True)
 for g,c in [('islefoes','leafspirit'),('islefoes','leafimp'),('cast','c40')]:
  t=time.monotonic()
  p.goto(url+'/drama?drama=ai_videos%2Fxianjian_retake&deck='+g+'&id='+c,wait_until='domcontentloaded')
  p.wait_for_function('()=>document.body.innerText.includes("如何出手、如何防守")')
  print(c,round(time.monotonic()-t,1),p.url,flush=True)
  p.screenshot(path=str(I/('action_'+c+'.jpg')),type='jpeg')
  first=p.get_by_text('从此处回看实机',exact=True).first
  if first.count()>0:
   first.click();p.wait_for_function("()=>document.querySelector('video')?.readyState>=2");print('replay',p.url,p.locator('video').evaluate_all('v=>v.map(i=>[i.currentTime,i.readyState,decodeURIComponent(i.src).split("/").slice(-2)])'),flush=True)
 print('errors',errors[:4]);b.close()
