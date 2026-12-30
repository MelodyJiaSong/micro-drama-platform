"""Check saved project URLs against actual sidebar selections. Local playback/read only."""
from nav_qa import *
from urllib.parse import urlparse,parse_qs,unquote
def targets():
    return json.loads((home/'_cache/站内地址.json').read_text('utf8'))
def location(url):
    p=urlparse(url)
    assert p.scheme=='http'and p.netloc=='127.0.0.1:8766'
    return p.path,parse_qs(p.query)
def status(tab):
    return tab.locator('nav.sidebar .tree-active').evaluate_all("""xs=>xs.map(e=>({path:e.dataset.path,label:e.innerText,life:e.dataset.pageLifetime}))""")
def check(tab,url,tag):
    go(tab,url);header(tab)
    tab.wait_for_function("""()=>[...document.querySelectorAll("nav.sidebar .tree-active")].some(e=>/\\/stages\\/|\\/continuity\\/|\\/ep01\\/|_transient/.test(e.dataset.path))""",timeout=570000)
    first=status(tab)
    assert len(first)==1 and first[0]['life'] in ('permanent','transient'),first
    item=tab.locator('nav.sidebar [data-path="'+first[0]['path']+'"]')
    assert item.count()==1
    item.locator('.tree-label').click()
    tab.wait_for_function("""p=>[...document.querySelectorAll("nav.sidebar .tree-active")].some(e=>e.dataset.path===p)""",arg=first[0]['path'])
    assert status(tab)[0]['path']==first[0]['path']
    print(tag,first[0],tab.url[:153],flush=True)
    return dict(url=url,destination=tab.url,selection=first[0])
def inspect(name):
    out=home/'web'/name;out.mkdir(exist_ok=True,parents=True)
    source=targets()
    scenes={location(t)[1]['scene'][0]:t for t in source if location(t)[1].get('deck')==['game']}
    primary=[] if 'game' in sys.argv[2:]else[t for t in source if t not in scenes.values()]
    using={};issues={}
    with sync_playwright() as api:
        b,tab=chrome(api)
        try:
            for j,target in enumerate([next(iter(scenes.values()))]+primary):
                try:
                    using[target]=check(tab,target,j)
                    if j==0:
                        first=using[target]['selection']['path']
                        view=first.split('/game/')[0]+'/game/'
                        links=tab.locator('nav.sidebar [data-path^="'+view+'"]').evaluate_all("xs=>xs.map(e=>({path:e.dataset.path,label:e.innerText,life:e.dataset.pageLifetime}))")
                        for k,t in scenes.items():
                            rows=[x for x in links if x['path']==view+k and x['life']=='permanent']
                            if len(rows)!=1:issues[t]='scene rows '+str(len(rows))
                            else:using[t]=dict(url=t,selection=rows[0])
                        print(first,'关联研究入口',len(scenes),'通过',len(using),'异常',len(issues),links[:1],flush=True)
                except Exception as e:
                    print(type(e).__name__,str(e)[:135],target,tab.url,status(tab)[:2],flush=True)
                    issues[target]=str(e)[:200]+' '+str(status(tab)[:2])
                    tab.screenshot(path=str(out/f'入口{j}.png'))
                write(out,'站内入口.json',dict(verified=using,issues=issues))
        finally:b.close()
    print('来源',len(source),'定位',len(using),'异常',len(issues),flush=True)
    assert (set(primary)|set(scenes.values()))==set(using)and not issues
if __name__=='__main__':inspect(sys.argv[1])
