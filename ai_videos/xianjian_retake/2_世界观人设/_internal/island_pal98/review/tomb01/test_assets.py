from nav_probe import *
from urllib.parse import urlencode
from hashlib import sha256
with sync_playwright()as p:
 browser,page=start(p)
 for inst,folder in [('tomb','tomb01'),('tomb_after','buried01')]:
  out=own.parent/folder
  doc=json.loads((kit/(inst+'_tomb.json')).read_bytes())
  result={}
  for name,ref in {**doc['cameras']['tomb']['comparisons'],**doc['details']}.items():
   url=base+'/api/media?'+urlencode({'path':ref['path'],'v':ref['sha256']})
   try:
    r=page.goto(url,timeout=100000,wait_until='domcontentloaded')
    sz=page.locator('img').first.evaluate('async e=>{await e.decode();return [e.naturalWidth,e.naturalHeight,e.width,e.height]}',timeout=50000)
    result[name]={'url':url,'status':r.status,'widthHeight':sz,'same':sha256(r.body()).hexdigest()==ref['sha256']}
   except Exception as e:result[name]={'url':url,'failed':str(e)[:230]}
   (out/'test_assets.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
   print(inst,name,result[name].get('same'),flush=True)
 browser.close()
