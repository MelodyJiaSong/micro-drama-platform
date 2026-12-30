"""Click the reader summaries and their measured links in the normal public app."""
from nav_qa import *
import re
def exercise(tag):
    out=home/'web'/tag;out.mkdir(exist_ok=True,parents=True)
    shelf=role/'actions';root=role/'c1_李逍遥.md'
    archive=next((home/'reviews/floor128').glob('_internal/记录/9edad8d*/output.md'))
    viewer=[(root,'验收分项',shelf/'验收分项.md'),(root,'表演与反例',shelf/'表演与反例.md'),
            (shelf/'表演与反例.md','中剑接强撑的坐姿切点',next(shelf.glob('k2024*/版本记录.md')))]
    palm=shelf/'k2006_退走未成'
    viewer.append((palm/'版本记录.md','右手与腰封表面的实际间距',home/'reviews/floor128/k2006_toe14/右手与腰封.tsv'))
    original=home/'reviews/floor128/toe14.md'
    copy=original.parent/'_internal/记录'/sha(original)/'output.md'
    assert original.read_bytes()==copy.read_bytes()
    for source in (original,copy):
        viewer.append((source,'冻结原件',copy.parent/'k2006_toe14/冻结.md'))
    log=[]
    for report in (home/'reviews/floor128/toe10.md',archive):
        parts=re.findall(r'\[([^\[\]]+)\]\(([^)]+\.tsv)\)',report.read_text('utf8'))
        assert len(parts)==2,parts
        viewer.extend((report,a,archive.parent/file)for a,file in parts)
    worker=original.parent
    recent=worker/'contact10.md'
    recentCopy=worker/'_internal/记录'/sha(recent)/'output.md'
    for prior in ['fall07','end09']:
        raw=worker/(prior+'.md')
        stored=worker/'_internal/记录'/sha(raw)/'output.md'
        assert raw.read_bytes()==stored.read_bytes()
        for report in (recent,recentCopy):
            viewer.append((report,prior,raw))
        for caption,sub in re.findall(r'\[([^\[\]]+)\]\(([^)]+cinema-checked\.tsv)\)',raw.read_text('utf8')):
            dest=stored.parent/sub
            if sha(dest)!=sha(worker/sub):
                for report in (raw,stored):
                    viewer.append((report,caption,dest))
    with sync_playwright()as app:
        b,v=chrome(app)
        errors=[]
        v.on('response',lambda x:errors.append((x.status,x.url))if x.status>=400 else None)
        try:
            for q,title,target in viewer:
                go(v,route(q));at(v,q)
                md=v.locator('main .markdown-view').first
                md.wait_for(state='attached')
                v.wait_for_function("()=>document.querySelector('main .markdown-view')?.innerText.length>125")
                problems=md.locator('.broken-link').evaluate_all('xs=>xs.map(q=>q.outerHTML.slice(0,220))')
                assert not problems,problems[:3]
                hit=md.locator('a[href="'+href(target)+'"]').filter(has_text=title).first
                if not hit.count():hit=md.locator('a').filter(has_text=title).first
                hit.wait_for(timeout=25000)
                addr=hit.get_attribute('href')
                assert addr==href(target),(title,addr,href(target))
                hit.click()
                v.wait_for_url(route(target),timeout=35000)
                label=at(v,target)
                row=v.locator('nav.sidebar [data-path="'+rel(target)+'"] .tree-label')
                row.click()
                v.wait_for_url(route(target));at(v,target)
                v.wait_for_function("()=>document.querySelector('main')?.innerText.length>80")
                if target.suffix=='.md':
                    v.locator('main .markdown-view').first.wait_for(state='attached')
                    assert v.locator('main .markdown-view .broken-link').count()==0
                else:
                    v.wait_for_function("h=>document.querySelector('main pre.text-view')?.innerText.includes(h)",arg=sha(target),timeout=50000)
                v.reload(wait_until='domcontentloaded')
                at(v,target)
                v.wait_for_function("()=>document.querySelector('main')?.innerText.length>80")
                if target.suffix=='.tsv':
                    v.wait_for_function("h=>document.querySelector('main pre.text-view')?.innerText.includes(h)",arg=sha(target),timeout=50000)
                    text=v.locator('main pre.text-view').inner_text().replace('\r','').strip()
                    assert text.endswith(target.read_text('utf8').replace('\r','').strip()),text[-210:]
                assert not errors,errors[:2]
                proof=dict(source=rel(q),title=title,path=rel(target),hash=sha(target),label=label,address=addr,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
                log.append(proof);write(out,'入口与复核.json',log)
                if target.name in ('表演与反例.md','验收分项.md'):v.screenshot(path=str(out/(target.stem+'.png')))
                print(title,label,flush=True)
        except Exception:
            v.screenshot(path=str(out/'停止处.png'))
            print(v.url[:180],v.locator('main').inner_text()[:170],flush=True);raise
        finally:b.close()
if __name__=='__main__':exercise(sys.argv[1])
