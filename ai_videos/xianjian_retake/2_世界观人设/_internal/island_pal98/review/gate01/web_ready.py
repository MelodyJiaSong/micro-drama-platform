import datetime,sys,json,re,hashlib,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
url='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=stonegate&instance=shuiyue'
def grab(p,u,key):
    res=p.goto(u,wait_until='domcontentloaded',timeout=90000)
    print('HTTP',res.status,p.url,flush=True)
    try:
        p.wait_for_function("() => /水月宫|水月宮|载入失败|加载失败/.test(document.body.innerText) && !document.body.innerText.includes('正在加载本剧资产')",timeout=145000)
        p.wait_for_load_state('networkidle',timeout=15000)
    except Exception:pass
    body=p.locator('body').inner_text().split('词语有来处')[-1]
    body=body.split('关联镜头')[0]
    links=p.locator('a[href]').evaluate_all('els=>els.map(e=>({t:e.innerText,href:e.href})).filter(v=>/下载|实例主页|所属实例|工程|文件|\.blend|\.json|实例总览|水月宫|实例详情/.test(v.t+" "+v.href))')
    images=p.locator('img').evaluate_all('els=>els.map(e=>({alt:e.alt,src:e.src,w:e.naturalWidth,h:e.naturalHeight})).filter(v=>/stonegate/.test(v.src))')
    data={'at':datetime.datetime.now().astimezone().isoformat(),'url':p.url,'http':res.status,'text':body[:1800],'links':links[:27],'images':images[:15]}
    print(body[:580],links[:5],flush=True)
    (d/(key+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
    p.screenshot(path=str(d/(key+'.png')),animations='disabled')
    return links
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True,executable_path='C:/Users/light/AppData/Local/ms-playwright/chromium_headless_shell-1260/chrome-headless-shell-win64/chrome-headless-shell.exe')
    c=b.new_context(viewport={'width':1440,'height':920})
    c.route('**/*',lambda route:route.continue_() if route.request.url.startswith('http://127.0.0.1:8766/') and route.request.method in ('GET','HEAD') and route.request.resource_type!='media' else route.abort())
    p=c.new_page()
    p.on('response',lambda r: print('local',r.status,r.url[:160],flush=True) if 'api/' in r.url and 'drama' in r.url else None)
    links=grab(p,url,'live_ready')
    candidate=[v for v in links if ('实例主页' in v['t'] or '所属实例' in v['t'] or '工程' in v['t']) and 'drama?' in v['href'] and 'shuiyue' in v['href']]
    if candidate and candidate[0]['href']!=url:
        links=grab(p,candidate[0]['href'],'live_instance')
    b.close()
