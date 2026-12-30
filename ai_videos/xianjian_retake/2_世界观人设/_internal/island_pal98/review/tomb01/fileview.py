from nav_probe import *
from urllib.parse import quote
with sync_playwright() as p:
 browser,page=start(p)
 for inst,folder in [('tomb','tomb01'),('tomb_after','buried01')]:
  out=own.parent/folder
  doc=json.loads((kit/(inst+'_tomb.json')).read_bytes())
  result={}
  for name,ref in {**doc['details'],**doc['cameras']['tomb']['comparisons']}.items():
   url=base+'/file/'+quote(ref['path'])
   try:
    page.goto(url,timeout=90000,wait_until='domcontentloaded')
    img=page.locator('img[src*="'+Path(ref['path']).name+'"]').first
    img.wait_for(state='visible',timeout=30000)
    vals=img.evaluate("""async e=>{await e.decode();const a=await fetch(e.src); const hash=await crypto.subtle.digest('SHA-256',await a.arrayBuffer());return [a.status,e.naturalWidth,e.naturalHeight,e.width,e.height,e.src,[...new Uint8Array(hash)].map(n=>n.toString(16).padStart(2,'0')).join('')]}""",timeout=60000)
    result[name]={'url':url,'view':vals,'same':vals[-1]==ref['sha256']}
   except Exception as e:result[name]={'url':url,'failed':str(e)[:230],'body':page.locator('body').inner_text()[-190:]}
   (out/'fileview.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
   print(inst,name,result[name].get('same'),flush=True)
   if len(result)==2 and not any(r.get('same')for r in result.values()):break
 browser.close()
