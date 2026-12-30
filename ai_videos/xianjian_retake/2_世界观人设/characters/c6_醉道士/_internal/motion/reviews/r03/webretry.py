from playreview import root,M,C,cues,getV
import json,sys
sys.path.insert(0,str(M))
from playcheck import sync_playwright,browser,link,playback
with sync_playwright() as api:
    chrome=browser(api)
    page=chrome.new_page(viewport=dict(width=1280,height=800))
    page.route('http*://**',lambda route: route.continue_() if route.request.url.startswith('http://127.0.0.1:8766/') else route.abort())
    for i in cues:
        for v in ('color','white'):
            f=getV(i)/(v+'.mp4')
            resp=page.goto(link(f),wait_until='domcontentloaded',timeout=60000)
            print(i,v,resp.status,page.title(),page.locator('video').count(),flush=True)
            if resp.status>=400: continue
            try:page.locator('video').first.wait_for(state='attached',timeout=5000)
            except Exception:continue
            info=playback(page,f)
            info.pop('src',None)
            (root/(i+'_web_'+v+'.json')).write_text(json.dumps(info,indent=2),encoding='utf8')
            print(i,v,info['duration'],info['ended'],info['dropped'],info['total'],flush=True)
    chrome.close()
