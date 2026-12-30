from playwright.sync_api import sync_playwright
import json
from pathlib import Path
from urllib.parse import urlencode
d=Path(__file__).resolve().parent/'angles'
p='repo:.agents/skills/ai-videos-pipeline/modules/edit-ai-footage.md'
base='http://127.0.0.1:8766/workflow/'
data=[]
with sync_playwright()as w:
 br=w.chromium.launch(channel='chrome',headless=True)
 t=br.new_page(viewport={'width':1420,'height':960})
 for url,what in [(base+'source?'+urlencode({'source_id':p}),'可以靠剪辑解决'),(base+'settings/coverage','当前全局目录覆盖')]:
  try:
   t.goto(url,wait_until='domcontentloaded')
   t.get_by_text(what,exact=False).first.wait_for(state='attached',timeout=35000)
   st=t.locator('body').inner_text();print(st[st.find('当前全局目录覆盖'):][:140],flush=True)
   print(t.url,st[-176:],flush=True)
   data.append(dict(url=t.url,text=what in st,heading='剪辑修复还是补拍'in st,first='质量第一'in st))
  except Exception as e:print('CHECK',str(e)[:133],t.locator('body').inner_text()[-145:])
  t.screenshot(path=str(d/('workflow'+str(len(data))+'.jpg')),type='jpeg')
 (d/'workflow.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
 br.close()
