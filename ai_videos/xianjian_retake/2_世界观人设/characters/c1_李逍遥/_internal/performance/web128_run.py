"""Inspect the actual local character library and make a bounded record of UI navigation."""
from web_qc import *
unit='李逍遥'
library=base+'/asset-library?drama=xianjian_retake&category='+urllib.parse.quote('角色')
def record(p,out,name):
    out.mkdir(exist_ok=True,parents=True)
    txt=p.locator('body').inner_text(timeout=130000)
    controls=p.locator('a,button,[role="treeitem"],[role="option"],[role="tab"]').evaluate_all("""a=>a.filter(x=>x.getBoundingClientRect().height>0).map((x,i)=>[i,x.nodeName,(x.innerText||'').slice(0,150),x.title,x.href,x.getAttribute('aria-label'),x.className])""")
    write(out,name+'.ui.json',dict(title=p.title(),url=p.url,body=txt,controls=controls))
    print(name,p.url[:126],len(txt),txt[:198],len(controls),'candidate',[(k[0],k[2][:36],k[-1][:47])for k in controls if any(t in str(k)for t in ('李逍遥','X48B','技能','动作','定妆'))][:9],flush=True)
    p.screenshot(path=str(out/(name+'.png')),timeout=132000)
def native128(p,out):
    go(p,library)
    try:p.get_by_text('李逍遥',exact=False).first.wait_for(state='visible',timeout=155000)
    except Exception as e:print(str(e)[:142])
    record(p,out,'库页')
    ls=p.locator('button,a,[role="treeitem"]').filter(has_text='李逍遥')
    seen=[k for k in range(ls.count()) if ls.nth(k).is_visible()]
    if seen:
        which=ls.nth(min(seen,key=lambda k:len(ls.nth(k).inner_text())))
        print(which.inner_text()[:96],flush=True)
        which.click(timeout=35000)
        try:p.get_by_text('X48B-01',exact=False).first.wait_for(state='visible',timeout=32000)
        except Exception as e:print(str(e)[:105])
        record(p,out,'选人')
    go(p,doc(character/'c1_李逍遥.md'))
    p.get_by_text('人物动作与实机对照',exact=False).first.wait_for(timeout=90000)
    record(p,out,'人物文档')
if __name__=='__main__':
    out=home/'web'/sys.argv[1]
    out.mkdir(exist_ok=False,parents=True)
    with sync_playwright()as app:
        browser=session(app)
        try:
            page=browser.new_page(viewport=dict(width=1520,height=970),locale='zh-CN')
            page.set_default_timeout(145000)
            native128(page,out)
        finally:browser.close()
