"""Exercise the embedded image links inside a sealed report via the management UI."""
from nav_qa import *
from pathlib import Path
import re
def check(tag):
    out=home/'web'/tag
    out.mkdir(parents=True,exist_ok=True)
    folder=home/'reviews/floor128'
    report=next(folder.glob('_internal/记录/6c034c9*/output.md'))
    source=next(q for q in folder.glob('*.md')if sha(q)==sha(report))
    cases=[source,report]
    sites=[]
    with sync_playwright() as app:
        b,v=chrome(app)
        try:
            for q in cases:
                go(v,route(q));at(v,q)
                v.locator('main .markdown-view').first.wait_for(state='attached')
                links=[q.parent/x for x in re.findall(r'\]\(([^)]+)\)',q.read_text('utf8'))if x.endswith(('.png','.jpg'))]
                assert len(links)==3
                assert v.locator('main .markdown-view .broken-link').count()==0
                for target in links:
                    go(v,route(target))
                    title=at(v,target)
                    row=v.locator('nav.sidebar [data-path="'+rel(target)+'"] .tree-label')
                    row.click()
                    v.wait_for_url(route(target))
                    at(v,target)
                    v.wait_for_function("()=>[...document.querySelectorAll('main img')].some(x=>x.naturalWidth>0)")
                    links_ok=v.locator('main img').evaluate_all("xs=>xs.map(x=>[x.naturalWidth,x.naturalHeight]).filter(x=>x[0])")
                    sites.append([rel(q),rel(target),sha(target),title,links_ok])
                    write(out,'归档图.json',sites)
                    print(title,links_ok,flush=True)
        except Exception:
            v.screenshot(path=str(out/'归档异常.png'))
            print(v.url[:120],v.locator('main').inner_text()[:105])
            raise
        finally:b.close()
    assert len(set(z[1]for z in sites))==6
if __name__=='__main__':check(sys.argv[1])
