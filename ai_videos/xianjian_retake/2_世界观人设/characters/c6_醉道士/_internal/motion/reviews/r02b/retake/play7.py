from materials import *
sys.path.insert(0,str(m))
from playcheck import playback,browser,sync_playwright
with sync_playwright() as api:
 chrome=browser(api)
 try:
  page=chrome.new_page(viewport=dict(width=1280,height=800))
  for k in ['a622','a624']:
   for variant in ['color','white']:
    p=c/'actions'/k/'ref'/'unity'/'v007'/(variant+'.mp4')
    for n in range(3):
     try:
      rec=playback(page,p)
      (rt/(k+'_'+variant+'.played.json')).write_text(json.dumps(rec,indent=2),encoding='utf-8')
      print(k,variant,rec['total'],rec['dropped'],rec['wall'],rec['ended'],flush=True)
      break
     except Exception as e:
      print(k,variant,n,str(e)[:130],flush=True)
 finally:chrome.close()
