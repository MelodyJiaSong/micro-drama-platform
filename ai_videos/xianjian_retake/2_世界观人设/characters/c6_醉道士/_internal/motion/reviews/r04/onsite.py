from links import *
sys.path.insert(0,str(m))
from playcheck import browser,playback,sync_playwright
with sync_playwright() as api:
 chrome=browser(api)
 try:
  page=chrome.new_page(viewport=dict(width=1280,height=800))
  paths=[(s.name[:5]+'_'+q,s/f'ref/unity/v007/{q}.mp4') for s in S for q in ('color','white')]
  paths.append(('forest_extra',m/'replay/r04extra/forest/play.mp4'))
  for key,p in paths:
   name=r/(key+'.played.json')
   if name.is_file() and json.loads(name.read_text())['sha256']==sha(p):continue
   if not p.exists():
    print('waiting:',key);continue
   info=playback(page,p.resolve())
   name.write_text(json.dumps(info,indent=2),encoding='utf-8')
   print(key,info['duration'],info['ended'],info['dropped'],info['total'],info['seek'],flush=True)
 finally:chrome.close()
