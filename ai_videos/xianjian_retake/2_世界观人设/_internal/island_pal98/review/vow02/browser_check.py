import json,hashlib,re,time,sys
from pathlib import Path
from urllib.parse import parse_qs,urlparse
rv=Path(__file__).resolve().parent.parent
x=rv.parent
kits={'vow02':'shuiyue_vow','wedding02':'shuiyue_wedding_vow','pill03':'shuiyue_pill'}
read=lambda k:json.loads((x/'kits/v2'/(kits[k]+'.json')).read_bytes())
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
from playwright.sync_api import sync_playwright
host='http://127.0.0.1:8766'
library=host+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe",headless=True,args=['--disable-background-networking','--disable-gpu'])
 page=b.new_page(viewport={'width':1500,'height':950},accept_downloads=True)
 page.route("**/*",lambda r: r.continue_() if r.request.url.startswith(host+'/') else r.abort())
 page.on('pageerror',lambda msg:print('pageerror',str(msg)[:130],flush=True))
 page.on('response',lambda res:print('error',res.status,res.url[:130],flush=True) if res.status>=400 else None)

 page.set_default_timeout(120000)
 def go(url):
  response=page.goto(url,wait_until="domcontentloaded")
  print(response.status,url,flush=True)
  return response.status
 def save():
  (rv/k/'ui.json').write_text(json.dumps(ui,ensure_ascii=False,indent=1),'utf8')
 def visible(selector):
  box=page.locator(selector).first
  box.wait_for(state='visible')
  return box
 def grid(target):
  visible(".place-grid a[href*='"+target+"']").click()
  visible('.place-library')
 def zoom(img,key,expected):
  img.scroll_into_view_if_needed(timeout=15000)
  img.click(timeout=15000)
  lg=page.locator('dialog[open] img').first
  lg.wait_for(state='visible',timeout=15000)
  info=lg.evaluate('''async el=>{await el.decode();return {src:el.currentSrc,width:el.naturalWidth,height:el.naturalHeight,shown:el.clientWidth}}''')
  actual=parse_qs(urlparse(info['src']).query)
  log=dict(name=key,**info,match=(actual.get("v")==[expected["sha256"]] and actual.get("path")==[expected["path"]]))
  print(key,info['width'],info['height'],log['match'],flush=True)
  page.keyboard.press('Escape')
  page.locator('dialog[open]').first.wait_for(state="hidden",timeout=5000)
  return log
 root={}
 try:
  root['home']=go(library)
  root['heading']=visible('.place-library h1').inner_text()
  grid('space=isles')
  root['isles']=visible('.place-library h1').inner_text()
  grid('space=shuiyue')
  root['site']=visible('.place-library h1').inner_text()
  root['choices']=page.locator('.place-grid strong').all_text_contents()
  print(root,flush=True)
 except Exception as e:root['error']=str(e)[:300];print(root,flush=True)
 for k in sys.argv[1:] or kits:
  m=read(k);inst=m['instance'];site=library+'&space=shuiyue';state=site+'&instance='+inst
  ui=dict(root=root,instance=inst,space=m['space'],cards={},downloads={})
  save()
  try:
   if page.url!=site:go(site)
   page.locator('.place-grid a[href$="instance='+inst+'"]').first.click()
   header=visible('.place-instance header')
   ui['instanceTitle']=header.inner_text()
   ui['instanceURL']=page.url
   for kind,ext in [('project','.blend'),('layout','.json')]:
    link=header.locator('a[download$="'+ext+'"]')
    with page.expect_download(timeout=120000) as ev:link.click()
    dl=ev.value
    location=dl.path()
    value=sha(location)
    ui['downloads'][kind]=dict(url=dl.url,file=dl.suggested_filename,bytes=Path(location).stat().st_size,digest=value,match=value==m[kind]['sha256'])
    print(k,kind,ui['downloads'][kind]['match'],flush=True)
    save()
  except Exception as e:ui['projectError']=str(e)[:350];print(k,ui['projectError'],flush=True);save()
  try:
   for target in ['space=inner&','space=inner.level1&','space='+m['space']+'&']:
    opt=page.locator('.place-grid a[href*="'+target+'"]')
    if opt.count():
     opt.first.click()
     ui.setdefault('links',[]).append(page.url)
    elif target.endswith(m['space']+'&'):go(library+'&space='+m['space']+'&instance='+inst)
   room=visible('.place-library h1')
   ui['room']=room.inner_text()
   ui['roomInfo']=page.locator('.place-library').inner_text()[:1050]
   ui['roomDownloads']=page.locator('.place-library a[download]').count()
   save()
  except Exception as e:ui['roomError']=str(e)[:300];save()
  for cam,data in m['cameras'].items():
   card=ui['cards'][cam]={'preview':[],'other':[]}
   try:
    flag=page.locator('.place-grid a[href*="id='+cam+'&"]')
    if flag.count():flag.first.click()
    else:card['http']=go(data['url'])
    box=visible('.engine-review')
    card['url']=page.url
    card['text']=box.inner_text()[:1250]
    card['downloads']=box.locator('a[download]').count()
    card['nav']=page.locator('body').inner_text().split("场景背景 · ")[-1].split("灵月墓")[0][:470]
    card['imageNames']=box.locator('img').evaluate_all("els=>els.map(e=>[e.alt,e.src.split('v=').pop()])")
    print(k,cam,card['text'][:220],card['imageNames'][:8],flush=True);save()
    for label,ref in data['views'].items():
     img=box.locator('button img[src*="'+ref['sha256']+'"]').first
     try:
      if img.count()==0:raise ValueError('未见目标图片')
      card['preview'].append(zoom(img,label,ref))
     except Exception as e:card['preview'].append(dict(name=label,error=str(e)[:180]));page.keyboard.press('Escape')
     save()
    for label,ref in {**data['comparisons'],**m['details']}.items():
     img=box.locator('button img[src*="'+ref['sha256']+'"]').first
     if img.count():
      try:card['other'].append(zoom(img,label,ref))
      except Exception as e:card['other'].append(dict(name=label,error=str(e)[:180]));page.keyboard.press('Escape')
    save()
    link=box.locator('a.er-instance').first
    if link.count():
     link.click()
     card['back']=visible('.place-instance header').inner_text()[:130];save()
   except Exception as e:card['error']=str(e)[:300];print(k,cam,card['error'],flush=True);save()
 b.close()
