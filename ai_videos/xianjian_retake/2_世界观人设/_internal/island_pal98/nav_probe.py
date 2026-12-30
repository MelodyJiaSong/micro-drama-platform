"""从根页或直接打开的受管页面，提取真实的选中项、逐级标题和 URL。仅用于本组。"""
from pathlib import Path
import sys,json,time,hashlib
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse,parse_qsl,urlencode,quote
root=Path(__file__).resolve().parent
drama='ai_videos/xianjian_retake'
base='http://127.0.0.1:8766'
ui=Path("projects/ai_video_management/apps/ui")
def query(deck,**etc):
    return base+'/drama?'+urlencode(dict(drama=drama,deck=deck,**etc))
def same(a,b):
    p,q=map(urlparse,(a,b))
    return (p.netloc,p.path,sorted(parse_qsl(p.query)),p.fragment)==(q.netloc,q.path,sorted(parse_qsl(q.query)),q.fragment)
def dump(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n','utf8')
def selected(page):
    return page.evaluate("""() => {
      const nav=document.querySelector('nav.sidebar')
      const results=[],stack=[]
      if(!nav)return [];
      for(const el of nav.querySelectorAll('[role=treeitem]')){
        const level=+el.getAttribute('aria-level');
        stack.length=level-1;
        const name=el.querySelector('.tree-name,.tree-label')?.innerText?.trim() || el.innerText.replace(/^[▸▾▶▼▹▿⇲✧·•\\s]+/u,'').trim();
        stack.push([el.dataset.path,name,el.getAttribute('aria-expanded')])
        if(el.getAttribute("aria-selected")==='true') results.push(stack.slice())
      }
      return results
    }""")
def inspect(rt,folder):
    browser=rt.chromium.launch(channel='chrome',headless=True)
    p=browser.new_page(viewport={'width':1500,'height':942})
    p.set_default_timeout(165000)
    for k,url in [
        ('cam',query('moon',id='palace',instance='shuiyue')),
        ('instance',query('library',kind='background',space='shuiyue',instance='shuiyue')),
        ('template',base+'/file/'+quote(drama+'/2_世界观人设/环境资产并行制作_场景清单与会话模板.md',safe='')),
        ('root',base)]:
        out=folder/(k+'.json')
        try:
            r=p.goto(url,wait_until='domcontentloaded',timeout=200000)
            p.locator('nav.sidebar').wait_for()
            p.locator('main :is(h1,h2,img,article)').first.wait_for(timeout=140000)
            if k=='cam':p.locator('nav.sidebar [data-path$="/camera/palace"]').first.wait_for(state='attached')
            if k=='template':p.locator('nav.sidebar [data-path$="场景清单与会话模板.md"]').first.wait_for(state='attached')
            if k!='root':p.locator('nav.sidebar [aria-selected=true]').first.wait_for(state='attached')
            main=p.locator('main').inner_text()[:300]
            rows=selected(p)
            dump(out,dict(url=p.url,code=r.status,sidebar=p.locator('nav.sidebar').count(),selected=rows,main=main,tree=p.locator('nav.sidebar').inner_text()[:5000]))
            print(k,p.url,[[(t[0].split('/')[-1],t[1])for t in a]for a in rows],main[:97],flush=True)
        except Exception as e:
            dump(out,dict(url=p.url,error=str(e)[:410],body=p.locator('body').inner_text()[:4300],selected=selected(p)))
            print('ERR',k,str(e)[:210],flush=True)
    browser.close()
if __name__=='__main__':
    directory=root/'reconciliation'/'navigation'/sys.argv[1]
    directory.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as rt:inspect(rt,directory)
