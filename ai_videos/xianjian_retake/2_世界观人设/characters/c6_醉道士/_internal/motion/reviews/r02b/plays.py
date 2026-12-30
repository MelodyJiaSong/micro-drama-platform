import sys, json, datetime
from pathlib import Path
r=Path(__file__).resolve().parent
m=r.parents[1]; c=m.parents[1]
sys.path.insert(0,str(m))
from playcheck import browser, playback,sync_playwright,sha
cues='a611 a615 a616 a619 a621 a622 a624'.split()
paths=[c/'actions'/k/'ref'/'unity'/'v006'/(variant+'.mp4') for k in cues for variant in ['color','white']]
paths=[m/'replay'/'baseline'/k/'play.mp4' for k in ['ask','parting']]+paths+[m/'replay'/'baseline'/k/'play.mp4' for k in ['beg','canal','hall','gift','forest']]
with sync_playwright() as api:
 chrome=browser(api)
 try:
  page=chrome.new_page(viewport=dict(width=1280,height=800))
  for p in paths:
   key=p.parent.name if p.name=='play.mp4' else p.parents[3].name+'_'+p.stem
   dest=r/(key+'.played.json')
   if dest.exists() and json.loads(dest.read_text())['sha256']==sha(p): continue
   try:
    info=playback(page,p)
    dest.write_text(json.dumps(info,indent=2),encoding='utf-8')
    print(key,info['duration'],info['ended'],info['dropped'],info['total'],info['seek'],flush=True)
   except Exception as e:
    print(key,type(e).__name__,str(e)[:280],flush=True)
    if not page or page.is_closed():break
 finally:chrome.close()
