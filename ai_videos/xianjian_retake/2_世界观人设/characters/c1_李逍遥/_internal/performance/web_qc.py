"""Read-only integration tests of the real local management app in an isolated browser context."""
import sys, datetime, re, urllib.parse, json, os, zipfile, io, hashlib
from pathlib import Path
from build_input import home,repo,sha
from playwright.sync_api import sync_playwright,expect
character=home.parents[1];root=character/'skills'
base='http://127.0.0.1:8766'
url=base+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=characters'
def urlpath(p):return urllib.parse.quote(p.relative_to(repo).as_posix())
def card(n):return next(root.glob(f'k{n}_*'))
def doc(p):return base+'/file/'+urlpath(p)
def media(p):return base+'/api/media?path='+urlpath(p)
def native(n):p=card(n);return doc(p/(p.name+'.md'))
def write(out,name,data):
    (out/name).write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
def session(api):
    return api.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--no-first-run','--disable-extensions','--disable-default-apps','--disable-background-networking','--mute-audio'],timeout=130000)
def go(page,target):
    reply=page.goto(target,wait_until='domcontentloaded',timeout=280000)
    assert reply and reply.ok,(target,str(reply))
    return reply.status
def overview(page,out,name):
    result=page.locator('body').inner_text(timeout=90000)
    (out/(name+'.txt')).write_text(result,'utf8')
    print(name,len(result),result[:310],result[-305:],flush=True)
    entries=page.locator('a,button,[role=treeitem]').evaluate_all("""all=>all.filter(el=>/李逍遥|御剑术|万剑诀|剑神|技能|参考版|完整版|Unity|实录|电影级|Seedance/.test(el.innerText||el.title)).map(el=>[el.tagName,el.title,el.innerText?.slice(0,100),el.href||""])""")
    write(out,name+'-links.json',entries)
    print('links',len(entries),entries[:3],flush=True)
    page.screenshot(path=str(out/(name+'.png')),timeout=90000)
def inspect(page,out):
    print('library',go(page,url),flush=True)
    try:page.get_by_text(re.compile('李逍遥')).first.wait_for(state='visible',timeout=50000)
    except Exception as exc:print('李逍遥',str(exc)[:182])
    overview(page,out,'library')
    print('card',go(page,native(1001)),flush=True)
    try:page.get_by_text(re.compile('当前交付口径')).first.wait_for(state='visible',timeout=40000)
    except Exception as exc:print('当前交付口径',str(exc)[:180])
    overview(page,out,'card')
    p=next((card(1001)/'Unity/v07').glob('*Composite.mp4'))
    print('video',go(page,doc(p)),flush=True)
    try:page.locator('video').first.wait_for(timeout=30000)
    except Exception as exc:print('video element absent',str(exc)[:112])
    print('video elements',page.locator('video').count(),flush=True)
    overview(page,out,'video')
    print('ZIP',flush=True)
    for f in (card(1001)/'Unity/v07').glob('*.zip'):
        for target in [media(f),doc(f)]:
            resp=page.request.get(target,timeout=70000);print(resp.status,resp.headers.get('content-type'),len(resp.body()),hashlib.sha256(resp.body()).hexdigest()==sha(f))
if __name__=='__main__':
    out=home/'web'/sys.argv[1];out.mkdir(parents=True,exist_ok=False)
    with sync_playwright() as api:
        driver=session(api)
        try:
            page=driver.new_page(viewport={'width':1420,'height':930},locale='zh-CN')
            page.set_default_timeout(70000)
            page.on('pageerror',lambda e:print('PageError',str(e)[:116]))
            inspect(page,out)
        finally:driver.close()
