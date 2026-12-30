from pathlib import Path
import sys,json,hashlib
x=Path(sys.argv[1]); dr=x.parents[2]; parent=x/'review'
a=parent/'clearwell02'; b=parent/'cutwell02'
def load(p):return json.loads(Path(p).read_bytes())
ca,cb=[load(x/f'kits/v2/{i}_clearwell.json') for i in ['shuiyue','shuiyue_cut']]
from playwright.sync_api import sync_playwright
import time,traceback
from urllib.parse import unquote
with sync_playwright() as w:
 for d,kit in [(a,ca),(b,cb)]:
  state=kit['instance']
  c=w.chromium.launch(channel='chrome',headless=True,downloads_path=str(d.resolve()),args=['--disable-background-networking','--disable-sync','--no-first-run'])
  p=c.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
  p.route('**/*',lambda r: r.continue_() if r.request.url.startswith(('http://127.0.0.1:8766/','data:','blob:')) else r.abort())
  p.set_default_timeout(240000)
  url="http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background"
  rec={}
  def log(k,x):
   rec[k]=x;(d/'local_media.json').write_text(json.dumps(rec,ensure_ascii=False,indent=1),encoding='utf-8');print(k,str(x)[:160],flush=True)
  from urllib.parse import urlencode
  p.goto(url,wait_until='domcontentloaded')
  for kind,ref in list(kit['details'].items())+[(name+'_'+label,item) for name,entry in kit['cameras'].items() for label,item in entry['comparisons'].items()]:
   try:
    full='http://127.0.0.1:8766/api/media?'+urlencode(dict(path=ref['path'],v=ref['sha256']))
    with p.expect_response(full,timeout=60000) as rs:
     dims=p.evaluate('async url=>{const e=new Image();e.src=url;await e.decode();return [e.naturalWidth,e.naturalHeight]}',full)
    res=rs.value
    log(kind,[res.status,dims,hashlib.sha256(res.body()).hexdigest()==ref['sha256'],full])
   except Exception as e:log(kind,['error',str(e)[:230]])
  c.close()
