from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urljoin
root=Path(__file__).resolve().parent
base='http://127.0.0.1:8846/'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel="msedge")
    for width in (1360,390):
        page=b.new_page(viewport={'width':width,'height':860})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(4000)
        for name in ['index.html','lab.html','film.html']:
            if not (root/name).exists():continue
            page.goto(base+name)
            assert page.locator('h1').count()==1
            assert page.locator('h2').count()==page.locator('aside a').count()
            print(width,name,page.locator('math').count(),page.evaluate('document.body.scrollWidth'),page.locator('h2').count())
            assert page.evaluate('document.body.scrollWidth')<=width
            assert 'MATHPLACEHOLDER' not in page.inner_text('article')
            assert 'worker_id:' not in page.inner_text('article')
            if width==1360:
                for link in set(page.locator('a').evaluate_all('as=>as.map(a=>a.href)')):
                    if link.startswith(base):
                        with urlopen(link.split('#')[0]) as r:
                            assert r.status==200
                            if '#' in link and not link.endswith('#top'):
                                assert ('id="'+link.split('#')[1]+'"').encode() in r.read(),link
            page.screenshot(path=str(root/f"{name}-{width}.png"))
            if name=='index.html':
                for i,n in enumerate([200,730,1000,160]):
                    page.locator('#matrix-demo button').nth(i).click()
                    assert page.locator('#matrix-demo rect[fill="#ffac74"]').count()==10
                    assert page.locator('#matrix-demo rect[fill="#83dec1"]').count()==n-10
                    assert f'{1000/n:.2f}%' in page.inner_text('#matrix-demo output')
            if name=='lab.html':
                for i,expected in enumerate(['2210','0001','2220','0001','2100','2220']):
                    for sel,c in zip(page.locator('.quiz select').all(),expected):
                        sel.select_option(c)
                    page.click('.quiz button')
                    assert '完全一致' in page.inner_text('.quiz output')
                    if i<5:page.click('.quiz button')
                assert '6/6' in page.inner_text('.quiz button')
                for field,v,word in [('cost-demo','2','乙'),('cost-demo','10','甲'),('zero-demo','299','0.997%')]:
                    page.locator('#'+field+' input').fill(v)
                    assert word in page.inner_text('#'+field+' output'),page.inner_text('#'+field+' output')
            if name=='film.html':
                for i in range(7):
                    assert str(i+1)+' OF 7' in page.inner_text('#board-demo')
                    if i==3:
                        page.locator('#board-demo input').fill('1')
                        assert '6.00' in page.inner_text('#window-info')
                    assert page.evaluate('document.body.scrollWidth')<=width
                    page.click('#advance')
        assert not errors,errors
        page.close()
    b.close()
