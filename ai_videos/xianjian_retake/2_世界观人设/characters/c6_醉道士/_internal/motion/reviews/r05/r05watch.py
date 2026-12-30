from pathlib import Path
import os,sys,json,time,hashlib,traceback
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OPENCV_FFMPEG_THREADS']='1'
r=Path(__file__).resolve().parent
m=r.parents[1]
c=m.parents[1]
sys.path.insert(0,str(m))
from playcheck import playback,browser,sync_playwright
with sync_playwright() as api:
 chrome=browser(api)
 try:
  page=chrome.new_page(viewport=dict(width=1280,height=800))
  for i in (5,6,7):
   d=next((c/'skills').glob('k600%d_*'%i))/'ref/unity/v007'
   for stem in ('color','white'):
    p=d/(stem+'.mp4')
    name=r/('r05_'+str(i)+'_'+stem+'.json')
    if name.exists(): continue
    try:
     info=playback(page,p)
     name.write_text(json.dumps(info,indent=2),encoding='utf-8')
     print(i,stem,info['time'],info['total'],info['dropped'],info['seek'],flush=True)
    except Exception:
     with (r/'r05play_errors.txt').open('a',encoding='utf-8') as log:traceback.print_exc(file=log)
     print('failure',p.name,flush=True)
 finally:chrome.close()
