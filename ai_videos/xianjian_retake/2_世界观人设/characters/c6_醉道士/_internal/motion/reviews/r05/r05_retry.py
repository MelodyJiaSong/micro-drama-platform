from pathlib import Path
import os,sys,json,time,hashlib,traceback,datetime
os.environ['OPENBLAS_NUM_THREADS']='1'
r=Path(__file__).resolve().parent
m=r.parents[1];c=m.parents[1]
sys.path.insert(0,str(m))
from playcheck import playback,browser,sync_playwright
with sync_playwright() as api:
 chrome=browser(api)
 try:
  page=chrome.new_page(viewport=dict(width=900,height=524))
  for i in (5,6,7):
   d=next((c/'skills').glob('k600%d_*'%i))/'ref/unity/v007'
   for stem in ('color','white'):
    p=d/(stem+'.mp4')
    name=r/('r05_retry_'+str(i)+'_'+stem+'.json')
    if name.exists():continue
    info=playback(page,p)
    name.write_text(json.dumps(info,indent=2),encoding='utf-8')
    print(i,stem,info['time'],info['total'],info['dropped'],info['seek'],flush=True)
 finally:chrome.close()
