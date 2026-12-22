from cut import *
src=(old/'web_s1.py').read_text(encoding='utf8')
src=src.replace('from editing import *','from cut import *\nimport datetime\nstage=cache;package=pkg;stamp=lambda:datetime.datetime.now().isoformat(timespec="seconds")')
src=src.replace('timeline.count()==25','timeline.count()==len(p["items"])==36').replace('for i in [4,10,21]:','for i in [3,5,7,9,10,11,16,17,18,19,20,21,32]:')
src=src.replace('if i==3:pg.screenshot','if i in [3,4,5,7,9,17]:assert "只供审看" in pg.locator(".ep-now-note").first.inner_text()\n        if i==3:pg.screenshot')
src=src.replace('5_剪辑','3_影视改编').replace('S1 · 木头剑 · 重拍精剪 v8','S1 · 木头剑 · 追逐版预览 v4')
src=src.replace("    nav.first.wait_for()",'''    pg.wait_for_timeout(400)
    if not nav.count():
        part=pg.get_by_text("第 1 集 · 三更之约",exact=True)
        if part.count():part.first.click()
    pg.wait_for_timeout(400)
    if not nav.count():
        pg.screenshot(path=str(stage/'navdebug.jpg'))
        print(pg.locator("body").inner_text()[:650],flush=True)
    nav.first.wait_for(timeout=4000)''')
src=src.replace('    assert p[\'video\'] in actual and not errors',"""    assert p['video'] in actual and not errors
    assert 's1_chase_v4' in unquote(dest.url) and 'audio=1' not in dest.url""")
(here/'web.py').write_text(src,encoding='utf8',newline='\n')

