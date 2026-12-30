"""Use the actual local management application to validate the review surfaces."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
p=Path(__file__).resolve().parent
folder=Path('.audit/inn689web').resolve();folder.mkdir(exist_ok=True)
base='http://127.0.0.1:8766'
prefix=base+'/drama?drama=ai_videos%2Fxianjian_retake&'
confirmed='final' in sys.argv
with sync_playwright() as rt:
 b=rt.chromium.launch(channel='chrome',headless=True)
 tab=b.new_page(viewport={'width':1500,'height':965},device_scale_factor=1)
 issues=[];requests=[]
 tab.on('pageerror',lambda err:issues.append(str(err)[:160]))
 tab.on('response',lambda r:requests.append([r.status,r.url[:128]])if r.status>=400 else None)
 tab.on('download',lambda r:issues.append('下载 '+r.suggested_filename))
 tab.set_default_timeout(105000)
 # Only intercept the test page's clipboard sink. Leave the workstation clipboard intact.
 tab.add_init_script("""Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async v=>{window.lastCopiedPayload=v}}})""")
 def picture(name):
  tab.screenshot(path=folder/(name+'.jpg'),type='jpeg',quality=91)
 def room(key):
  title='逍遥卧房'if key=='bed'else '一楼柴房'
  tab.locator('nav[aria-label="相连空间"] a').wait_for()
  tab.wait_for_function('name=>document.querySelector("main")?.innerText.includes(name)',arg=title)
  section=tab.locator('section[aria-label="环境实例"]')
  assert section.count()==1,tab.url
  assert '5/5' in section.inner_text()and 'Unity'not in section.inner_text()
  assert section.locator('.er-tile').count()==5
  assert not tab.locator('main a[download][href*=".blend"]').count()
  for img in section.locator('.er-tile img,.er-proof img').all():
   assert img.evaluate('async e=>{e.loading="eager";await e.decode();return e.naturalWidth>=300}')
  if confirmed:
   pair=section.get_by_role("group",name="对照视角")
   assert pair.locator("button").count()==5
   for button in pair.locator("button").all():
    angle=button.inner_text()
    button.click()
    images=section.locator('.er-pair img')
    assert images.count()==2
    assert images.nth(0).get_attribute('alt')==angle+'定装图'
    assert images.nth(1).get_attribute('alt')==angle+'取景模型'
    assert images.nth(0).get_attribute('src')!=images.nth(1).get_attribute('src')
    for img in images.all():
     assert img.evaluate("async i=>{await i.decode();return i.naturalWidth>480 && i.naturalHeight>260}")
   pair.get_by_role("button",name="正向",exact=True).click()
   if key=='bed':
    material=section.get_by_role("group",name="对照材料")
    material.locator('button').last.click()
    still=section.locator('.er-pair img').last
    assert still.get_attribute('alt')=='EP01 试剪 098'
    assert still.evaluate("async i=>{await i.decode();return i.naturalWidth===1664}")
    picture("bed_light")
    still.click()
    big=section.locator('dialog[open]');big.wait_for()
    assert big.locator('img').get_attribute('alt')=='EP01 试剪 098'
    tab.keyboard.press('Escape')
    material.get_by_role("button",name="同向模型").click()
  tab.evaluate('window.scrollTo(0,0)')
  picture(key+'_overview')
  section.locator('.er-tile').first.click()
  big=section.locator('dialog[open]');big.wait_for()
  assert big.locator('img').evaluate('async i=>{await i.decode();return i.naturalWidth>=1500}')
  if confirmed:
   assert '本版画面复核通过' in section.inner_text()
   big.get_by_role('button',name='查看同向模型').click()
   assert big.locator('img').evaluate('async i=>{await i.decode();return i.naturalWidth>900&&i.alt==="模型 · 正向"}')
   picture(key+'_model')
   big.get_by_role('button',name='查看定装图').click()
   assert big.locator('img').get_attribute('alt')=='正向'
  tab.keyboard.press('Escape');big.wait_for(state='hidden')
  study=section.locator('.er-study');study.scroll_into_view_if_needed()
  if confirmed:
   study.locator('summary').first.click()
   track=study.locator('.er-walks')
   track.locator('summary').click()
   assert track.locator('option').count()>=4
   track.locator('select').select_option(index=track.locator('option').count()-1)
   thumbs=track.locator('.er-walk-strip button')
   assert thumbs.count()>=3
   thumbs.nth(1).click()
   big.wait_for()
   assert '路线' in big.locator('header').inner_text()
   assert big.locator('footer button').count()==thumbs.count()
   assert big.locator('img').evaluate('async i=>{await i.decode();return i.naturalWidth===320}')
   tab.keyboard.press('Escape');big.wait_for(state='hidden')
   track.scroll_into_view_if_needed()
   picture(key+'_walk')
   track.locator('summary').click()
   assert study.locator('dt').count()==6 and study.locator('li').count()>=2
  picture(key+'_review')
  print(key,study.inner_text()[:103],flush=True)
 tab.goto(prefix+'deck=sets&id=bed&instance=yuhang',wait_until='domcontentloaded')
 room('bed')
 tab.locator('nav[aria-label="相连空间"] a').click()
 tab.wait_for_url('**/*id=store*')
 tab.locator('nav[aria-label="相连空间"]').get_by_text('经通道前往逍遥卧房').wait_for()
 room('store')
 tab.locator('.er-instance').click()
 tab.wait_for_url('**/*camera=store*')
 cmd=tab.locator('.place-command')
 cmd.locator('select').wait_for()
 assert cmd.locator('option:checked').inner_text()=='一楼柴房'
 def validate_command(label,fragment):
  cmd.locator('select').select_option(label=label)
  cmd.get_by_role('button').click()
  cmd.get_by_role('button',name='已复制').wait_for()
  line=cmd.locator('code').text_content()
  assert tab.evaluate('window.lastCopiedPayload')==line
  assert line.endswith("'yuhang' "+fragment)and line.startswith("& '")and 'open_environment.py' in line,line
  print('command',label,line[-49:],flush=True)
 validate_command('一楼柴房',"'store' front")
 validate_command('一楼柴房 · 暗板开启',"'store' dark open")
 validate_command('逍遥卧房 · 暗板开启',"'bed' hinge open")
 if confirmed:
  validate_command('逍遥卧房 · 床尾开窗',"'bed' window ajar")
  validate_command('逍遥卧房 · 床尾合窗',"'bed' window")
  validate_command('逍遥卧房 · 两架通道',"'bed' aisle")
  validate_command('一楼柴房 · 落脚空间',"'store' steps")
 validate_command('逍遥卧房',"'bed' front")
 assert tab.locator('main a[download$=".blend"]').count()==1
 tab.get_by_text('下载实例 Blender 工程',exact=False).first.wait_for()
 picture('site')
 print('project',tab.url,tab.locator('main').inner_text()[:200],flush=True)
 if confirmed:
  nav=tab.get_by_role('navigation',name='已复核机位')
  assert nav.locator('a').count()==2
  nav.get_by_text('逍遥卧房',exact=False).click()
  tab.locator('section[aria-label="环境实例"]').wait_for()
  rows=tab.locator('main .pc-shots a[href*="seedance-inputs"]')
  rows.first.wait_for();assert rows.count()==42
  x=rows.first.get_attribute("href");print('shot',x,flush=True)
  rows.first.click()
  tab.wait_for_url('**/seedance-inputs?*')
  tab.locator('[aria-label="生成前必验"]').first.wait_for()
  tab.get_by_text('实机复走与独立复核',exact=False).first.wait_for()
  dest=tab.locator('a[href*="id=bed"][href*="instance=yuhang"]').filter(has_text='环境资产主页').first
  dest.wait_for();print('return',dest.get_attribute('href'),flush=True)
  dest.click()
  tab.wait_for_url('**/*id=bed*')
  tab.locator('.engine-review .er-instance').wait_for()
  tab.set_viewport_size({"width":393,"height":852})
  tab.locator('.er-pair img').first.scroll_into_view_if_needed()
  box=tab.locator('.engine-review').bounding_box()
  print("narrow",box,flush=True)
  picture('bed_mobile')
 print('errors',issues,requests[:5],flush=True)
 assert not issues and not requests[:1]
 b.close()
