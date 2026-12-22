"""Browser check for all recorded cases, validation states and error-rate denominators."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import hashlib, json, subprocess, sys, tempfile, zipfile

topic=Path(__file__).resolve().parents[1]
out=topic/'_internal/reviews/engineering/lab'
out.mkdir(parents=True,exist_ok=True)
source=topic/'practice.html'
errors=[]
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def test(browser,width,url):
    page=browser.new_page(viewport={'width':width,'height':945 if width>500 else 850},accept_downloads=True)
    page.set_default_timeout(10000)
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.goto(url,wait_until='load')
    page.wait_for_selector('#events tr')
    def txt(q):return page.locator('#'+q).inner_text()
    def click(query):page.locator(query).click()
    def tab(n):
        click('[data-step="%s"]'%n)
        assert page.locator('#part'+str(n)).is_visible()
    def shot(n):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not page.evaluate("Array.from(document.querySelectorAll('article,button,pre,table,textarea,.metric')).filter(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+1).map(e=>e.tagName)")
        if width in (390,1360):
            page.screenshot(path=out/f'{width}_{n}.jpg',full_page=True,type='jpeg',quality=82)
    assert txt('actual')=='3' and '断言失败' in txt('test');shot(0)
    click('[data-q="1"]');assert txt('actual')=='2' and '断言通过' in txt('test')
    assert txt('events').count('已计过')==1
    click('#next');assert txt('verdict').endswith('PASS')
    click('[data-crit="E"]');assert txt('verdict').endswith('FAIL');shot(1)
    for i,f,e in [(0,'PASS','FAIL'),(1,'FAIL','PASS'),(2,None,'FAIL'),(3,None,'FAIL')]:
        click('[data-index="%d"]'%i)
        if f:
            click('[data-crit="F"]');assert txt('verdict').endswith(f)
        else:assert page.locator('[data-crit="F"]').is_disabled()
        click('[data-crit="E"]');assert txt('verdict').endswith(e)
    tab(2)
    for name,ret in [('real','FAIL'),('omit','ABSTAIN'),('fake','INVALID'),('wrong','PASS')]:
        click('[data-preset="'+name+'"]');assert txt('route')==ret
    assert '误放' in txt('routeWhy');shot(2)
    for v in ['{','null','{"verdict":"FAIL","quote":null,"reason":"x"}','{"verdict":"PASS","quote":"原文","reason":"x","unknown":1}']:
        page.fill('#reply',v);click('#validate');assert txt('route')=='INVALID'
    click('#reset');assert txt('route')=='PASS'
    tab(3)
    assert txt('falsePass')=='100%' and txt('falseFail')=='0%' and '90%' in txt('lesson')
    shot(3)
    click('[data-mode="abstain"]')
    assert txt('cover')=='0%' and '100' in txt('review') and '0 / 10' in txt('fracPass')
    for val,key in [('0','falsePass'),('100','falseFail')]:
        page.fill('#badCount',val);assert txt(key)=='—'
    click('#restore');assert '90%' in txt('lesson')
    click('#next');assert page.locator('#part0').is_visible()
    click('summary');assert 'ABSTAIN' in txt('prompt') and 'comment' in txt('payload')
    if width==1360:
        with tempfile.TemporaryDirectory() as tmp:
            with page.expect_download() as action:click('#download')
            tmp=Path(tmp).resolve()
            archive=tmp/'lab.zip';action.value.save_as(archive)
            with zipfile.ZipFile(archive) as package:
                assert all((tmp/name).resolve().is_relative_to(tmp) for name in package.namelist())
                package.extractall(tmp)
            code=tmp/'scenes/data.py'
            assert sha(code)==sha(topic/'scenes/data.py')
            subprocess.run([sys.executable,'-X','utf8',str(code)],check=True,capture_output=True,cwd=tmp)
            assert json.loads(code.with_suffix('.json').read_text('utf8'))==json.loads((topic/'scenes/data.json').read_text('utf8'))
            print('Downloaded ZIP tests passed',sha(archive))
    page.close()
    print('Passed',width,url.split(':')[0],flush=True)

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    try:
        for width in (1360,390,320,820):
            test(browser,width,'http://127.0.0.1:5179/' if width!=320 else source.as_uri())
        assert not errors,errors
    finally:
        browser.close()
(out/'result.json').write_text(json.dumps(dict(source_sha256=sha(source),widths=[1360,390,320,820],offline=True,sql=[3,2],cases=6,validations=['PASS','FAIL','ABSTAIN','INVALID'],denominators=[0,10,90,100],zip_replayed=True,errors=errors),indent=2),encoding='utf8')
