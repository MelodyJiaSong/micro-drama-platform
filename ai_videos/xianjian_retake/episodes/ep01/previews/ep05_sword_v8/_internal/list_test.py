from pathlib import Path
import json,hashlib,subprocess
w=Path(__file__).resolve().parent.relative_to(Path.cwd());out=w.parent;p=out.parent;e=p.parent
read=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
save=lambda f,d:f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
a=read(p/'ep05_arc_v7/audio_preview.json');items=a['items']
refs={x['name']:x['path'] for i in items for r in i['referencePacks'] for x in r['images']}
from playwright.sync_api import sync_playwright
b=read(out/'preview.json')
pw=sync_playwright().start()
br=pw.chromium.launch(channel='chrome',headless=True)
pg=br.new_page(viewport={'width':1500,'height':960});pg.set_default_timeout(6000)
pg.goto('http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/ep05_sword_v8&view=inputs&v='+b['sha256'][:12]);pg.wait_for_timeout(1400)
v=pg.locator('video').first
cards=pg.locator('.sd-shot')
print('count',cards.count())
assert cards.count()==36
for j,g in enumerate(b['seedance']['groups']):
 c=cards.nth(j)
 assert '\n'.join(c.locator('.sd-text p').all_text_contents())==Path(g['promptPath']).read_text(encoding='utf8')
 assert c.locator('article b').all_text_contents()==[x['tag']+' · '+x['name'] for x in g['inputs']]
 assert c.locator('details').first.evaluate('d=>d.open')
for ch in b['chapters']:
 pg.locator('.sd-list select').select_option(ch['id'])
 assert cards.count()==sum(x['chapter']==ch['id'] for x in b['items'])
pg.locator('.sd-list select').select_option('s58')
cards.first.locator('article button').first.click()
pg.locator('dialog img').evaluate('i=>i.decode()')
pg.get_by_role('button',name='关闭',exact=True).click()
with pg.expect_download() as dl: cards.first.get_by_text('下载 TXT').click()
assert sha(dl.value.path())==b['seedance']['groups'][9]['promptSha256']
pg.screenshot(path=str(w/'list.jpg'))
pg.set_viewport_size({'width':390,'height':840})
print(pg.locator('.sd-list').evaluate('e=>[e.scrollWidth,e.clientWidth]'))
br.close()

