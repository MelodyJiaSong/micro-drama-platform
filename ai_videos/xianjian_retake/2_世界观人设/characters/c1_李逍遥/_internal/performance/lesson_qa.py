"""Public-site test of all first-use rows and the permanent c1 targets."""
from nav_qa import *
from classproof import RUNS,card as unit

def exercise(tag,ids):
    folder=home/'web'/tag
    folder.mkdir(exist_ok=True,parents=True)
    skills=role/'skills'
    table=skills/'初学实测.md'
    time=skills/'习得时间线.md'
    result=[];errors=[]
    def report(tab,path):
        label=at(tab,path)
        m=tab.locator('main .markdown-view').first
        m.wait_for(state='attached')
        tab.wait_for_function("()=>document.querySelector('main .markdown-view')?.innerText.length>155")
        broken=m.locator('.broken-link').evaluate_all('xs=>xs.map(q=>q.outerHTML.slice(0,160))')
        assert not broken, (path,broken[:3])
        return label,m
    def jump(tab,into):
        target=tab.locator('main .markdown-view a[href="'+href(into)+'"]').first
        target.wait_for(state='visible',timeout=35000)
        target.click()
        tab.wait_for_url(route(into))
        return report(tab,into)
    with sync_playwright()as driver:
        b,v=chrome(driver)
        v.set_viewport_size({'width':1280,'height':878})
        v.on('response',lambda r:errors.append([r.status,r.url[:340]]) if r.status>=400 else None)
        v.on('pageerror',lambda err:errors.append(['page',str(err)[:400]]))
        try:
            go(v,route(time));report(v,time)
            title,m=jump(v,table)
            assert m.locator('tbody tr').count()==17,(title,m.inner_text()[:400])
            v.screenshot(path=str(folder/'实测总览.png'))
            for n,source,check in RUNS:
                if ids and n not in ids:continue
                page=unit(n)/'ref/初学实测.md'
                title,md=jump(v,page)
                assert source in md.inner_text() and check in md.inner_text()
                v.wait_for_function("""()=>{const images=[...document.querySelectorAll('main .markdown-view img')];return images.length>=3 && images.every(q=>q.complete&&q.naturalWidth>0)}""",timeout=75000)
                shots=md.locator('img').evaluate_all("xs=>xs.map(q=>[q.naturalWidth,q.naturalHeight,q.getBoundingClientRect().width,q.getBoundingClientRect().height])")
                assert len(shots)==3 and all(x[0:2]==[320,200] and x[2]>100 for x in shots),shots
                if n in (1004,1005,1011,1017):v.screenshot(path=str(folder/(source+'.png')))
                head=md.locator('h1').inner_text()
                sidebar=v.locator('nav.sidebar [data-path="'+rel(page)+'"] .tree-label')
                sidebar.click()
                v.wait_for_url(route(page))
                v.reload(wait_until='domcontentloaded')
                again,md=report(v,page)
                assert again==title and md.locator('h1').inner_text()==head
                selected=v.locator('nav.sidebar .tree-active').evaluate("el=>el.dataset.path")
                assert selected==rel(page)
                links=md.locator('a[href^="/file/"]').evaluate_all("xs=>xs.map(e=>decodeURIComponent(e.getAttribute('href').slice(6)))")
                assert all((repo/x).is_file() and '_transient' not in x and x.startswith(rel(role)+'/') for x in links)
                assert len(links)>=20
                result.append(dict(skill=n,headline=head,label=title,path=selected,images=shots,links=len(links),reload=True))
                write(folder,'初学实测.json',dict(rows=result,errors=errors))
                print(n,len(links),shots[0][:3],flush=True)
                jump(v,table)
            assert not errors,errors[:2]
        except Exception:
            traceback.print_exc()
            v.screenshot(path=str(folder/'复核.png'))
            print('failed',v.url,errors[:2])
            return False
        finally:b.close()
    return True
if __name__=='__main__':
    raise SystemExit(0 if exercise(sys.argv[1],set(map(int,sys.argv[2:])))else 2)
